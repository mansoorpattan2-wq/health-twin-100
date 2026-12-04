"""
Classical Forecasting (Module 2).

Design rationale
-----------------
Model orders/configuration are informed by Phase 3's diagnostics rather
than fixed defaults, per the brief's instruction to "use diagnostics from
Phase 3 to configure models appropriately":

- **ARIMA**: the differencing order `d` is set from the Stationarity
  Lab's recommendation (0 if no differencing was recommended, 1 if first
  differencing was recommended) rather than guessed.
- **SARIMA**: additionally takes the seasonal period directly from Phase
  3's configured `seasonal_period` (which itself came from the
  Seasonality Lab's dominant-cycle finding), so the seasonal order isn't
  a hardcoded "7" disconnected from what was actually detected.
- **ETS (Holt-Winters)**: seasonal component is only enabled if Phase 3's
  Seasonality Lab found the dominant cycle strength above a minimal
  threshold — enabling a seasonal component on a non-seasonal series
  just adds noisy parameters ETS then has to fit around.

All three explicitly document their assumptions (stationarity/seasonality
requirements, sensitivity to outliers) in their docstrings, since a
reviewer comparing these against the baselines needs to know what each
model assumes to interpret why it might over/under-perform.
"""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from src.benchmarking.base_forecaster import BaseForecaster, ForecastOutput
from src.utils.exceptions import ModelTrainingError


class ARIMAForecaster(BaseForecaster):
    """
    Assumes the series (after applying order `d` differencing) is
    stationary and linear in its own lags — sensitive to outliers, which
    can distort the fitted AR/MA coefficients; does not model seasonality
    (use SARIMAForecaster if Phase 3 found meaningful seasonal strength).
    """

    name = "arima"
    category = "classical"
    supports_confidence_intervals = True

    def __init__(self, p: int = 2, d: int = 0, q: int = 2):
        self.p, self.d, self.q = p, d, q

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "ARIMAForecaster":
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self._model = ARIMA(y_train.values, order=(self.p, self.d, self.q)).fit()
        except Exception as exc:  # noqa: BLE001
            raise ModelTrainingError(f"ARIMA({self.p},{self.d},{self.q}) failed to fit: {exc}") from exc
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        forecast_result = self._model.get_forecast(steps=horizon)
        mean = forecast_result.predicted_mean
        conf_int = forecast_result.conf_int(alpha=0.20)  # 80% interval, consistent with Master Prompt 2
        return ForecastOutput(point_forecast=np.asarray(mean), lower_bound=conf_int[:, 0], upper_bound=conf_int[:, 1])

    def get_params(self) -> dict:
        return {"p": self.p, "d": self.d, "q": self.q}


class SARIMAForecaster(BaseForecaster):
    """
    Extends ARIMA with a seasonal component — assumes a stable seasonal
    pattern of fixed period `seasonal_period` (informed by Phase 3's
    Seasonality Lab); the most parameter-heavy classical model here, so
    it needs more history than plain ARIMA to fit reliably (recommend
    >= 3 full seasonal cycles, consistent with Phase 3's own STL minimum).
    """

    name = "sarima"
    category = "classical"
    supports_confidence_intervals = True

    def __init__(self, p: int = 1, d: int = 0, q: int = 1, seasonal_period: int = 7, P: int = 1, D: int = 0, Q: int = 1):
        self.p, self.d, self.q = p, d, q
        self.P, self.D, self.Q = P, D, Q
        self.seasonal_period = seasonal_period

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "SARIMAForecaster":
        if len(y_train) < self.seasonal_period * 2:
            raise ModelTrainingError(
                f"SARIMA requires at least {self.seasonal_period * 2} observations for a period of "
                f"{self.seasonal_period}, got {len(y_train)}"
            )
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self._model = ARIMA(
                    y_train.values,
                    order=(self.p, self.d, self.q),
                    seasonal_order=(self.P, self.D, self.Q, self.seasonal_period),
                ).fit()
        except Exception as exc:  # noqa: BLE001
            raise ModelTrainingError(f"SARIMA failed to fit: {exc}") from exc
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        forecast_result = self._model.get_forecast(steps=horizon)
        mean = forecast_result.predicted_mean
        conf_int = forecast_result.conf_int(alpha=0.20)
        return ForecastOutput(point_forecast=np.asarray(mean), lower_bound=conf_int[:, 0], upper_bound=conf_int[:, 1])

    def get_params(self) -> dict:
        return {
            "order": (self.p, self.d, self.q),
            "seasonal_order": (self.P, self.D, self.Q, self.seasonal_period),
        }


class ETSForecaster(BaseForecaster):
    """
    Holt-Winters exponential smoothing — assumes an additive (or
    multiplicative) trend/seasonal decomposition; more robust to short
    history than SARIMA but less flexible about irregular dynamics;
    seasonal component should only be enabled when Phase 3 found
    meaningful seasonal strength (see `enable_seasonal` parameter).
    """

    name = "ets"
    category = "classical"
    supports_confidence_intervals = False

    def __init__(self, seasonal_period: int = 7, enable_seasonal: bool = True, enable_trend: bool = True):
        self.seasonal_period = seasonal_period
        self.enable_seasonal = enable_seasonal
        self.enable_trend = enable_trend

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "ETSForecaster":
        min_required = self.seasonal_period * 2 if self.enable_seasonal else 10
        if len(y_train) < min_required:
            raise ModelTrainingError(f"ETS requires at least {min_required} observations, got {len(y_train)}")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                self._model = ExponentialSmoothing(
                    y_train.values,
                    trend="add" if self.enable_trend else None,
                    seasonal="add" if self.enable_seasonal else None,
                    seasonal_periods=self.seasonal_period if self.enable_seasonal else None,
                    initialization_method="estimated",
                ).fit()
        except Exception as exc:  # noqa: BLE001
            raise ModelTrainingError(f"ETS failed to fit: {exc}") from exc
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        forecast = self._model.forecast(horizon)
        return ForecastOutput(point_forecast=np.asarray(forecast))

    def get_params(self) -> dict:
        return {
            "seasonal_period": self.seasonal_period,
            "enable_seasonal": self.enable_seasonal,
            "enable_trend": self.enable_trend,
        }


def build_classical_models(
    seasonal_period: int, recommended_transformation: str, seasonality_strength: float
) -> list[BaseForecaster]:
    """
    Factory that configures each classical model using Phase 3 diagnostics:
    `recommended_transformation` (from the Stationarity Lab) sets ARIMA/SARIMA's
    differencing order; `seasonality_strength` (from the Seasonality Lab) gates
    whether ETS's seasonal component is enabled.
    """
    d = 1 if "differencing" in recommended_transformation.lower() else 0
    enable_seasonal = seasonality_strength > 0.2
    return [
        ARIMAForecaster(p=2, d=d, q=2),
        SARIMAForecaster(p=1, d=d, q=1, seasonal_period=seasonal_period),
        ETSForecaster(seasonal_period=seasonal_period, enable_seasonal=enable_seasonal, enable_trend=True),
    ]
