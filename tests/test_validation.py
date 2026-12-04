"""Unit tests for the data validation module."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.validation.validation import DataValidator, Severity


def test_clean_data_produces_no_errors(schema_config, validation_config, clean_dataframe):
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(clean_dataframe)
    assert not report.has_errors


def test_missing_values_detected(schema_config, validation_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[0:3, "admissions"] = np.nan  # 4/20 = 20% > 10% threshold
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    rules_triggered = {i.rule for i in report.issues}
    assert "missing_values" in rules_triggered
    assert report.has_errors


def test_negative_counts_detected(schema_config, validation_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[0, "admissions"] = -10
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    negative_issues = [i for i in report.issues if i.rule == "negative_counts"]
    assert len(negative_issues) == 1
    assert negative_issues[0].severity == Severity.ERROR


def test_invalid_dates_detected(schema_config, validation_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[0, "date"] = "not-a-date"
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    assert any(i.rule == "invalid_dates" for i in report.issues)


def test_duplicate_rows_detected(schema_config, validation_config, clean_dataframe):
    df = pd.concat([clean_dataframe, clean_dataframe.iloc[[0]]], ignore_index=True)
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    dupe_issues = [i for i in report.issues if i.rule == "duplicate_rows"]
    assert len(dupe_issues) == 1
    assert dupe_issues[0].affected_rows == 1


def test_time_gap_detected(schema_config, validation_config, clean_dataframe):
    df = clean_dataframe.drop(index=[5, 6, 7, 8]).reset_index(drop=True)  # creates a 5-day gap
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    assert any(i.rule == "time_gaps" for i in report.issues)


def test_chronological_order_detected(schema_config, validation_config, clean_dataframe):
    df = clean_dataframe.iloc[::-1].reset_index(drop=True)  # reverse order
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    assert any(i.rule == "chronological_order" for i in report.issues)


def test_validation_report_markdown_and_dict_round_trip(schema_config, validation_config, clean_dataframe):
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(clean_dataframe)
    md = report.to_markdown()
    d = report.to_dict()
    assert "Data Validation Report" in md
    assert d["total_rows"] == len(clean_dataframe)


def test_occupancy_out_of_bounds_detected(schema_config, validation_config, clean_dataframe):
    df = clean_dataframe.copy()
    df["occupancy_rate"] = 0.6
    df.loc[0, "occupancy_rate"] = 1.4
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    oob = [i for i in report.issues if i.rule == "out_of_bounds"]
    assert len(oob) == 1
    assert oob[0].severity == Severity.ERROR
