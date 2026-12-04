"""Unit tests for Correlation Lab, Distribution Lab, Forecast Readiness Engine, and Strategy Engine."""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.research.configuration.research_config import ReadinessWeights
from src.research.correlation_lab.correlation_lab import CorrelationLab
from src.research.distribution_lab.distribution_lab import DistributionLab
from src.research.forecast_readiness.readiness_engine import ForecastReadinessEngine
from src.research.strategy_engine.strategy_engine import ForecastStrategyEngine


def test_correlation_lab_detects_high_correlation_pair(feature_df):
    feature_cols = ["admissions_lag_1", "admissions_lag_7", "admissions_rolling_7_mean", "admissions_duplicate"]
    lab = CorrelationLab(high_correlation_threshold=0.90, vif_threshold=10.0, max_features_for_vif=10)
    report = lab.analyze(feature_df, feature_cols)
    pair_names = [{a, b} for a, b, _ in report.high_correlation_pairs]
    assert {"admissions_rolling_7_mean", "admissions_duplicate"} in pair_names


def test_correlation_lab_clusters_redundant_features(feature_df):
    feature_cols = ["admissions_lag_1", "admissions_lag_7", "admissions_rolling_7_mean", "admissions_duplicate"]
    lab = CorrelationLab(high_correlation_threshold=0.90, vif_threshold=10.0, max_features_for_vif=10)
    report = lab.analyze(feature_df, feature_cols)
    all_clustered = [f for members in report.feature_clusters.values() for f in members]
    assert "admissions_rolling_7_mean" in all_clustered
    assert "admissions_duplicate" in all_clustered


def test_correlation_lab_empty_feature_list_handled_gracefully(feature_df):
    lab = CorrelationLab()
    report = lab.analyze(feature_df, [])
    assert report.high_correlation_pairs == []
    assert report.feature_clusters == {}


def test_distribution_lab_computes_skew_and_normality(seasonal_df):
    lab = DistributionLab()
    results = lab.analyze(seasonal_df, ["admissions"])
    assert "admissions" in results
    diag = results["admissions"]
    assert isinstance(diag.skewness, float)
    assert diag.normality_test_name in ("Shapiro-Wilk", "D'Agostino-Pearson")


def test_distribution_lab_detects_outliers():
    values = np.concatenate([np.full(95, 10.0), [1000.0] * 5])  # obvious outliers
    df = pd.DataFrame({"metric": values})
    lab = DistributionLab()
    results = lab.analyze(df, ["metric"])
    assert results["metric"].outlier_count_iqr >= 5


def test_readiness_engine_produces_bounded_score():
    engine = ForecastReadinessEngine(ReadinessWeights())
    report = engine.score(
        dataset_health_score=0.9, historical_coverage_days=200,
        trend_strengths=[0.5], seasonality_strengths=[0.6],
        stationarity_flags=[True], missing_value_summary={"admissions": 0.02},
        feature_count=50, anomaly_rate=0.01,
    )
    assert 0.0 <= report.overall_score <= 1.0
    assert len(report.dimension_scores) == 8


def test_readiness_engine_low_score_produces_recommendations():
    engine = ForecastReadinessEngine(ReadinessWeights())
    report = engine.score(
        dataset_health_score=0.3, historical_coverage_days=20,
        trend_strengths=[0.1], seasonality_strengths=[0.1],
        stationarity_flags=[False], missing_value_summary={"admissions": 0.4},
        feature_count=5, anomaly_rate=0.3,
    )
    assert report.overall_score < 0.65
    assert len(report.improvement_recommendations) > 0


def test_strategy_engine_recommends_baseline_always():
    engine = ForecastStrategyEngine()
    recs = engine.recommend(
        historical_coverage_days=10, avg_seasonality_strength=0.0,
        avg_trend_strength=0.0, avg_stationary_fraction=0.0, feature_count=0, anomaly_rate=0.0,
    )
    baseline = next(r for r in recs if "Seasonal Naive" in r.model_family)
    assert baseline.recommended


def test_strategy_engine_does_not_recommend_deep_learning_without_evidence():
    engine = ForecastStrategyEngine()
    recs = engine.recommend(
        historical_coverage_days=200, avg_seasonality_strength=0.5,
        avg_trend_strength=0.3, avg_stationary_fraction=0.5, feature_count=100, anomaly_rate=0.01,
    )
    deep_learning = next(r for r in recs if "Deep Learning" in r.model_family)
    assert not deep_learning.recommended  # 200 days < 730-day threshold


def test_strategy_engine_recommends_gradient_boosting_with_rich_features():
    engine = ForecastStrategyEngine()
    recs = engine.recommend(
        historical_coverage_days=200, avg_seasonality_strength=0.5,
        avg_trend_strength=0.3, avg_stationary_fraction=0.5, feature_count=100, anomaly_rate=0.01,
    )
    gbm = next(r for r in recs if "Gradient Boosting" in r.model_family)
    assert gbm.recommended
