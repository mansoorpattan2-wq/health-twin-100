"""Unit tests for Dataset Intelligence, Trend Lab, Seasonality Lab, and Stationarity Lab."""

from __future__ import annotations

import pytest

from src.research.dataset_intelligence.dataset_profiler import DatasetIntelligenceEngine
from src.research.seasonality_lab.seasonality_lab import SeasonalityLab
from src.research.stationarity_lab.stationarity_lab import StationarityLab
from src.research.trend_lab.trend_lab import TrendLab
from src.utils.exceptions import InsufficientDataError


def test_dataset_intelligence_basic_profile(seasonal_df):
    engine = DatasetIntelligenceEngine("date", ["admissions"])
    report = engine.profile(seasonal_df)
    assert report.observation_count == 200
    assert report.detected_frequency == "daily"
    assert 0.0 <= report.dataset_health_score <= 1.0


def test_dataset_intelligence_empty_df_raises():
    import pandas as pd
    engine = DatasetIntelligenceEngine("date", ["admissions"])
    with pytest.raises(InsufficientDataError):
        engine.profile(pd.DataFrame())


def test_dataset_intelligence_missing_date_column_raises(seasonal_df):
    engine = DatasetIntelligenceEngine("nonexistent_date", ["admissions"])
    with pytest.raises(InsufficientDataError):
        engine.profile(seasonal_df)


def test_trend_lab_detects_rising_trend(seasonal_df):
    lab = TrendLab(seasonal_period=7, min_observations=21)
    results = lab.analyze(seasonal_df, ["admissions"], "date")
    assert "admissions" in results
    assert results["admissions"].trend_slope_overall > 0  # constructed with a rising trend


def test_trend_lab_skips_short_series(short_df):
    lab = TrendLab(seasonal_period=7, min_observations=21)
    results = lab.analyze(short_df, ["admissions"], "date")
    assert "admissions" not in results


def test_trend_lab_skips_missing_column(seasonal_df):
    lab = TrendLab()
    results = lab.analyze(seasonal_df, ["nonexistent_col"], "date")
    assert results == {}


def test_seasonality_lab_detects_weekly_cycle(seasonal_df):
    lab = SeasonalityLab()
    results = lab.analyze(seasonal_df, ["admissions"], "date")
    assert "admissions" in results
    weekly_cycle = next(c for c in results["admissions"].cycles if c.cycle_name == "weekly")
    assert weekly_cycle.testable
    assert weekly_cycle.strength > 0.3  # constructed with a strong weekly signal


def test_seasonality_lab_marks_annual_untestable_on_short_history(seasonal_df):
    lab = SeasonalityLab()
    results = lab.analyze(seasonal_df, ["admissions"], "date")
    annual_cycle = next(c for c in results["admissions"].cycles if c.cycle_name == "annual")
    assert not annual_cycle.testable  # 200 days < 3*365 required


def test_stationarity_lab_runs_both_tests(seasonal_df):
    lab = StationarityLab()
    results = lab.analyze(seasonal_df, ["admissions"])
    assert "admissions" in results
    diag = results["admissions"]
    assert diag.recommended_transformation  # non-empty recommendation string
    assert diag.reasoning


def test_stationarity_lab_skips_short_series(short_df):
    lab = StationarityLab()
    results = lab.analyze(short_df, ["admissions"])
    assert "admissions" not in results
