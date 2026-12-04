"""
Machine Learning Models (Module 3).

Design rationale
-----------------
All five models here are `uses_engineered_features = True`: they consume
Phase 2's Feature Store columns directly as `X_train`/`X_future` rather
than the raw target series, following the interface contract documented
in `base_forecaster.py`. This is the natural fit for tree-based/linear
models, which have no inherent sense of time and rely entirely on
engineered lag/rolling/calendar features to encode temporal structure —
exactly the tradeoff documented for this model family in Master Prompt 2
and reaffirmed by Phase 3's Strategy Engine.

Linear Regression is included specifically as an interpretable sanity
check above the baselines (its coefficients are directly readable), while
the four tree ensembles are included to compare general-purpose
gradient-boosting/bagging approaches against each other under identical
features — differences between XGBoost/LightGBM/CatBoost on the same
feature set mostly reflect regularization and split-finding strategy
differences, which is itself useful information for the Champion
Selection Engine.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from xgboost import XGBRegressor

from src.benchmarking.base_forecaster import BaseForecaster, ForecastOutput
from src.utils.exceptions import ModelPredictionError, ModelTrainingError


class _FeatureBasedForecaster(BaseForecaster):
    """Shared fit/predict logic for every sklearn-compatible feature-based regressor."""

    uses_engineered_features = True
    category = "machine_learning"

    def __init__(self, estimator):
        self._estimator = estimator
        self._feature_columns: list[str] | None = None

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "_FeatureBasedForecaster":
        if X_train is None or X_train.empty:
            raise ModelTrainingError(f"{self.name} requires engineered features (X_train) but none were provided")
        aligned = X_train.loc[y_train.index].copy()
        aligned = aligned.fillna(aligned.median(numeric_only=True))
        self._feature_columns = list(aligned.columns)
        try:
            self._estimator.fit(aligned.values, y_train.values)
        except Exception as exc:  # noqa: BLE001
            raise ModelTrainingError(f"{self.name} failed to fit: {exc}") from exc
        return self

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        if X_future is None or X_future.empty:
            raise ModelPredictionError(f"{self.name} requires engineered features (X_future) for prediction")
        if self._feature_columns is None:
            raise ModelPredictionError(f"{self.name} has not been fit yet")
        rows = X_future.iloc[:horizon][self._feature_columns].fillna(0)
        predictions = self._estimator.predict(rows.values)
        return ForecastOutput(point_forecast=np.asarray(predictions))

    def get_params(self) -> dict:
        try:
            return self._estimator.get_params()
        except AttributeError:
            return {}

    @property
    def fitted_estimator(self):
        """Exposes the underlying sklearn-compatible estimator for SHAP/feature-importance use."""
        return self._estimator

    @property
    def feature_columns(self) -> list[str] | None:
        return self._feature_columns


class LinearRegressionForecaster(_FeatureBasedForecaster):
    name = "linear_regression"
    is_interpretable_natively = True

    def __init__(self, alpha: float = 1.0, random_state: int = 42):
        super().__init__(Ridge(alpha=alpha, random_state=random_state))


class RandomForestForecaster(_FeatureBasedForecaster):
    name = "random_forest"

    def __init__(self, n_estimators: int = 200, max_depth: int | None = 8, min_samples_leaf: int = 1, random_state: int = 42):
        super().__init__(
            RandomForestRegressor(
                n_estimators=n_estimators, max_depth=max_depth, min_samples_leaf=min_samples_leaf,
                random_state=random_state, n_jobs=-1,
            )
        )


class GradientBoostingForecaster(_FeatureBasedForecaster):
    name = "gradient_boosting"

    def __init__(
        self, n_estimators: int = 150, max_depth: int = 3, learning_rate: float = 0.05,
        subsample: float = 0.9, random_state: int = 42,
    ):
        super().__init__(
            GradientBoostingRegressor(
                n_estimators=n_estimators, max_depth=max_depth, learning_rate=learning_rate,
                subsample=subsample, random_state=random_state,
            )
        )


class XGBoostForecaster(_FeatureBasedForecaster):
    name = "xgboost"

    def __init__(
        self, n_estimators: int = 200, max_depth: int = 5, learning_rate: float = 0.05,
        subsample: float = 1.0, random_state: int = 42,
    ):
        super().__init__(
            XGBRegressor(
                n_estimators=n_estimators, max_depth=max_depth, learning_rate=learning_rate,
                subsample=subsample, random_state=random_state, verbosity=0, n_jobs=-1,
            )
        )


class LightGBMForecaster(_FeatureBasedForecaster):
    name = "lightgbm"

    def __init__(
        self, n_estimators: int = 200, max_depth: int = -1, num_leaves: int = 31,
        learning_rate: float = 0.05, random_state: int = 42,
    ):
        super().__init__(
            LGBMRegressor(
                n_estimators=n_estimators, max_depth=max_depth, num_leaves=num_leaves,
                learning_rate=learning_rate, random_state=random_state, verbosity=-1, n_jobs=-1,
            )
        )


class CatBoostForecaster(_FeatureBasedForecaster):
    name = "catboost"

    def __init__(self, iterations: int = 200, depth: int = 6, learning_rate: float = 0.05, random_state: int = 42):
        super().__init__(
            CatBoostRegressor(
                iterations=iterations, depth=depth, learning_rate=learning_rate,
                random_state=random_state, verbose=False,
            )
        )


def build_ml_models(random_state: int = 42) -> list[BaseForecaster]:
    """Factory returning one instance of every machine learning model, for use by the Validation Engine."""
    return [
        LinearRegressionForecaster(random_state=random_state),
        RandomForestForecaster(random_state=random_state),
        GradientBoostingForecaster(random_state=random_state),
        XGBoostForecaster(random_state=random_state),
        LightGBMForecaster(random_state=random_state),
        CatBoostForecaster(random_state=random_state),
    ]
