"""Shared pytest fixtures for the Feature Intelligence Platform test suite."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.feature_engineering.fe_config import (
    GeneratorConfig,
    QualityScoreWeights,
    SelectionConfig,
    ValidationThresholds,
)


@pytest.fixture
def sample_timeseries_df() -> pd.DataFrame:
    rng = np.random.default_rng(7)
    dates = pd.date_range("2024-01-01", periods=120, freq="D")
    n = len(dates)
    admissions = 40 + 5 * np.sin(2 * np.pi * np.arange(n) / 7) + rng.normal(0, 2, n)
    discharges = admissions * 0.9 + rng.normal(0, 1.5, n)
    return pd.DataFrame(
        {
            "date": dates.strftime("%Y-%m-%d"),
            "admissions": admissions,
            "discharges": discharges,
        }
    )


@pytest.fixture
def generator_config() -> GeneratorConfig:
    return GeneratorConfig(
        lag_windows=[1, 7],
        rolling_windows=[7, 14],
        rolling_stats=["mean", "std"],
        rolling_quantiles=[0.5],
        ewma_spans=[7],
        trend_window=14,
        momentum_window=7,
        volatility_window=14,
        rate_of_change_periods=[1, 7],
        rolling_zscore_window=14,
        difference_periods=[1, 7],
    )


@pytest.fixture
def validation_thresholds() -> ValidationThresholds:
    return ValidationThresholds()


@pytest.fixture
def selection_config() -> SelectionConfig:
    return SelectionConfig()


@pytest.fixture
def quality_weights() -> QualityScoreWeights:
    return QualityScoreWeights()
