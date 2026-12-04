"""
Base Forecaster Interface.

Design rationale
-----------------
This single interface is what makes the Benchmark Suite an actual suite
rather than four disconnected training scripts: the Validation Engine
(Module 5) drives every model family — baselines, classical statistical
models, gradient-boosted trees — through the exact same `fit`/`predict`
contract, so walk-forward validation code is written once and never
branches on model type.

Two model "shapes" are unified here:

- **Target-only models** (baselines, ARIMA/SARIMA/ETS) look only at the
  historical target series and forecast forward recursively — they
  receive `X_train`/`X_future` but are free to ignore them.
- **Feature-based models** (Linear Regression, Random Forest, XGBoost,
  LightGBM, CatBoost) consume Phase 2's engineered feature columns as
  `X_train`/`X_future`, aligned by row, and predict the target directly
  from features at that row — no recursive simulation needed, since Phase
  2's features are already anti-leakage (each feature at row t depends
  only on data strictly before t). This is a deliberate simplification:
  walk-forward evaluation here answers "how well would this model predict
  the target at date t given the features Phase 2 would have computed as
  of date t," which is exactly what a deployed model would see at
  inference time — not a leakage shortcut.

Every model additionally reports `supports_confidence_intervals` and
`is_interpretable_natively` as class-level facts (not computed), because
these are structural properties of the model family that the Forecast
Reliability Center (Module 12) and Champion Selection Engine (Module 11)
need to know regardless of any particular fit.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass
class ForecastOutput:
    """Standardized prediction output every model family must return."""

    point_forecast: np.ndarray
    lower_bound: np.ndarray | None = None  # None if the model doesn't support intervals
    upper_bound: np.ndarray | None = None


class BaseForecaster(ABC):
    """Abstract interface every forecasting model in the Benchmark Suite must implement."""

    #: Human-readable model family name, used in logs, registry, model cards, and reports.
    name: str = "base_forecaster"
    #: Category used by the Champion Selection Engine and reports to group models.
    category: str = "uncategorized"  # baseline | classical | machine_learning | deep_learning
    #: Whether this model family can natively produce prediction intervals.
    supports_confidence_intervals: bool = False
    #: Whether this model family is interpretable without a post-hoc explainer (e.g., linear coefficients).
    is_interpretable_natively: bool = False
    #: Whether this model uses Phase 2 engineered features (True) or only the raw target series (False).
    uses_engineered_features: bool = False

    @abstractmethod
    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "BaseForecaster":
        """Fit the model on historical target values (and optionally engineered features)."""
        raise NotImplementedError

    @abstractmethod
    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        """Produce a forecast `horizon` steps ahead (using X_future rows for feature-based models)."""
        raise NotImplementedError

    def get_params(self) -> dict:
        """Return the hyperparameters currently configured on this model instance."""
        return {}
