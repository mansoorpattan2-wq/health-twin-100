"""Comprehensive tests for Phase 0.3 UAC multi-horizon benchmarking, calibration, and serving."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.benchmarking.machine_learning.ml_models import GradientBoostingForecaster
from src.benchmarking.model_registry.benchmark_registry import (
    BenchmarkModelRegistry,
    build_forecaster,
    supported_forecaster_names,
)
from src.decision_engine.forecast_generator import ForecastGenerator
from src.uac.benchmarking import (
    UACBenchmarkConfig,
    UACBenchmarkEngine,
    UACDirectHorizonForecaster,
    _fold_local_select_and_impute,
    build_origin_strict_features,
    compute_uac_metrics,
    count_scheduled_reporting_steps,
    next_scheduled_reporting_date,
)
from src.uac.calibration import (
    evaluate_empirical_quantile_intervals,
    evaluate_native_intervals,
    evaluate_rolling_conformal_intervals,
)
from src.uac.serving import UACForecastServer
from src.utils.exceptions import ModelPredictionError


def test_gradient_boosting_registered_and_persists(tmp_path):
    assert "gradient_boosting" in supported_forecaster_names()
    mdl = build_forecaster("gradient_boosting", params={"n_estimators": 20, "max_depth": 2})
    assert isinstance(mdl, GradientBoostingForecaster)

    rng = np.random.default_rng(42)
    X = pd.DataFrame({"f1": rng.normal(size=40), "f2": rng.normal(size=40)})
    y = pd.Series(2.0 * X["f1"] + 10.0)
    mdl.fit(y, X)
    out = mdl.predict(5, X_future=X.iloc[:5])
    assert len(out.point_forecast) == 5

    reg = BenchmarkModelRegistry(tmp_path / "reg")
    art = reg.save_model("r1", "gradient_boosting", mdl, target_column="hhs_discharges")
    loaded = reg.load_model(art)
    out2 = loaded["model"].predict(5, X_future=X.iloc[:5])
    assert np.allclose(out.point_forecast, out2.point_forecast)


def test_irregular_schedule_and_calendar_horizon_mapping():
    # Origin is Thursday 2025-01-02 -> +30d = Feb 1 (Sat) -> schedules to Feb 2 (Sun)
    orig = pd.Timestamp("2025-01-02")
    req = orig + pd.Timedelta(days=30)
    sched = next_scheduled_reporting_date(req)
    assert sched == pd.Timestamp("2025-02-02")
    assert sched.day_of_week == 6  # Sunday
    steps = count_scheduled_reporting_steps(orig, sched)
    assert 18 <= steps <= 25

    dates = pd.Series(pd.date_range("2024-01-01", periods=100, freq="D").strftime("%Y-%m-%d"))
    # Filter to Sun-Thu
    dt = pd.to_datetime(dates)
    dates_uac = dates[dt.dt.day_of_week.isin({0, 1, 2, 3, 6})].reset_index(drop=True)
    pairs_obs = UACBenchmarkEngine._build_target_pairs(
        dates_uac, {"key": "obs_2", "type": "obs", "value": 2}
    )
    pairs_cal = UACBenchmarkEngine._build_target_pairs(
        dates_uac, {"key": "cal_7d", "type": "cal", "value": 7}, max_slip_days=4
    )
    assert all(p["origin_idx"] < p["target_idx"] for p in pairs_obs.values())
    assert all(p["realized_cal_days"] >= 7 for p in pairs_cal.values())


def test_fold_local_preprocessing_and_feature_selection_isolated():
    rng = np.random.default_rng(7)
    X_full = pd.DataFrame(
        {
            "sig": np.concatenate([rng.normal(0, 1, 50), rng.normal(1000, 1, 20)]),
            "noise": rng.normal(0, 1, 70),
            "const": np.ones(70),
        }
    )
    # Introduce NaN in row 0 so median imputation happens
    X_full.loc[0, "sig"] = np.nan
    y_train = 3.0 * X_full.iloc[:50]["sig"].fillna(0.0) + 5.0
    X_train = X_full.iloc[:50]

    sel, med = _fold_local_select_and_impute(X_train, y_train, always_keep=[], top_k=2)
    assert "const" not in sel
    assert "sig" in sel
    # Training median must come ONLY from train rows (~0), NOT future rows (~1000)
    assert abs(med["sig"]) < 5.0


def test_metrics_exclude_mape_near_zero_and_compute_wape_bias():
    act = np.array([10.0, 0.0, 20.0, 30.0])
    pred = np.array([12.0, 2.0, 18.0, 34.0])
    m = compute_uac_metrics(act, pred, fold_maes=[2.0, 2.0, 2.0, 4.0], runtime_seconds=0.1)
    assert m["mape"] is None
    assert "zero" in m["mape_excluded_reason"].lower()
    assert m["wape"] is not None
    assert m["bias"] == pytest.approx(1.5)


def test_rolling_oos_conformal_and_empirical_and_native_intervals():
    rng = np.random.default_rng(11)
    actual = rng.normal(100.0, 10.0, size=40)
    pred = np.full(40, 100.0)
    low, hi, c80 = evaluate_rolling_conformal_intervals(actual, pred, nominal_coverage=0.80, min_calib=10)
    assert c80.evaluated_sample_size == 30
    assert 0.55 <= c80.empirical_coverage <= 1.0
    assert c80.interval_score > 0

    eq80 = evaluate_empirical_quantile_intervals(actual, pred, nominal_coverage=0.80, min_calib=10)
    assert eq80.evaluated_sample_size == 30

    nat = evaluate_native_intervals(actual, pred - 12.8, pred + 12.8, nominal_coverage=0.80)
    assert nat is not None and nat.method == "statistical_native_parametric"


def test_origin_strict_features_no_date_misalignment():
    dates = ["2025-01-05", "2025-01-06", "2025-01-07"]
    clean = pd.DataFrame(
        {
            "date": dates,
            "hhs_care_population": [2500, 2510, 2520],
            "hhs_discharges": [20, 22, 21],
            "cbp_custody_population": [40, 41, 39],
            "cbp_transfers": [18, 19, 20],
            "cbp_apprehensions": [15, 16, 17],
            "transfer_discharge_imbalance_proxy": [-2, -3, -1],
            "observation_gap_days": [np.nan, 1.0, 1.0],
        }
    )
    feat = pd.DataFrame({"date": dates, "hhs_care_population_lag_1": [np.nan, 2500.0, 2510.0]})
    X_orig, audit = build_origin_strict_features(clean, feat, "date")
    assert audit["contemporaneous_target_leakage_detected"] == 0
    assert "hhs_care_population_at_origin" in X_orig.columns

    # Shuffled dates in feature store must raise explicit alignment error
    feat_bad = feat.iloc[::-1].reset_index(drop=True)
    with pytest.raises(ValueError, match="chronologically"):
        build_origin_strict_features(clean, feat_bad, "date")


def test_champion_selection_gates_weak_models_and_missing_serving_refuses_fabrication(tmp_path):
    engine = UACBenchmarkEngine(UACBenchmarkConfig(), project_root=tmp_path)
    entries = {
        "last_value": {
            "category": "baseline",
            "full_metrics": {"mae": 40.0, "bias": 1.0, "prediction_stability_cv": 0.4, "runtime_seconds": 0.01, "n_evaluated": 12},
            "locked_test_metrics": {"mae": 30.0},
            "calibration_80": {"rolling_oos_conformal": {"coverage_gap": 0.1, "empirical_coverage": 0.9, "average_width": 120.0}},
        },
        "sarima": {
            "category": "classical",
            "full_metrics": {"mae": 31.0, "bias": 0.5, "prediction_stability_cv": 0.35, "runtime_seconds": 1.2, "n_evaluated": 12},
            "locked_test_metrics": {"mae": 24.0},
            "calibration_80": {"rolling_oos_conformal": {"coverage_gap": 0.05, "empirical_coverage": 0.85, "average_width": 95.0}},
        },
        "weak_ridge": {
            "category": "machine_learning",
            "full_metrics": {"mae": 75.0, "bias": 10.0, "prediction_stability_cv": 0.6, "runtime_seconds": 0.01, "n_evaluated": 12},
            "locked_test_metrics": {"mae": 80.0},
            "calibration_80": {"rolling_oos_conformal": {"coverage_gap": 0.02, "empirical_coverage": 0.82, "average_width": 200.0}},
        },
    }
    res = engine._score_and_select_champion("obs_1", entries, {"experimental_lstm": "skipped"})
    assert res["status"] == "selected"
    assert res["champion_model"] == "sarima"
    assert "weak_ridge" in res["rejected"]
    assert "experimental_lstm" in res["rejected"]

    # Serving with missing artifacts must return unavailable and ForecastGenerator refuses fabrication
    server = UACForecastServer(tmp_path)
    unavail = server.forecast("hhs_care_population", "obs", 1)
    assert unavail.status == "unavailable"
    assert unavail.point_forecast is None

    with pytest.raises(ModelPredictionError, match="refusing to fabricate"):
        ForecastGenerator().generate_uac(str(tmp_path), "hhs_care_population", "obs", 1)


def test_direct_horizon_forecaster_delta_roundtrip_reproducible():
    rng = np.random.default_rng(99)
    X_tr = pd.DataFrame(
        {
            "hhs_care_population_at_origin": np.linspace(2000, 2500, 30),
            "hhs_care_population_lag_1": np.linspace(1990, 2490, 30),
        }
    )
    y_delta = pd.Series(rng.normal(5.0, 2.0, size=30))
    est = GradientBoostingForecaster(n_estimators=15, random_state=42)._estimator
    mdl = UACDirectHorizonForecaster(
        model_name="gradient_boosting",
        estimator=est,
        feature_columns=["hhs_care_population_at_origin", "hhs_care_population_lag_1"],
        fold_medians={"hhs_care_population_at_origin": 2250.0, "hhs_care_population_lag_1": 2240.0},
        target_column="hhs_care_population",
        horizon_key="obs_1",
        horizon_type="obs",
        horizon_value=1,
        use_residual_delta=True,
        conformal_q80=12.0,
    ).fit(y_delta, X_tr)

    row = pd.DataFrame({"hhs_care_population_at_origin": [2600.0], "hhs_care_population_lag_1": [2590.0]})
    out1 = mdl.predict(1, row)
    out2 = mdl.predict(1, row)
    assert np.allclose(out1.point_forecast, out2.point_forecast)
    # Reconstructed prediction should be anchored near 2600 + ~5
    assert 2580.0 < out1.point_forecast[0] < 2630.0
    assert out1.lower_bound[0] == pytest.approx(out1.point_forecast[0] - 12.0)
    assert out1.upper_bound[0] == pytest.approx(out1.point_forecast[0] + 12.0)
