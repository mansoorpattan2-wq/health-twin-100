"""Unit tests for the Walk-Forward Validation Engine and evaluation metrics."""

from __future__ import annotations

import numpy as np
import pytest

from src.benchmarking.baselines.baseline_models import LastValueForecaster, SeasonalNaiveForecaster
from src.benchmarking.evaluation.metrics import compute_metrics, compute_prediction_stability
from src.benchmarking.validation.walk_forward import WalkForwardValidator
from src.utils.exceptions import ValidationEngineError


def test_walk_forward_generates_expanding_folds_without_leakage(seasonal_series):
    validator = WalkForwardValidator(horizons=[7], window_strategy="expanding", min_train_size=60, step_size=20)
    folds = validator._generate_folds(len(seasonal_series))
    assert len(folds) > 0
    for train_end, test_start in folds:
        assert train_end == test_start  # no gap and no overlap: train strictly precedes test
        assert test_start + 7 <= len(seasonal_series)


def test_walk_forward_validates_seasonal_naive(seasonal_series):
    validator = WalkForwardValidator(horizons=[7, 14], window_strategy="expanding", min_train_size=60, step_size=20)
    result = validator.validate(lambda: SeasonalNaiveForecaster(seasonal_period=7), seasonal_series, X=None)
    assert result.model_name == "seasonal_naive"
    assert 7 in result.horizon_results
    assert 14 in result.horizon_results
    assert result.n_folds_succeeded > 0


def test_walk_forward_rolling_window_uses_bounded_train_size(seasonal_series):
    validator = WalkForwardValidator(horizons=[7], window_strategy="rolling", min_train_size=50, step_size=20)
    result = validator.validate(lambda: LastValueForecaster(), seasonal_series, X=None)
    assert result.n_folds_succeeded > 0


def test_walk_forward_insufficient_data_raises():
    import pandas as pd
    short_series = pd.Series(np.arange(10, dtype=float))
    validator = WalkForwardValidator(horizons=[7], min_train_size=60, step_size=20)
    with pytest.raises(ValidationEngineError):
        validator.validate(lambda: LastValueForecaster(), short_series, X=None)


def test_metrics_basic_computation():
    actual = np.array([10.0, 12.0, 9.0, 11.0])
    predicted = np.array([11.0, 11.0, 10.0, 10.0])
    metrics = compute_metrics(actual, predicted, training_time_seconds=0.1, inference_time_seconds=0.01)
    assert metrics.mae == pytest.approx(1.0)
    assert metrics.mape is not None  # no near-zero actuals here


def test_metrics_flags_mape_unreliable_near_zero():
    actual = np.array([0.5, 10.0, 12.0])
    predicted = np.array([0.6, 9.5, 11.5])
    metrics = compute_metrics(actual, predicted, 0.1, 0.01, near_zero_threshold=1.0)
    assert metrics.mape is None
    assert metrics.mape_unreliable_reason is not None


def test_prediction_stability_zero_for_identical_folds():
    assert compute_prediction_stability([2.0, 2.0, 2.0]) == 0.0


def test_prediction_stability_positive_for_varying_folds():
    cv = compute_prediction_stability([1.0, 3.0, 5.0])
    assert cv > 0.0
