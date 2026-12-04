"""Regression tests for date-keyed feature/target alignment (Task 4)."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.utils.exceptions import HealthTwinError
from src.utils.feature_alignment import align_features_and_target


def _make_pair(n: int = 12):
    dates = pd.date_range("2025-01-01", periods=n, freq="D")
    target_df = pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"),
        "admissions": np.arange(100, 100 + n, dtype=float),
    })
    feature_df = pd.DataFrame({
        "date": dates.strftime("%Y-%m-%d"),
        "admissions": target_df["admissions"],
        "lag_1": np.arange(99, 99 + n, dtype=float),  # strictly tracks date index
    })
    return target_df, feature_df


def test_alignment_handles_reordered_dates():
    target_df, feature_df = _make_pair(10)
    shuffled_features = feature_df.sample(frac=1.0, random_state=7).reset_index(drop=True)
    shuffled_targets = target_df.iloc[::-1].reset_index(drop=True)

    aligned = align_features_and_target(shuffled_targets, shuffled_features, "date", "admissions")
    assert aligned.dates.is_monotonic_increasing
    assert (aligned.X["lag_1"].values == aligned.y.values - 1.0).all()


def test_alignment_handles_missing_and_unmatched_dates():
    target_df, feature_df = _make_pair(10)
    target_df.loc[2, "date"] = "invalid-date"
    target_df = target_df.drop(index=[5]).reset_index(drop=True)
    feature_df = feature_df.drop(index=[0, 8]).reset_index(drop=True)

    aligned = align_features_and_target(target_df, feature_df, "date", "admissions")
    # Dropped: index 0 (missing feature), 2 (invalid date), 5 (missing target), 8 (missing feature) -> 6 left
    assert len(aligned.y) == 6
    assert aligned.stats["dropped_invalid_target_dates"] == 1
    assert aligned.stats["unmatched_feature_rows"] >= 1
    assert (aligned.X["lag_1"].values == aligned.y.values - 1.0).all()


def test_alignment_handles_duplicate_dates_without_cartesian_explosion():
    target_df, feature_df = _make_pair(8)
    dup_t = pd.concat([target_df, target_df.iloc[[3]]], ignore_index=True)
    dup_f = pd.concat([feature_df, feature_df.iloc[[3]]], ignore_index=True)

    aligned = align_features_and_target(dup_t, dup_f, "date", "admissions")
    assert len(aligned.y) == 8
    assert aligned.stats["deduplicated_target_dates"] == 1
    assert aligned.stats["deduplicated_feature_dates"] == 1


def test_alignment_prevents_target_and_future_leakage():
    target_df, feature_df = _make_pair(10)
    aligned = align_features_and_target(target_df, feature_df, "date", "admissions")
    assert "admissions" not in aligned.X.columns
    assert "date" not in aligned.X.columns
    assert aligned.X.index.equals(aligned.y.index)
    assert aligned.dates.index.equals(aligned.y.index)


def test_alignment_raises_when_no_dates_overlap():
    target_df, feature_df = _make_pair(5)
    feature_df["date"] = pd.date_range("2026-06-01", periods=5, freq="D").strftime("%Y-%m-%d")
    with pytest.raises(HealthTwinError):
        align_features_and_target(target_df, feature_df, "date", "admissions")
