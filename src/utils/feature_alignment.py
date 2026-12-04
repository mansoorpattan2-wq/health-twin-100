"""Date-keyed alignment between processed target observations and Feature Store matrices."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class AlignedFeatureTarget:
    dates: pd.Series
    y: pd.Series
    X: pd.DataFrame
    stats: dict[str, int]


def align_features_and_target(
    target_df: pd.DataFrame,
    feature_df: pd.DataFrame,
    date_column: str,
    target_column: str,
    engineered_cols: list[str] | None = None,
    original_cols: set[str] | None = None,
) -> AlignedFeatureTarget:
    """
    Aligns target observations and engineered features strictly by parsed date key
    (never positionally via `iloc[:len(df)]`), handling missing dates, reordered
    rows, duplicate dates, and unmatched dates without future-date leakage.
    """
    if date_column not in target_df.columns:
        raise HealthTwinError(f"Target dataset missing date column '{date_column}'")
    if target_column not in target_df.columns:
        raise HealthTwinError(f"Target dataset missing target column '{target_column}'")
    if date_column not in feature_df.columns:
        raise HealthTwinError(f"Feature dataset missing date column '{date_column}'")

    raw_orig = original_cols if original_cols is not None else set(target_df.columns)
    if engineered_cols is None:
        feat_cols = [
            c for c in feature_df.columns
            if c not in raw_orig and c != date_column and c != target_column
        ]
    else:
        feat_cols = [
            c for c in engineered_cols
            if c in feature_df.columns and c != date_column and c != target_column
        ]

    t_df = target_df[[date_column, target_column]].copy()
    t_df["_align_date"] = pd.to_datetime(t_df[date_column], errors="coerce").dt.normalize()
    n_invalid_t_dates = int(t_df["_align_date"].isna().sum())
    t_df = t_df.dropna(subset=["_align_date", target_column])
    t_df = t_df.sort_values("_align_date", kind="mergesort")
    n_dup_t = int(t_df.duplicated(subset=["_align_date"], keep="last").sum())
    if n_dup_t > 0:
        logger.warning(
            f"target dataset contains {n_dup_t} duplicate date(s); keeping latest per date to avoid leakage/cartesian merge",
            extra={"stage": "feature_alignment"},
        )
        t_df = t_df.drop_duplicates(subset=["_align_date"], keep="last")

    f_df = feature_df[[date_column] + feat_cols].copy()
    f_df["_align_date"] = pd.to_datetime(f_df[date_column], errors="coerce").dt.normalize()
    n_invalid_f_dates = int(f_df["_align_date"].isna().sum())
    f_df = f_df.dropna(subset=["_align_date"])
    f_df = f_df.sort_values("_align_date", kind="mergesort")
    n_dup_f = int(f_df.duplicated(subset=["_align_date"], keep="last").sum())
    if n_dup_f > 0:
        logger.warning(
            f"feature dataset contains {n_dup_f} duplicate date(s); keeping latest per date to avoid leakage/cartesian merge",
            extra={"stage": "feature_alignment"},
        )
        f_df = f_df.drop_duplicates(subset=["_align_date"], keep="last")

    merged = pd.merge(
        t_df[["_align_date", target_column]],
        f_df[["_align_date"] + feat_cols],
        on="_align_date",
        how="inner",
    )
    merged = merged.sort_values("_align_date", kind="mergesort").reset_index(drop=True)

    if merged.empty:
        raise HealthTwinError(
            f"No overlapping valid dates found between target '{target_column}' and feature store on '{date_column}'"
        )

    unmatched_target = len(t_df) - len(merged)
    unmatched_features = len(f_df) - len(merged)

    dates = merged["_align_date"].rename(date_column)
    y = merged[target_column].reset_index(drop=True)
    X = merged[feat_cols].reset_index(drop=True)
    X.index = y.index
    dates.index = y.index

    return AlignedFeatureTarget(
        dates=dates,
        y=y,
        X=X,
        stats={
            "aligned_rows": len(merged),
            "dropped_invalid_target_dates": n_invalid_t_dates,
            "dropped_invalid_feature_dates": n_invalid_f_dates,
            "deduplicated_target_dates": n_dup_t,
            "deduplicated_feature_dates": n_dup_f,
            "unmatched_target_rows": max(0, unmatched_target),
            "unmatched_feature_rows": max(0, unmatched_features),
        },
    )
