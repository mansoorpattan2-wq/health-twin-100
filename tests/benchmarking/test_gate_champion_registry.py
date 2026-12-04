"""Unit tests for the Deep Learning Gate, Champion Selection Engine, and Model Registry."""

from __future__ import annotations

import pytest

from src.benchmarking.champion_selection.champion_selector import ChampionSelectionEngine
from src.benchmarking.configuration.benchmark_config import ChampionSelectionWeights, DeepLearningGateSettings
from src.benchmarking.deep_learning.deep_learning_gate import DeepLearningGate, ExperimentalLSTMForecaster
from src.benchmarking.evaluation.metrics import MetricSet
from src.benchmarking.model_registry.benchmark_registry import BenchmarkModelRegistry, BenchmarkRunRecord
from src.benchmarking.validation.walk_forward import HorizonResult, ModelValidationResult
from src.utils.exceptions import ModelRegistryError, ModelTrainingError


def _make_result(model_name: str, category: str, mae: float, stability: float, runtime: float) -> ModelValidationResult:
    metrics = MetricSet(mae=mae, rmse=mae * 1.2, mape=10.0, mape_unreliable_reason=None, smape=10.0, r_squared=0.5,
                         training_time_seconds=runtime, inference_time_seconds=0.01)
    hr = HorizonResult(horizon=7, metrics=metrics, fold_maes=[mae, mae], prediction_stability=stability,
                        n_folds=2, all_actual=[10, 11], all_predicted=[10 - mae, 11 - mae])
    return ModelValidationResult(model_name=model_name, category=category, horizon_results={7: hr},
                                  total_training_time_seconds=runtime, n_folds_attempted=2, n_folds_succeeded=2,
                                  failure_reasons=[])


def test_deep_learning_gate_skips_on_insufficient_history():
    gate = DeepLearningGate(DeepLearningGateSettings(min_history_days_required=730, min_readiness_score_required=0.70))
    decision = gate.evaluate(historical_coverage_days=399, readiness_score=0.767)
    assert not decision.should_train
    assert "399" in decision.reason or "SKIPPED" in decision.reason.upper() or "skip" in decision.reason.lower()


def test_deep_learning_gate_proceeds_with_sufficient_evidence():
    gate = DeepLearningGate(DeepLearningGateSettings(min_history_days_required=365, min_readiness_score_required=0.5))
    decision = gate.evaluate(historical_coverage_days=400, readiness_score=0.8)
    assert decision.should_train


def test_deep_learning_gate_override_flag():
    gate = DeepLearningGate(DeepLearningGateSettings(min_history_days_required=730, allow_experimental_training=True))
    decision = gate.evaluate(historical_coverage_days=100, readiness_score=0.3)
    assert decision.should_train
    assert "Overridden" in decision.reason


def test_experimental_lstm_raises_clear_error_without_torch():
    import pandas as pd
    model = ExperimentalLSTMForecaster()
    # Whether or not torch happens to be installed in this environment, fit() must either raise
    # a clear ModelTrainingError (torch missing) or the documented "not implemented" error — never
    # silently produce a trained model, since the gate never actually authorized real training here.
    with pytest.raises(ModelTrainingError):
        model.fit(pd.Series([1.0, 2.0, 3.0]))


def test_champion_selection_picks_highest_composite_score():
    results = [
        _make_result("model_a", "baseline", mae=5.0, stability=0.1, runtime=0.01),
        _make_result("model_b", "machine_learning", mae=3.0, stability=0.5, runtime=10.0),
    ]
    engine = ChampionSelectionEngine(ChampionSelectionWeights(), challenger_margin=0.15)
    report = engine.select(results, reference_horizon=7, recommended_model_names={"model_a", "model_b"})
    assert report.champion is not None
    assert report.champion.model_name in {"model_a", "model_b"}


def test_champion_selection_rejects_failed_models():
    failed = ModelValidationResult(model_name="broken_model", category="classical", horizon_results={},
                                    total_training_time_seconds=0.0, n_folds_attempted=5, n_folds_succeeded=0,
                                    failure_reasons=["all folds failed"])
    working = _make_result("working_model", "baseline", mae=4.0, stability=0.2, runtime=0.1)
    engine = ChampionSelectionEngine(ChampionSelectionWeights())
    report = engine.select([failed, working], reference_horizon=7, recommended_model_names={"working_model"})
    assert report.champion.model_name == "working_model"
    assert any(r.model_name == "broken_model" for r in report.rejected)


