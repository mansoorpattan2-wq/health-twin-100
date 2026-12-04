"""Unit tests for Drift Lab, Trust Engine, and Responsible AI Checks."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.explainability.configuration.explainability_config import TrustScoreWeights
from src.explainability.drift.drift_lab import DriftLab
from src.explainability.trust_engine.responsible_ai_checks import ResponsibleAIChecker
from src.explainability.trust_engine.trust_engine import TrustEngine
from src.utils.exceptions import DriftAnalysisError


def test_drift_lab_detects_shifted_feature(fitted_xgboost):
    rng = np.random.default_rng(1)
    n = 100
    X = pd.DataFrame({
        "feature_a": np.concatenate([rng.normal(0, 1, n // 2), rng.normal(5, 1, n // 2)]),  # obvious shift
        "feature_b": rng.normal(0, 1, n),
        "feature_c": rng.normal(0, 1, n),
        "feature_d": rng.normal(0, 1, n),
    })
    lab = DriftLab(early_window_fraction=0.5)
    report = lab.analyze("xgboost", fitted_xgboost, X, None, None, fold_maes=None)
    drifted = {f.feature: f.severity for f in report.feature_drift}
    assert drifted["feature_a"] == "significant"


def test_drift_lab_insufficient_rows_raises(fitted_xgboost):
    X = pd.DataFrame({"feature_a": [1.0, 2.0]})
    lab = DriftLab()
    with pytest.raises(DriftAnalysisError):
        lab.analyze("xgboost", fitted_xgboost, X, None, None)


def test_drift_lab_concept_drift_detects_worsening_trend(fitted_xgboost, feature_data):
    X, y = feature_data
    lab = DriftLab()
    report = lab.analyze("xgboost", fitted_xgboost, X, None, None, fold_maes=[1.0, 1.5, 2.0, 2.5, 3.0])
    assert "upward" in report.concept_drift_indicator or "drift" in report.concept_drift_indicator


def test_trust_engine_high_scores_produce_high_trust():
    engine = TrustEngine(TrustScoreWeights())
    report = engine.score(
        model_stability_cv=0.05, explanation_consistency=0.95,
        prediction_confidence=0.9, data_quality_score=0.95, forecast_readiness_score=0.85,
    )
    assert report.trust_score > 80
    assert report.confidence_level == "High confidence"


def test_trust_engine_low_scores_produce_warnings():
    engine = TrustEngine(TrustScoreWeights())
    report = engine.score(
        model_stability_cv=0.9, explanation_consistency=0.2,
        prediction_confidence=0.2, data_quality_score=0.5, forecast_readiness_score=0.4,
    )
    assert report.trust_score < 60
    assert len(report.warnings) > 0
    assert len(report.recommendations) > 0


def test_responsible_ai_checker_flags_dominant_feature(feature_data, fitted_xgboost):
    X, y = feature_data
    checker = ResponsibleAIChecker()
    shap_importance = [("feature_a", 10.0), ("feature_b", 1.0), ("feature_c", 0.5), ("feature_d", 0.3)]
    report = checker.check(fitted_xgboost, X, ["feature_a", "feature_b", "feature_c", "feature_d"], shap_importance, ranking_stability=0.9)
    assert report.feature_dominance_flag is True
    assert report.dominant_feature == "feature_a"


def test_responsible_ai_checker_includes_ethical_considerations(feature_data, fitted_xgboost):
    X, y = feature_data
    checker = ResponsibleAIChecker()
    shap_importance = [("feature_a", 1.0), ("feature_b", 1.0)]
    report = checker.check(fitted_xgboost, X, ["feature_a", "feature_b"], shap_importance, ranking_stability=0.9)
    assert "operational" in report.ethical_considerations.lower()
    assert "clinical" in report.ethical_considerations.lower()
