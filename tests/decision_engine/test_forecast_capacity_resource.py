"""Unit tests for the Forecast Generator, Capacity Intelligence Engine, and Resource Planning Engine."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.capacity_engine.capacity_intelligence import CapacityIntelligenceEngine
from src.decision_engine.configuration.decision_config import CapacitySettings, ResourceSettings
from src.decision_engine.forecast_generator import ForecastGenerator, MetricForecast
from src.resource_planner.resource_planning import ResourcePlanningEngine
from src.utils.exceptions import CapacityComputationError


def test_forecast_generator_seasonal_naive_produces_horizon_length():
    dates = pd.Series(pd.date_range("2026-01-01", periods=30, freq="D").strftime("%Y-%m-%d"))
    series = pd.Series(40 + 5 * np.sin(np.arange(30) / 3))
    gen = ForecastGenerator(seasonal_period=7)
    forecast = gen.generate("admissions", series, dates, horizon=7)
    assert len(forecast.point_forecast) == 7
    assert len(forecast.dates) == 7
    assert forecast.interval_is_approximate is True


def test_forecast_generator_dates_continue_after_last_observed_date():
    dates = pd.Series(["2026-01-01", "2026-01-02", "2026-01-03"] + [f"2026-01-{d:02d}" for d in range(4, 22)])
    series = pd.Series(np.arange(20, dtype=float))
    gen = ForecastGenerator(seasonal_period=7)
    forecast = gen.generate("admissions", series, dates, horizon=3)
    assert forecast.dates[0] == "2026-01-22"


def test_capacity_engine_status_coherent_with_health_score(occupancy_series):
    """Regression test for the real bug found during Phase 6 validation: NORMAL status paired with
    a misleadingly low (31%) health score. A NORMAL status must correspond to a high health score."""
    settings = CapacitySettings(total_bed_capacity=60, stress_warning_threshold=0.85, stress_critical_threshold=0.95)
    engine = CapacityIntelligenceEngine(settings)
    calm_forecast = MetricForecast(
        metric="occupancy_rate", model_name="seasonal_naive", dates=["2026-02-01", "2026-02-02"],
        point_forecast=[0.60, 0.61], lower_bound=[0.55, 0.56], upper_bound=[0.65, 0.66],
        interval_is_approximate=True, historical_mean=0.60, historical_std=0.02,
    )
    report = engine.analyze(occupancy_series, calm_forecast)
    assert report.capacity_status == "normal"
    assert report.capacity_health_score > 0.7  # must be coherent with "normal", not e.g. 0.31


def test_capacity_engine_critical_status_on_high_forecast(occupancy_series, sample_occupancy_forecast):
    settings = CapacitySettings(total_bed_capacity=60, stress_warning_threshold=0.85, stress_critical_threshold=0.95)
    engine = CapacityIntelligenceEngine(settings)
    report = engine.analyze(occupancy_series, sample_occupancy_forecast)  # peaks at 0.96
    assert report.capacity_status == "critical"
    assert len(report.expected_stress_days) > 0


def test_capacity_engine_empty_series_raises():
    settings = CapacitySettings()
    engine = CapacityIntelligenceEngine(settings)
    with pytest.raises(CapacityComputationError):
        engine.analyze(pd.Series(dtype=float), None)


def test_resource_planning_flags_shortfall_on_high_occupancy(sample_occupancy_forecast):
    capacity = CapacitySettings(total_bed_capacity=60)
    resources = ResourceSettings(patients_per_nurse=4.0)
    engine = ResourcePlanningEngine(capacity, resources)
    report = engine.plan(sample_occupancy_forecast, current_nurses=2.0, current_case_workers=2.0, current_support_staff=2.0)
    nurse_projection = next(p for p in report.projections if p.resource_type == "medical_staff_nurses")
    assert nurse_projection.shortfall_ratio > 0.10
    assert "Increase" in nurse_projection.recommendation


def test_resource_planning_no_shortfall_with_adequate_staffing(sample_occupancy_forecast):
    capacity = CapacitySettings(total_bed_capacity=60)
    resources = ResourceSettings(patients_per_nurse=4.0)
    engine = ResourcePlanningEngine(capacity, resources)
    report = engine.plan(sample_occupancy_forecast, current_nurses=100.0, current_case_workers=100.0, current_support_staff=100.0)
    assert report.max_shortfall_ratio <= 0.0


def test_forecast_generator_supports_all_baselines():
    dates = pd.Series(pd.date_range("2026-01-01", periods=30, freq="D").strftime("%Y-%m-%d"))
    series = pd.Series(40 + 5 * np.sin(np.arange(30) / 3))
    gen = ForecastGenerator(seasonal_period=7)
    for model_name in ("last_value", "seasonal_naive", "moving_average", "drift"):
        fc = gen.generate("admissions", series, dates, horizon=5, model_name=model_name)
        assert len(fc.point_forecast) == 5
        assert fc.model_name == model_name
        assert fc.interval_is_approximate is True


def test_forecast_generator_supports_classical_models_and_preserves_native_intervals():
    rng = np.random.default_rng(42)
    dates = pd.Series(pd.date_range("2026-01-01", periods=60, freq="D").strftime("%Y-%m-%d"))
    series = pd.Series(40 + 5 * np.sin(2 * np.pi * np.arange(60) / 7) + rng.normal(0, 1.0, 60))
    gen = ForecastGenerator(seasonal_period=7)

    arima_fc = gen.generate("admissions", series, dates, horizon=5, model_name="arima", model_params={"p": 1, "d": 0, "q": 1})
    assert len(arima_fc.point_forecast) == 5
    assert arima_fc.interval_is_approximate is False

    sarima_fc = gen.generate(
        "admissions", series, dates, horizon=5, model_name="sarima",
        model_params={"order": [1, 0, 1], "seasonal_order": [1, 0, 1, 7]},
    )
    assert len(sarima_fc.point_forecast) == 5
    assert sarima_fc.interval_is_approximate is False

    ets_fc = gen.generate("admissions", series, dates, horizon=5, model_name="ets")
    assert len(ets_fc.point_forecast) == 5
    assert ets_fc.interval_is_approximate is True


def test_forecast_generator_supports_ml_with_features_and_refuses_fabrication():
    from src.utils.exceptions import ModelPredictionError

    rng = np.random.default_rng(42)
    n = 60
    dates = pd.Series(pd.date_range("2026-01-01", periods=n, freq="D").strftime("%Y-%m-%d"))
    series = pd.Series(40 + 5 * np.sin(2 * np.pi * np.arange(n) / 7) + rng.normal(0, 0.5, n))
    X = pd.DataFrame({
        "lag_1": series.shift(1).fillna(40.0),
        "lag_7": series.shift(7).fillna(40.0),
    })
    gen = ForecastGenerator(seasonal_period=7)

    for ml_name in ("linear_regression", "random_forest", "xgboost", "lightgbm", "catboost"):
        fc = gen.generate(
            "admissions", series, dates, horizon=5, model_name=ml_name,
            X_train=X, X_future=X.iloc[-5:],
        )
        assert len(fc.point_forecast) == 5
        assert fc.model_name == ml_name
        assert fc.interval_is_approximate is True

        # Must refuse to fabricate when X_future is omitted or insufficient
        with pytest.raises(ModelPredictionError):
            gen.generate("admissions", series, dates, horizon=5, model_name=ml_name, X_train=X, X_future=None)