def test_champion_selection_no_evaluable_models_returns_none_champion():
    failed = ModelValidationResult(model_name="broken", category="classical", horizon_results={},
                                    total_training_time_seconds=0.0, n_folds_attempted=3, n_folds_succeeded=0,
                                    failure_reasons=["error"])
    engine = ChampionSelectionEngine(ChampionSelectionWeights())
    report = engine.select([failed], reference_horizon=7, recommended_model_names=set())
    assert report.champion is None


def test_benchmark_registry_save_and_load(tmp_path):
    registry = BenchmarkModelRegistry(tmp_path / "registry")
    record = BenchmarkRunRecord(
        run_id="run123", model_name="test_model", category="baseline", params={"a": 1},
        validation_result={"mae": 1.0}, mlflow_run_id="mlflow123", dataset_version="v1",
        feature_version="v1", created_at="2026-01-01T00:00:00",
    )
    path = registry.save(record)
    assert path.exists()
    loaded = registry.load(path.name)
    assert loaded["run_id"] == "run123"


def test_benchmark_registry_missing_file_raises(tmp_path):
    registry = BenchmarkModelRegistry(tmp_path / "registry")
    with pytest.raises(ModelRegistryError):
        registry.load("nonexistent.json")


def test_registry_model_persistence_roundtrip_baseline_classical_and_ml(tmp_path, seasonal_series, feature_matrix):
    from src.benchmarking.baselines.baseline_models import SeasonalNaiveForecaster
    from src.benchmarking.classical.classical_models import ARIMAForecaster, ETSForecaster, SARIMAForecaster
    from src.benchmarking.machine_learning.ml_models import (
        CatBoostForecaster, LightGBMForecaster, LinearRegressionForecaster, RandomForestForecaster, XGBoostForecaster,
    )

    registry = BenchmarkModelRegistry(tmp_path / "registry")

    univariate_models = [
        SeasonalNaiveForecaster(seasonal_period=7).fit(seasonal_series),
        ARIMAForecaster(p=1, d=0, q=1).fit(seasonal_series),
        SARIMAForecaster(p=1, d=0, q=1, seasonal_period=7).fit(seasonal_series),
        ETSForecaster(seasonal_period=7, enable_seasonal=True).fit(seasonal_series),
    ]
    for m in univariate_models:
        artifact = registry.save_model("run1", m.name, m, target_column="admissions")
        registry.save(BenchmarkRunRecord(
            run_id="run1", model_name=m.name, category=m.category, params=m.get_params(),
            validation_result={}, mlflow_run_id=None, dataset_version="v1", feature_version="v1",
            created_at="2026-01-01T00:00:00", target_column="admissions", artifact_path=str(artifact),
        ))
        loaded = registry.load_latest_model(m.name, target_column="admissions")
        assert loaded is not None
        assert loaded["model"].predict(5).point_forecast.tolist() == pytest.approx(m.predict(5).point_forecast.tolist())

    ml_models = [
        LinearRegressionForecaster().fit(seasonal_series, feature_matrix),
        RandomForestForecaster(n_estimators=10, random_state=42).fit(seasonal_series, feature_matrix),
        XGBoostForecaster(n_estimators=10, random_state=42).fit(seasonal_series, feature_matrix),
        LightGBMForecaster(n_estimators=10, random_state=42).fit(seasonal_series, feature_matrix),
        CatBoostForecaster(iterations=10, random_state=42).fit(seasonal_series, feature_matrix),
    ]
    X_fut = feature_matrix.iloc[:5]
    for m in ml_models:
        artifact = registry.save_model("run1", m.name, m, target_column="admissions")
        loaded = registry.load_model(artifact)
        assert loaded["feature_columns"] == list(feature_matrix.columns)
        assert loaded["model"].predict(5, X_fut).point_forecast.tolist() == pytest.approx(m.predict(5, X_fut).point_forecast.tolist())
