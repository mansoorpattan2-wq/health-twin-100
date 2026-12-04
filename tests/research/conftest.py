"""Shared pytest fixtures for the ForecastLab AI test suite."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def seasonal_df() -> pd.DataFrame:
    """A synthetic series with clear weekly seasonality, mild trend, and enough history
    (200 days) to support STL decomposition and stationarity/ACF tests reliably."""
    rng = np.random.default_rng(11)
    dates = pd.date_range("2024-01-01", periods=200, freq="D")
    n = len(dates)
    trend = np.linspace(0, 5, n)
    weekly = 8 * np.sin(2 * np.pi * np.arange(n) / 7)
    admissions = 40 + trend + weekly + rng.normal(0, 2, n)
    discharges = admissions * 0.9 + rng.normal(0, 1.5, n)
    return pd.DataFrame(
        {
            "date": dates.strftime("%Y-%m-%d"),
            "admissions": admissions,
            "discharges": discharges,
        }
    )


@pytest.fixture
def short_df() -> pd.DataFrame:
    """A deliberately short series (10 days) to exercise 'insufficient data' branches."""
    dates = pd.date_range("2024-01-01", periods=10, freq="D")
    return pd.DataFrame({"date": dates.strftime("%Y-%m-%d"), "admissions": np.arange(10, dtype=float)})


@pytest.fixture
def feature_df(seasonal_df) -> pd.DataFrame:
    """Adds a few engineered-style columns, including a perfectly redundant pair, to
    exercise the Correlation Lab's high-correlation and clustering logic."""
    df = seasonal_df.copy()
    df["admissions_lag_1"] = df["admissions"].shift(1)
    df["admissions_lag_7"] = df["admissions"].shift(7)
    df["admissions_rolling_7_mean"] = df["admissions"].rolling(7).mean()
    df["admissions_duplicate"] = df["admissions_rolling_7_mean"]  # perfectly redundant by construction
    return df
