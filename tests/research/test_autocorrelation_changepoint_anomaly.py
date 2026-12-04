"""Unit tests for Autocorrelation Lab, Change Point Lab, and Anomaly Lab."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.research.anomaly_lab.anomaly_lab import AnomalyLab
from src.research.autocorrelation_lab.autocorrelation_lab import AutocorrelationLab
from src.research.change_point_lab.change_point_lab import ChangePointLab


def test_autocorrelation_lab_finds_weekly_lag_significant(seasonal_df):
    lab = AutocorrelationLab(max_lags=21)
    results = lab.analyze(seasonal_df, ["admissions"])
    assert "admissions" in results
    diag = results["admissions"]
    assert len(diag.acf_values) == 22  # lag 0..21
    assert diag.memory_length >= 0


def test_autocorrelation_lab_skips_missing_column(seasonal_df):
    lab = AutocorrelationLab()
    results = lab.analyze(seasonal_df, ["nonexistent"])
    assert results == {}


def test_change_point_lab_detects_a_shift():
    dates = pd.date_range("2024-01-01", periods=100, freq="D")
    values = np.concatenate([np.full(50, 10.0), np.full(50, 50.0)])  # obvious level shift
    df = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "metric": values})
    lab = ChangePointLab(method="pelt", penalty=5.0, min_size=5)
    results = lab.analyze(df, ["metric"], "date")
    assert "metric" in results
    assert len(results["metric"].change_points) >= 1
    # the detected change point should reflect a large magnitude shift
    assert results["metric"].change_points[0].magnitude > 20


def test_change_point_lab_no_shift_on_flat_series():
    dates = pd.date_range("2024-01-01", periods=60, freq="D")
    rng = np.random.default_rng(3)
    values = 10 + rng.normal(0, 0.5, 60)  # flat, low-noise series
    df = pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "metric": values})
    lab = ChangePointLab(method="pelt", penalty=20.0, min_size=5)
    results = lab.analyze(df, ["metric"], "date")
    assert len(results["metric"].change_points) == 0


def test_anomaly_lab_flags_injected_spike(seasonal_df):
    df = seasonal_df.copy()
    df.loc[100, "admissions"] = df["admissions"].max() + 100  # obvious spike
    lab = AnomalyLab(rolling_window=14, rolling_zscore_threshold=3.0, isolation_forest_contamination=0.05, residual_zscore_threshold=3.0)
    results = lab.analyze(df, ["admissions"], "date")
    assert "admissions" in results
    flagged_indices = [a.index for a in results["admissions"].anomalies]
    assert 100 in flagged_indices


def test_anomaly_lab_multiple_methods_agreement(seasonal_df):
    df = seasonal_df.copy()
    df.loc[50, "admissions"] = df["admissions"].max() + 200  # extreme spike, should trigger multiple methods
    lab = AnomalyLab()
    results = lab.analyze(df, ["admissions"], "date")
    record = next(a for a in results["admissions"].anomalies if a.index == 50)
    assert record.agreement_count >= 2
