"""Unit tests for Global Explainability, Interaction Lab, and importance calculators."""

from __future__ import annotations

import numpy as np
import pytest

from src.explainability.feature_importance.importance_calculators import (
    compute_gain_importance, compute_permutation_importance, compute_ranking_stability,
)
from src.explainability.global_explainability.global_explainer import GlobalExplainer
from src.explainability.global_explainability.interaction_lab import InteractionLab
from src.utils.exceptions import ExplanationComputationError


def test_permutation_importance_ranks_dominant_feature_highest(feature_data, fitted_xgboost):
    X, y = feature_data
    importances = compute_permutation_importance(fitted_xgboost, X, y, n_repeats=5, random_state=42)
    ranked = sorted(importances.items(), key=lambda kv: -kv[1])
    assert ranked[0][0] == "feature_a"  # constructed to dominate the target


def test_gain_importance_present_for_tree_model(fitted_xgboost):
    gain = compute_gain_importance(fitted_xgboost, ["feature_a", "feature_b", "feature_c", "feature_d"])
    assert gain is not None
    assert "feature_a" in gain


def test_gain_importance_none_for_non_tree_model():
    class FakeLinear:
        coef_ = [1.0, 2.0]
    assert compute_gain_importance(FakeLinear(), ["a", "b"]) is None


def test_ranking_stability_perfect_agreement():
    rankings = [["a", "b", "c"], ["a", "b", "c"], ["a", "b", "c"]]
    assert compute_ranking_stability(rankings) == pytest.approx(1.0)


def test_ranking_stability_low_for_reversed_rankings():
    rankings = [["a", "b", "c"], ["c", "b", "a"]]
    stability = compute_ranking_stability(rankings)
    assert stability < 0.0  # perfectly reversed rankings produce negative Spearman correlation


def test_global_explainer_identifies_top_driver(feature_data, fitted_xgboost):
    X, y = feature_data
    explainer = GlobalExplainer(top_k_features=4, n_bootstrap_samples=3, bootstrap_fraction=0.8)
    report = explainer.explain("xgboost", fitted_xgboost, X, y)
    assert report.top_drivers[0] == "feature_a"
    assert 0.0 <= report.ranking_stability <= 1.0001


def test_global_explainer_rejects_unsupported_model(feature_data):
    X, y = feature_data
    class UnsupportedModel:
        pass
    explainer = GlobalExplainer()
    with pytest.raises(ExplanationComputationError):
        explainer.explain("unsupported_model", UnsupportedModel(), X, y)


def test_interaction_lab_uses_full_feature_set_not_subset(feature_data, fitted_xgboost):
    """Regression test for the real bug found during Phase 5 validation: passing a pre-sliced
    subset of columns to shap_interaction_values crashes because the fitted booster expects
    the full training feature set. This test ensures the lab computes on the full set internally."""
    X, y = feature_data
    lab = InteractionLab(top_k_for_interactions=2, max_samples_for_interactions=30)
    report = lab.analyze("xgboost", fitted_xgboost, X, top_features=["feature_a", "feature_b"])
    assert set(report.features_analyzed) == {"feature_a", "feature_b"}
    assert len(report.top_interactions) == 1  # C(2,2) pairs = 1


def test_interaction_lab_rejects_non_tree_model(feature_data):
    X, y = feature_data
    class FakeLinear:
        coef_ = [1.0]
    lab = InteractionLab()
    with pytest.raises(ExplanationComputationError):
        lab.analyze("linear_regression", FakeLinear(), X, ["feature_a"])
