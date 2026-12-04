"""Unit tests for Local Explainability, Sensitivity Lab, and Counterfactual Engine."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.explainability.counterfactual.counterfactual_engine import CounterfactualEngine
from src.explainability.local.local_explainer import LocalExplainer
from src.explainability.sensitivity.sensitivity_lab import SensitivityLab
from src.utils.exceptions import SensitivityAnalysisError


def test_local_explainer_additive_consistency(feature_data, fitted_xgboost):
    """The core SHAP guarantee: base_value + sum(contributions) == prediction. This is the
    property that makes 'contribution' a meaningful word, so it's tested explicitly."""
    X, y = feature_data
    dates = pd.Series([f"2024-01-{i+1:02d}" for i in range(len(X))])
    explainer = LocalExplainer()
    explanations = explainer.explain_rows("xgboost", fitted_xgboost, X, dates, row_indices=[0, 10, 50])
    for exp in explanations:
        assert exp.reconstruction_error < 0.01


def test_local_explainer_separates_positive_and_negative_contributors(feature_data, fitted_xgboost):
    X, y = feature_data
    dates = pd.Series([f"2024-01-{i+1:02d}" for i in range(len(X))])
    explainer = LocalExplainer()
    explanations = explainer.explain_rows("xgboost", fitted_xgboost, X, dates, row_indices=[0])
    exp = explanations[0]
    assert all(v > 0 for _, v in exp.positive_contributors)
    assert all(v < 0 for _, v in exp.negative_contributors)


def test_sensitivity_lab_identifies_most_sensitive_feature(feature_data, fitted_xgboost):
    X, y = feature_data
    lab = SensitivityLab(perturbation_fractions=[-0.2, -0.1, 0.1, 0.2])
    report = lab.analyze("xgboost", fitted_xgboost, X, row_index=0, top_features=["feature_a", "feature_d"])
    # feature_a dominates the true relationship, so it should show the largest sensitivity
    assert report.most_sensitive_feature == "feature_a"


def test_sensitivity_lab_out_of_range_row_raises(feature_data, fitted_xgboost):
    X, y = feature_data
    lab = SensitivityLab(perturbation_fractions=[-0.1, 0.1])
    with pytest.raises(SensitivityAnalysisError):
        lab.analyze("xgboost", fitted_xgboost, X, row_index=99999, top_features=["feature_a"])


def test_counterfactual_engine_finds_bounded_change(feature_data, fitted_xgboost):
    X, y = feature_data
    engine = CounterfactualEngine(max_features_to_change=2, max_search_steps=20)
    result = engine.generate(fitted_xgboost, X, row_index=0, ranked_features=["feature_a", "feature_b"], target_relative_change=0.2)
    assert result.original_prediction != result.achieved_prediction or not result.feature_changes
    # every proposed value must stay within the historically observed range (realism constraint)
    for feature, _, new_value in result.feature_changes:
        assert X[feature].min() <= new_value <= X[feature].max()


def test_counterfactual_engine_negative_target(feature_data, fitted_xgboost):
    X, y = feature_data
    engine = CounterfactualEngine(max_features_to_change=2, max_search_steps=20)
    result = engine.generate(fitted_xgboost, X, row_index=0, ranked_features=["feature_a"], target_relative_change=-0.2)
    assert result.target_prediction < result.original_prediction
