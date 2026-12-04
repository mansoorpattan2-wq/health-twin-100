"""
Preprocessing Pipeline.

Design rationale
-----------------
This is the ONLY module permitted to mutate data. Every transformation is
implemented as its own method and gated by a configuration switch, so a
run's exact behavior is always reconstructable from the config file alone
(reproducibility) rather than from reading code history.

Every transformation records what it did (rows affected, strategy applied)
into a `PreprocessingSummary`, so the eventual metadata/quality reports can
state precisely what was changed between raw and processed data — this
preserves the same transparency the validation module keeps for raw data,
just for the transformation step instead.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from src.utils.config import PreprocessingConfig, SchemaConfig, ValidationConfig
from src.utils.exceptions import PreprocessingError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class PreprocessingSummary:
    steps_applied: list[str] = field(default_factory=list)
    rows_before: int = 0
    rows_after: int = 0
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "steps_applied": self.steps_applied,
            "rows_before": self.rows_before,
            "rows_after": self.rows_after,
            "details": self.details,
        }


class Preprocessor:
    """
    Applies a configurable, ordered sequence of cleaning transformations to
    a validated DataFrame: date parsing, sorting, index creation, missing
    value handling, duplicate handling, outlier handling, type conversion,
    and (optionally) a normalization hook for downstream feature engineering.
    """

    def __init__(
        self,
        schema_config: SchemaConfig,
        preprocessing_config: PreprocessingConfig,
        validation_config: ValidationConfig | None = None,
    ):
        self.schema_config = schema_config
        self.config = preprocessing_config
        self.duplicate_check_columns = (
            list(validation_config.duplicate_check_columns)
            if validation_config and validation_config.duplicate_check_columns
            else list(preprocessing_config.duplicate_check_columns)
        )
        self.allow_negative_counts = (
            validation_config.allow_negative_counts
            if validation_config is not None
            else preprocessing_config.allow_negative_counts
        )
        self.rate_bounds = (
            dict(validation_config.rate_bounds)
            if validation_config is not None
            else dict(preprocessing_config.rate_bounds)
        )

    def run(self, df: pd.DataFrame) -> tuple[pd.DataFrame, PreprocessingSummary]:
        with StageTimer(logger, "preprocessing") as timer:
            summary = PreprocessingSummary(rows_before=len(df))
            out = df.copy(deep=True)

            out = self._parse_dates(out, summary)
            out = self._sort_and_index(out, summary)
            out = self._handle_duplicates(out, summary)
            out = self._convert_types(out, summary)
            out = self._flag_invalid_observations(out, summary)
            out = self._handle_missing_values(out, summary)
            out = self._handle_outliers(out, summary)

            summary.rows_after = len(out)
            timer.rows_processed = len(out)
            timer.output_location = "in-memory processed DataFrame"

            logger.info(
                "preprocessing summary",
                extra={"stage": "preprocessing", "steps": summary.steps_applied},
            )
            return out, summary

    # ------------------------------------------------------------------

    def _parse_dates(self, df: pd.DataFrame, summary: PreprocessingSummary) -> pd.DataFrame:
        date_col = self.schema_config.date_column
        if date_col not in df.columns:
            raise PreprocessingError(f"Date column '{date_col}' not present for parsing")
        before_na = df[date_col].isna().sum()
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        after_na = df[date_col].isna().sum()
        newly_unparseable = int(after_na - before_na)
        rows_dropped = 0
        if newly_unparseable > 0:
            logger.warning(
                f"{newly_unparseable} row(s) had unparseable dates set to NaT",
                extra={"stage": "preprocessing"},
            )
        if self.config.drop_invalid_dates and after_na > 0:
            rows_dropped = int(after_na)
            df = df[df[date_col].notna()].copy()
            logger.warning(
                f"Dropped {rows_dropped} row(s) with missing/invalid '{date_col}' rather than fabricating dates",
                extra={"stage": "preprocessing"},
            )
        summary.steps_applied.append("date_parsing")
        summary.details["date_parsing"] = {
            "newly_unparseable_rows": newly_unparseable,
            "rows_dropped_invalid_date": rows_dropped,
        }
        return df

    def _sort_and_index(self, df: pd.DataFrame, summary: PreprocessingSummary) -> pd.DataFrame:
        date_col = self.schema_config.date_column
        df = df.sort_values(by=date_col, kind="mergesort").reset_index(drop=True)
        df = df.set_index(date_col, drop=False)
        df.index.name = f"{date_col}_index"
        summary.steps_applied.append("sort_and_index")
        return df

    def _handle_duplicates(self, df: pd.DataFrame, summary: PreprocessingSummary) -> pd.DataFrame:
        strategy = self.config.duplicate_handling
        n_before = len(df)
        subset = [c for c in self.duplicate_check_columns if c in df.columns] or None
        if strategy == "drop_first":
            df = df.drop_duplicates(subset=subset, keep="last")
        elif strategy == "drop_last":
            df = df.drop_duplicates(subset=subset, keep="first")
        elif strategy == "keep":
            pass
        else:
            raise PreprocessingError(f"Unknown duplicate_handling strategy: {strategy}")
        n_removed = n_before - len(df)
        summary.steps_applied.append("duplicate_handling")
        summary.details["duplicate_handling"] = {
            "strategy": strategy,
            "subset_columns": subset,
            "rows_removed": n_removed,
        }
        return df

    def _convert_types(self, df: pd.DataFrame, summary: PreprocessingSummary) -> pd.DataFrame:
        converted = []
        for col in self.schema_config.target_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
                converted.append(col)
        summary.steps_applied.append("type_conversion")
        summary.details["type_conversion"] = {"columns_converted_to_numeric": converted}
        return df

    def _flag_invalid_observations(self, df: pd.DataFrame, summary: PreprocessingSummary) -> pd.DataFrame:
        """
        Detects and flags domain-invalid values (negative counts, out-of-bounds rates)
        without silently replacing them with plausible values.
        """
        invalid_counts: dict[str, int] = {}
        for col in self.schema_config.target_columns:
            if col not in df.columns:
                continue
            series = df[col]
            mask = pd.Series(False, index=df.index)
            if not self.allow_negative_counts:
                mask = mask | (series < 0)
            bounds = self.rate_bounds.get(col)
            if bounds and len(bounds) == 2:
                low, high = bounds
                mask = mask | (series < low) | (series > high)
            n_invalid = int(mask.sum())
            invalid_counts[col] = n_invalid
            df[f"{col}_is_invalid"] = mask
            if n_invalid > 0:
                logger.warning(
                    f"Column '{col}' contains {n_invalid} invalid observation(s); flagged in '{col}_is_invalid' without overwriting",
                    extra={"stage": "preprocessing", "column": col, "count": n_invalid},
                )
        summary.steps_applied.append("invalid_observation_flagging")
        summary.details["invalid_observations"] = {"counts_per_column": invalid_counts}
        return df

    def _handle_missing_values(self, df: pd.DataFrame, summary: PreprocessingSummary) -> pd.DataFrame:
        strategy = self.config.missing_value_strategy
        target_cols = [c for c in self.schema_config.target_columns if c in df.columns]
        na_before = int(df[target_cols].isna().sum().sum()) if target_cols else 0

        if strategy == "ffill":
            df[target_cols] = df[target_cols].ffill()
        elif strategy == "bfill":
            df[target_cols] = df[target_cols].bfill()
        elif strategy == "interpolate":
            df[target_cols] = df[target_cols].interpolate(method="linear", limit_direction="both")
        elif strategy == "zero":
            df[target_cols] = df[target_cols].fillna(0)
        elif strategy == "drop":
            df = df.dropna(subset=target_cols)
        else:
            raise PreprocessingError(f"Unknown missing_value_strategy: {strategy}")

        na_after = int(df[target_cols].isna().sum().sum()) if target_cols else 0
        summary.steps_applied.append("missing_value_handling")
        summary.details["missing_value_handling"] = {
            "strategy": strategy,
            "nulls_before": na_before,
            "nulls_after": na_after,
        }
        return df

    def _handle_outliers(self, df: pd.DataFrame, summary: PreprocessingSummary) -> pd.DataFrame:
        method = self.config.outlier_method
        action = self.config.outlier_action
        if method == "none":
            summary.steps_applied.append("outlier_handling")
            summary.details["outlier_handling"] = {"method": "none"}
            return df

        target_cols = [c for c in self.schema_config.target_columns if c in df.columns]
        outlier_counts: dict[str, int] = {}

        for col in target_cols:
            series = df[col]
            if method == "iqr":
                q1, q3 = series.quantile(0.25), series.quantile(0.75)
                iqr = q3 - q1
                lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
            elif method == "zscore":
                mean, std = series.mean(), series.std()
                threshold = self.config.outlier_zscore_threshold
                lower, upper = mean - threshold * std, mean + threshold * std
            else:
                raise PreprocessingError(f"Unknown outlier_method: {method}")

            mask = (series < lower) | (series > upper)
            outlier_counts[col] = int(mask.sum())

            if action == "flag":
                df[f"{col}_is_outlier"] = mask
            elif action == "clip":
                df[col] = series.clip(lower=lower, upper=upper)
            elif action == "drop":
                df = df[~mask]
            else:
                raise PreprocessingError(f"Unknown outlier_action: {action}")

        summary.steps_applied.append("outlier_handling")
        summary.details["outlier_handling"] = {
            "method": method,
            "action": action,
            "outlier_counts_per_column": outlier_counts,
        }
        return df
