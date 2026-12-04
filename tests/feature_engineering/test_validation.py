"""Unit tests for the Feature Validation Engine."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.feature_engineering.validators.feature_validator import FeatureValidator


def test_clean_features_produce_no_errors(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["feature_a"] = np.arange(len(df))
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["feature_a"])
    assert report.error_count == 0


def test_constant_feature_detected(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["feature_const"] = 5.0
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["feature_const"])
    assert any(i.rule == "constant_feature" for i in report.issues)


def test_infinite_values_detected(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["feature_inf"] = [np.inf] + [1.0] * (len(df) - 1)
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["feature_inf"])
    inf_issues = [i for i in report.issues if i.rule == "infinite_values"]
    assert len(inf_issues) == 1
    assert inf_issues[0].severity.value == "error"


def test_duplicate_feature_detected(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["feature_a"] = np.arange(len(df), dtype=float)
    df["feature_b"] = np.arange(len(df), dtype=float)  # identical to feature_a
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["feature_a", "feature_b"])
    assert any(i.rule == "duplicate_feature" for i in report.issues)


def test_high_correlation_detected(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["feature_a"] = np.arange(len(df), dtype=float)
    df["feature_b"] = df["feature_a"] * 2 + 1  # perfectly correlated
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["feature_a", "feature_b"])
    assert any(i.rule == "high_correlation" for i in report.issues)


def test_data_leakage_risk_detected(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["leaky_feature"] = df["admissions"]  # identical to current-day target: leakage signature
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["leaky_feature"], target_columns=["admissions"])
    leakage_issues = [i for i in report.issues if i.rule == "data_leakage_risk"]
    assert len(leakage_issues) == 1
    assert leakage_issues[0].severity.value == "error"


def test_missing_values_flagged_above_threshold(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["feature_missing"] = np.nan
    df.loc[df.index[:20], "feature_missing"] = 1.0  # majority still missing
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["feature_missing"])
    assert any(i.rule == "missing_values" for i in report.issues)


def test_report_markdown_and_dict(sample_timeseries_df, validation_thresholds):
    df = sample_timeseries_df.copy()
    df["feature_a"] = np.arange(len(df))
    validator = FeatureValidator(validation_thresholds)
    report = validator.validate(df, ["feature_a"])
    assert "Feature Validation Report" in report.to_markdown()
    assert report.to_dict()["total_features"] == 1
