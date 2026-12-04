"""Unit tests for the preprocessing module."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.preprocessing.preprocessing import Preprocessor


def test_date_parsing_and_sorting(schema_config, preprocessing_config, clean_dataframe):
    df = clean_dataframe.iloc[::-1].reset_index(drop=True)  # reversed
    preprocessor = Preprocessor(schema_config, preprocessing_config)
    processed, summary = preprocessor.run(df)
    assert processed["date"].is_monotonic_increasing
    assert "date_parsing" in summary.steps_applied
    assert "sort_and_index" in summary.steps_applied


def test_missing_value_strategy_ffill(schema_config, preprocessing_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[5, "admissions"] = np.nan
    preprocessor = Preprocessor(schema_config, preprocessing_config)
    processed, summary = preprocessor.run(df)
    assert processed["admissions"].isna().sum() == 0
    assert summary.details["missing_value_handling"]["nulls_before"] == 1
    assert summary.details["missing_value_handling"]["nulls_after"] == 0


def test_duplicate_handling_drop_last(schema_config, preprocessing_config, clean_dataframe):
    df = pd.concat([clean_dataframe, clean_dataframe.iloc[[0]]], ignore_index=True)
    preprocessor = Preprocessor(schema_config, preprocessing_config)
    processed, summary = preprocessor.run(df)
    assert len(processed) == len(clean_dataframe)
    assert summary.details["duplicate_handling"]["rows_removed"] == 1


def test_outlier_flagging_adds_flag_columns(schema_config, preprocessing_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[0, "admissions"] = 10_000  # extreme outlier
    preprocessor = Preprocessor(schema_config, preprocessing_config)
    processed, summary = preprocessor.run(df)
    assert "admissions_is_outlier" in processed.columns
    assert processed["admissions_is_outlier"].sum() >= 1


def test_type_conversion_produces_numeric_dtype(schema_config, preprocessing_config, clean_dataframe):
    df = clean_dataframe.copy()
    df["admissions"] = df["admissions"].astype(str)
    preprocessor = Preprocessor(schema_config, preprocessing_config)
    processed, _ = preprocessor.run(df)
    assert pd.api.types.is_numeric_dtype(processed["admissions"])


def test_rows_before_and_after_tracked(schema_config, preprocessing_config, clean_dataframe):
    preprocessor = Preprocessor(schema_config, preprocessing_config)
    processed, summary = preprocessor.run(clean_dataframe)
    assert summary.rows_before == len(clean_dataframe)
    assert summary.rows_after == len(processed)


def test_duplicate_handling_respects_duplicate_check_columns(
    schema_config, preprocessing_config, validation_config, clean_dataframe
):
    extra_row = clean_dataframe.iloc[[0]].copy()
    extra_row["admissions"] = 999  # differs on metric value, same (date, facility_id)
    df = pd.concat([clean_dataframe, extra_row], ignore_index=True)
    preprocessor = Preprocessor(schema_config, preprocessing_config, validation_config=validation_config)
    processed, summary = preprocessor.run(df)
    assert len(processed) == len(clean_dataframe)
    assert summary.details["duplicate_handling"]["rows_removed"] == 1
    assert summary.details["duplicate_handling"]["subset_columns"] == ["date", "facility_id"]


def test_invalid_dates_dropped_without_fabricating_dates(schema_config, preprocessing_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[3, "date"] = "not-a-date"
    preprocessor = Preprocessor(schema_config, preprocessing_config)
    processed, summary = preprocessor.run(df)
    assert processed["date"].isna().sum() == 0
    assert len(processed) == len(clean_dataframe) - 1
    assert summary.details["date_parsing"]["newly_unparseable_rows"] == 1
    assert summary.details["date_parsing"]["rows_dropped_invalid_date"] == 1


def test_invalid_negative_and_occupancy_flagged_not_silently_replaced(
    schema_config, preprocessing_config, validation_config
):
    schema = schema_config
    schema.target_columns = ["admissions", "discharges", "occupancy_rate"]
    df = pd.DataFrame({
        "date": pd.date_range("2024-01-01", periods=5, freq="D").strftime("%Y-%m-%d"),
        "facility_id": "FAC_001",
        "admissions": [10.0, -5.0, 12.0, 14.0, 15.0],
        "discharges": [9.0, 8.0, 11.0, 12.0, 13.0],
        "occupancy_rate": [0.5, 0.6, 1.4, -0.2, 0.7],
    })
    preprocessor = Preprocessor(schema, preprocessing_config, validation_config=validation_config)
    processed, summary = preprocessor.run(df)

    # Original invalid values must NOT be silently overwritten with plausible values
    assert (processed["admissions"] == -5.0).any()
    assert (processed["occupancy_rate"] == 1.4).any()
    assert (processed["occupancy_rate"] == -0.2).any()
    assert int(processed["admissions_is_invalid"].sum()) == 1
    assert int(processed["occupancy_rate_is_invalid"].sum()) == 2
    assert summary.details["invalid_observations"]["counts_per_column"]["admissions"] == 1
    assert summary.details["invalid_observations"]["counts_per_column"]["occupancy_rate"] == 2
