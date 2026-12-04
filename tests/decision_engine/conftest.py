"""Shared pytest fixtures for the Decision Intelligence Engine test suite."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.decision_engine.forecast_generator import MetricForecast


@pytest.fixture
def occupancy_series() -> pd.Series:
    rng = np.random.default_rng(2)
    return pd.Series(0.6 + 0.05 * np.sin(np.linspace(0, 10, 60)) + rng.normal(0, 0.01, 60))


@pytest.fixture
def sample_occupancy_forecast() -> MetricForecast:
    dates = [f"2026-02-{i+1:02d}" for i in range(7)]
    return MetricForecast(
        metric="occupancy_rate", model_name="seasonal_naive", dates=dates,
        point_forecast=[0.70, 0.72, 0.75, 0.80, 0.90, 0.96, 0.80],
        lower_bound=[0.65, 0.67, 0.70, 0.75, 0.85, 0.91, 0.75],
        upper_bound=[0.75, 0.77, 0.80, 0.85, 0.95, 1.00, 0.85],
        interval_is_approximate=True, historical_mean=0.65, historical_std=0.05,
    )


@pytest.fixture
def sample_admissions_forecast() -> MetricForecast:
    dates = [f"2026-02-{i+1:02d}" for i in range(7)]
    return MetricForecast(
        metric="admissions", model_name="seasonal_naive", dates=dates,
        point_forecast=[45.0, 46.0, 44.0, 60.0, 47.0, 46.0, 45.0],
        lower_bound=[40.0, 41.0, 39.0, 55.0, 42.0, 41.0, 40.0],
        upper_bound=[50.0, 51.0, 49.0, 65.0, 52.0, 51.0, 50.0],
        interval_is_approximate=True, historical_mean=42.0, historical_std=5.0,
    )
