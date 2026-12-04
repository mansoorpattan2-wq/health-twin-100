"""Shared pytest fixtures for the Forecast Benchmark Suite test suite."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def seasonal_series() -> pd.Series:
    """A synthetic 150-day series with clear weekly seasonality and mild trend —
    long enough to support walk-forward validation with multiple folds."""
    rng = np.random.default_rng(5)
    n = 150
    trend = np.linspace(0, 3, n)
    weekly = 6 * np.sin(2 * np.pi * np.arange(n) / 7)
    values = 40 + trend + weekly + rng.normal(0, 1.5, n)
    return pd.Series(values)


@pytest.fixture
def feature_matrix(seasonal_series) -> pd.DataFrame:
    """A small aligned feature matrix — lag and rolling-mean features derived
    from the fixture series, matching what Phase 2's Feature Store would provide."""
    df = pd.DataFrame(index=seasonal_series.index)
    df["lag_1"] = seasonal_series.shift(1)
    df["lag_7"] = seasonal_series.shift(7)
    df["rolling_mean_7"] = seasonal_series.shift(1).rolling(7).mean()
    return df.fillna(0)
