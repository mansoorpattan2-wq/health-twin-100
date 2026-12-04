"""
Data Profiling Engine.

Design rationale
-----------------
Profiling is descriptive, not judgmental — it reports what the data *is*
(shape, distributions, cardinality, sampling frequency) without deciding
whether that's good or bad. That judgment belongs to the Data Quality
Engine, which consumes similar statistics but scores them against
thresholds. Keeping profiling purely descriptive means the profiling
report stays useful even as quality thresholds change over time.

Both a machine-readable (JSON) and human-readable (Markdown) report are
produced from the same underlying `DataProfile` object, so the two can
never drift out of sync with each other.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from src.utils.config import SchemaConfig
from src.utils.exceptions import ProfilingError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ColumnProfile:
    name: str
    dtype: str
    missing_count: int
    missing_percentage: float
    cardinality: int
    is_numeric: bool
    mean: float | None = None
    std: float | None = None
    min: float | None = None
    max: float | None = None
    median: float | None = None


@dataclass
class DataProfile:
    shape: tuple[int, int]
    memory_usage_mb: float
    columns: list[ColumnProfile]
    correlation_summary: dict[str, dict[str, float]]
    time_span_days: int | None
    sampling_frequency: str | None
    potential_anomalies: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "shape": {"rows": self.shape[0], "columns": self.shape[1]},
            "memory_usage_mb": self.memory_usage_mb,
            "columns": [asdict(c) for c in self.columns],
            "correlation_summary": self.correlation_summary,
            "time_span_days": self.time_span_days,
            "sampling_frequency": self.sampling_frequency,
            "potential_anomalies": self.potential_anomalies,
        }

    def to_markdown(self) -> str:
        lines = [
            "# Data Profiling Report",
            "",
            f"- Rows: {self.shape[0]}",
            f"- Columns: {self.shape[1]}",
            f"- Memory usage: {self.memory_usage_mb:.3f} MB",
            f"- Time span: {self.time_span_days} days" if self.time_span_days is not None else "- Time span: N/A",
            f"- Sampling frequency: {self.sampling_frequency or 'N/A'}",
            "",
            "## Column Summary",
            "",
            "| Column | Type | Missing % | Cardinality | Mean | Std | Min | Max |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for c in self.columns:
            lines.append(
                f"| {c.name} | {c.dtype} | {c.missing_percentage:.1%} | {c.cardinality} | "
                f"{'' if c.mean is None else round(c.mean, 3)} | "
                f"{'' if c.std is None else round(c.std, 3)} | "
                f"{'' if c.min is None else round(c.min, 3)} | "
                f"{'' if c.max is None else round(c.max, 3)} |"
            )
        lines += ["", "## Potential Anomalies", ""]
        if self.potential_anomalies:
            lines += [f"- {a}" for a in self.potential_anomalies]
        else:
            lines.append("None detected.")
        return "\n".join(lines)


class DataProfiler:
    """Computes a descriptive profile of a DataFrame, independent of quality judgments."""

    def __init__(self, schema_config: SchemaConfig):
        self.schema_config = schema_config

    def profile(self, df: pd.DataFrame) -> DataProfile:
        with StageTimer(logger, "profiling") as timer:
            if df.empty:
                raise ProfilingError("Cannot profile an empty DataFrame")

            columns = [self._profile_column(df, col) for col in df.columns]
            correlation_summary = self._correlation_summary(df)
            time_span_days, sampling_frequency = self._time_span_and_frequency(df)
            anomalies = self._detect_anomalies(df, columns)

            profile = DataProfile(
                shape=(len(df), len(df.columns)),
                memory_usage_mb=round(df.memory_usage(deep=True).sum() / (1024 * 1024), 4),
                columns=columns,
                correlation_summary=correlation_summary,
                time_span_days=time_span_days,
                sampling_frequency=sampling_frequency,
                potential_anomalies=anomalies,
            )
            timer.rows_processed = len(df)
            return profile

    def _profile_column(self, df: pd.DataFrame, col: str) -> ColumnProfile:
        series = df[col]
        is_numeric = pd.api.types.is_numeric_dtype(series)
        profile = ColumnProfile(
            name=col,
            dtype=str(series.dtype),
            missing_count=int(series.isna().sum()),
            missing_percentage=float(series.isna().mean()),
            cardinality=int(series.nunique(dropna=True)),
            is_numeric=is_numeric,
        )
        if is_numeric and series.notna().any():
            profile.mean = float(series.mean())
            profile.std = float(series.std()) if series.notna().sum() > 1 else 0.0
            profile.min = float(series.min())
            profile.max = float(series.max())
            profile.median = float(series.median())
        return profile

    def _correlation_summary(self, df: pd.DataFrame) -> dict[str, dict[str, float]]:
        numeric_df = df.select_dtypes(include=[np.number])
        if numeric_df.shape[1] < 2:
            return {}
        corr = numeric_df.corr(numeric_only=True).round(3)
        return {col: corr[col].to_dict() for col in corr.columns}

    def _time_span_and_frequency(self, df: pd.DataFrame) -> tuple[int | None, str | None]:
        date_col = self.schema_config.date_column
        if date_col not in df.columns:
            return None, None
        parsed = pd.to_datetime(df[date_col], errors="coerce").dropna().sort_values()
        if len(parsed) < 2:
            return None, None
        span_days = int((parsed.max() - parsed.min()).days)
        median_gap = parsed.diff().dt.days.dropna().median()
        if median_gap == 1:
            frequency = "daily"
        elif median_gap == 7:
            frequency = "weekly"
        else:
            frequency = f"irregular (median gap ~{median_gap:.1f} days)"
        return span_days, frequency

    def _detect_anomalies(self, df: pd.DataFrame, columns: list[ColumnProfile]) -> list[str]:
        anomalies: list[str] = []
        for c in columns:
            if c.is_numeric and c.std is not None and c.std == 0 and c.missing_percentage < 1.0:
                anomalies.append(f"Column '{c.name}' has zero variance (constant value) — verify this is expected")
            if c.missing_percentage > 0.5:
                anomalies.append(f"Column '{c.name}' is more than 50% missing")
            if c.cardinality == len(df) and not c.is_numeric:
                anomalies.append(f"Column '{c.name}' has a unique value per row — may be an identifier, not a feature")
        return anomalies
