"""
Baseline Models (Module 1).

Design rationale
-----------------
Every baseline here is the mandatory accuracy floor established in
Master Prompt 2's benchmarking protocol: any model family evaluated in
this suite (classical, ML, deep learning) must beat these before being
considered for champion selection. They are deliberately simple and
require zero hyperparameter tuning, which is itself part of their value —
a model family that can't beat "repeat last week's value" isn't earning
its complexity.

- **Last Value**: forecasts every future point as the last observed value.
- **Seasonal Naive**: forecasts each future point as the value from
  exactly one seasonal period earlier (e.g., same weekday last week) —
  the single most important baseline for operational data with a strong
  weekly cycle, per Phase 3's Seasonality Lab findings.
- **Moving Average**: forecasts every future point as the mean of the
  trailing `window` observations — smooths noise but still ignores trend.
- **Drift**: extrapolates the average historical rate of change forward
  linearly — the only baseline here that captures trend at all.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.benchmarking.base_forecaster import BaseForecaster, ForecastOutput
from src.utils.exceptions import ModelTrainingError


class LastValueForecaster(BaseForecaster):
    name = "last_value"
    category = "baseline"

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "LastValueForecaster":
        if y_train.empty:
            raise ModelTrainingError("LastValueForecaster requires at least one observation")
        self._last_value = float(y_train.iloc[-1])
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        return ForecastOutput(point_forecast=np.full(horizon, self._last_value))


class SeasonalNaiveForecaster(BaseForecaster):
    name = "seasonal_naive"
    category = "baseline"

    def __init__(self, seasonal_period: int = 7):
        self.seasonal_period = seasonal_period

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "SeasonalNaiveForecaster":
        if len(y_train) < self.seasonal_period:
            raise ModelTrainingError(
                f"SeasonalNaiveForecaster requires at least {self.seasonal_period} observations, got {len(y_train)}"
            )
        self._last_season = y_train.iloc[-self.seasonal_period:].values
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        reps = int(np.ceil(horizon / self.seasonal_period))
        forecast = np.tile(self._last_season, reps)[:horizon]
        return ForecastOutput(point_forecast=forecast)

    def get_params(self) -> dict:
        return {"seasonal_period": self.seasonal_period}


class MovingAverageForecaster(BaseForecaster):
    name = "moving_average"
    category = "baseline"

    def __init__(self, window: int = 7):
        self.window = window

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "MovingAverageForecaster":
        if len(y_train) < 2:
            raise ModelTrainingError("MovingAverageForecaster requires at least 2 observations")
        effective_window = min(self.window, len(y_train))
        self._mean = float(y_train.iloc[-effective_window:].mean())
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        return ForecastOutput(point_forecast=np.full(horizon, self._mean))

    def get_params(self) -> dict:
        return {"window": self.window}


class DriftForecaster(BaseForecaster):
    name = "drift"
    category = "baseline"

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "DriftForecaster":
        if len(y_train) < 2:
            raise ModelTrainingError("DriftForecaster requires at least 2 observations")
        self._last_value = float(y_train.iloc[-1])
        self._drift = float((y_train.iloc[-1] - y_train.iloc[0]) / (len(y_train) - 1))
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        steps = np.arange(1, horizon + 1)
        forecast = self._last_value + self._drift * steps
        return ForecastOutput(point_forecast=forecast)


def build_baseline_models(seasonal_period: int = 7, moving_average_window: int = 7) -> list[BaseForecaster]:
    """Factory returning one instance of every baseline model, for use by the Validation Engine."""
    return [
        LastValueForecaster(),
        SeasonalNaiveForecaster(seasonal_period=seasonal_period),
        MovingAverageForecaster(window=moving_average_window),
        DriftForecaster(),
    ]
