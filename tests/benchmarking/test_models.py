"""Unit tests for baseline, classical, and machine learning forecasting models."""

from __future__ import annotations

import numpy as np
import pytest

from src.benchmarking.baselines.baseline_models import (
    DriftForecaster, LastValueForecaster, MovingAverageForecaster, SeasonalNaiveForecaster, build_baseline_models,
)
from src.benchmarking.classical.classical_models import ARIMAForecaster, ETSForecaster
from src.benchmarking.machine_learning.ml_models import LinearRegressionForecaster, RandomForestForecaster
from src.utils.exceptions import ModelPredictionError, ModelTrainingError


def test_last_value_forecaster_repeats_final_observation(seasonal_series):
    model = LastValueForecaster().fit(seasonal_series)
    output = model.predict(horizon=5)
    assert np.allclose(output.point_forecast, seasonal_series.iloc[-1])


def test_seasonal_naive_repeats_last_season(seasonal_series):
    model = SeasonalNaiveForecaster(seasonal_period=7).fit(seasonal_series)
    output = model.predict(horizon=7)
    assert np.allclose(output.point_forecast, seasonal_series.iloc[-7:].values)


def test_seasonal_naive_insufficient_data_raises():
    import pandas as pd
    short_series = pd.Series([1.0, 2.0, 3.0])
    with pytest.raises(ModelTrainingError):
        SeasonalNaiveForecaster(seasonal_period=7).fit(short_series)


def test_moving_average_forecaster(seasonal_series):
    model = MovingAverageForecaster(window=7).fit(seasonal_series)
    output = model.predict(horizon=3)
    expected = seasonal_series.iloc[-7:].mean()
    assert np.allclose(output.point_forecast, expected)


def test_drift_forecaster_extrapolates_linearly(seasonal_series):
    model = DriftForecaster().fit(seasonal_series)
    output = model.predict(horizon=10)
    assert len(output.point_forecast) == 10
    # drift forecast should be monotonic since the underlying series has a positive linear trend component
    assert output.point_forecast[-1] != output.point_forecast[0]


def test_build_baseline_models_returns_four_models():
    models = build_baseline_models()
    names = {m.name for m in models}
    assert names == {"last_value", "seasonal_naive", "moving_average", "drift"}


def test_arima_fits_and_predicts(seasonal_series):
    model = ARIMAForecaster(p=1, d=0, q=1).fit(seasonal_series)
    output = model.predict(horizon=5)
    assert len(output.point_forecast) == 5
    assert output.lower_bound is not None and output.upper_bound is not None


def test_ets_fits_and_predicts_with_seasonality(seasonal_series):
    model = ETSForecaster(seasonal_period=7, enable_seasonal=True).fit(seasonal_series)
    output = model.predict(horizon=7)
    assert len(output.point_forecast) == 7


def test_ets_insufficient_data_for_seasonal_raises():
    import pandas as pd
    short_series = pd.Series(np.arange(5, dtype=float))
    with pytest.raises(ModelTrainingError):
        ETSForecaster(seasonal_period=7, enable_seasonal=True).fit(short_series)


def test_linear_regression_requires_features(seasonal_series):
    model = LinearRegressionForecaster()
    with pytest.raises(ModelTrainingError):
        model.fit(seasonal_series, X_train=None)


def test_random_forest_fits_and_predicts(seasonal_series, feature_matrix):
    model = RandomForestForecaster(n_estimators=20, random_state=42)
    model.fit(seasonal_series, feature_matrix)
    output = model.predict(horizon=5, X_future=feature_matrix.iloc[:5])
    assert len(output.point_forecast) == 5


def test_random_forest_predict_without_features_raises(seasonal_series, feature_matrix):
    model = RandomForestForecaster(n_estimators=20, random_state=42)
    model.fit(seasonal_series, feature_matrix)
    with pytest.raises(ModelPredictionError):
        model.predict(horizon=5, X_future=None)
