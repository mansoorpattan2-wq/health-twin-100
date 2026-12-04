"""Shared pytest fixtures for the HealthTwin AI data platform test suite."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.utils.config import (
    PreprocessingConfig,
    QualityConfig,
    SchemaConfig,
    ValidationConfig,
)


@pytest.fixture
def schema_config() -> SchemaConfig:
    return SchemaConfig(
        date_column="date",
        target_columns=["admissions", "discharges"],
        required_columns=["date", "facility_id", "admissions", "discharges"],
        categorical_columns=["facility_id"],
    )


@pytest.fixture
def validation_config() -> ValidationConfig:
    return ValidationConfig(
        max_null_percentage=0.10,
        allow_negative_counts=False,
        max_allowed_time_gap_days=3,
        duplicate_check_columns=["date", "facility_id"],
    )


@pytest.fixture
def preprocessing_config() -> PreprocessingConfig:
    return PreprocessingConfig(
        missing_value_strategy="ffill",
        duplicate_handling="drop_last",
        outlier_method="iqr",
        outlier_action="flag",
    )


@pytest.fixture
def quality_config() -> QualityConfig:
    return QualityConfig()


@pytest.fixture
def clean_dataframe() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=20, freq="D").strftime("%Y-%m-%d"),
            "facility_id": "FAC_001",
            "admissions": range(20, 40),
            "discharges": range(18, 38),
        }
    )


@pytest.fixture
def tmp_csv_file(tmp_path: Path, clean_dataframe: pd.DataFrame) -> Path:
    path = tmp_path / "sample.csv"
    clean_dataframe.to_csv(path, index=False)
    return path
