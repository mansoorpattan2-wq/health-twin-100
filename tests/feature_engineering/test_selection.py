"""Unit tests for the Feature Selection Engine."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LinearRegression

from src.feature_engineering.selectors.feature_selector import FeatureSelector


def test_variance_threshold_removes_constant_feature(sample_timeseries_df, selection_config):
    df = sample_timeseries_df.copy()
    df["feature_a"] = np.arange(len(df), dtype=float)
    df["feature_const"] = 0.0
    selector = FeatureSelector(selection_config)
    result = selector.variance_threshold(df, ["feature_a", "feature_const"])
    assert "feature_a" in result.selected_features
    assert "feature_const" not in result.selected_features


def test_correlation_filter_drops_redundant_feature(sample_timeseries_df, selection_config):
    df = sample_timeseries_df.copy()
    df["feature_a"] = np.arange(len(df), dtype=float)
    df["feature_b"] = df["feature_a"] * 2  # perfectly correlated
    selector = FeatureSelector(selection_config)
    result = selector.correlation_filter(df, ["feature_a", "feature_b"])
    assert len(result.selected_features) == 1


def test_mutual_information_ranks_relevant_feature_higher(sample_timeseries_df, selection_config):
    df = sample_timeseries_df.copy()
    df["relevant_feature"] = df["admissions"] + np.random.default_rng(1).normal(0, 0.1, len(df))
    df["noise_feature"] = np.random.default_rng(2).normal(0, 1, len(df))
    selector = FeatureSelector(selection_config)
    result = selector.mutual_information(df, ["relevant_feature", "noise_feature"], target_column="admissions")
    ranking_dict = dict(result.ranking)
    assert ranking_dict["relevant_feature"] > ranking_dict["noise_feature"]


def test_recursive_feature_elimination_selects_n_features(sample_timeseries_df, selection_config):
    df = sample_timeseries_df.copy()
    for i in range(5):
        df[f"feature_{i}"] = np.random.default_rng(i).normal(0, 1, len(df))
    feature_cols = [f"feature_{i}" for i in range(5)]
    selector = FeatureSelector(selection_config)
    selector.config.rfe_n_features = 3
    result = selector.recursive_feature_elimination(df, feature_cols, "admissions", LinearRegression())
    assert len(result.selected_features) == 3


def test_tree_based_importance_raises_not_implemented(selection_config):
    selector = FeatureSelector(selection_config)
    with pytest.raises(NotImplementedError):
        selector.tree_based_importance()
