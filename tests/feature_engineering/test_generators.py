"""Unit tests for the time-series feature generators."""

from __future__ import annotations

import numpy as np

from src.feature_engineering.generators.calendar_features import CalendarFeatureGenerator
from src.feature_engineering.generators.ewma_features import EWMAFeatureGenerator
from src.feature_engineering.generators.lag_features import LagFeatureGenerator
from src.feature_engineering.generators.rolling_features import RollingStatisticsGenerator
from src.feature_engineering.generators.trend_features import TrendDynamicsGenerator


def test_lag_generator_produces_expected_columns(sample_timeseries_df, generator_config):
    gen = LagFeatureGenerator(["admissions"], generator_config.lag_windows)
    result = gen.generate(sample_timeseries_df)
    assert "admissions_lag_1" in result.dataframe.columns
    assert "admissions_lag_7" in result.dataframe.columns
    assert len(result.definitions) == len(generator_config.lag_windows)


def test_lag_generator_shifts_correctly(sample_timeseries_df, generator_config):
    gen = LagFeatureGenerator(["admissions"], [1])
    result = gen.generate(sample_timeseries_df)
    # lag_1 at row i should equal admissions at row i-1
    assert result.dataframe["admissions_lag_1"].iloc[5] == sample_timeseries_df["admissions"].iloc[4]


def test_lag_generator_warns_on_missing_column(sample_timeseries_df):
    gen = LagFeatureGenerator(["nonexistent_col"], [1, 7])
    result = gen.generate(sample_timeseries_df)
    assert len(result.warnings) == 1
    assert len(result.definitions) == 0


def test_rolling_generator_excludes_current_day(sample_timeseries_df, generator_config):
    gen = RollingStatisticsGenerator(
        ["admissions"], [7], ["mean"], []
    )
    result = gen.generate(sample_timeseries_df)
    col = "admissions_rolling_7_mean"
    assert col in result.dataframe.columns
    # manually verify: rolling mean at row 10 should equal mean of rows 3-9 (shifted, excludes row 10)
    expected = sample_timeseries_df["admissions"].iloc[3:10].mean()
    assert abs(result.dataframe[col].iloc[10] - expected) < 1e-6


def test_rolling_generator_quantiles(sample_timeseries_df):
    gen = RollingStatisticsGenerator(["admissions"], [7], [], [0.5])
    result = gen.generate(sample_timeseries_df)
    assert "admissions_rolling_7_q50" in result.dataframe.columns


def test_ewma_generator_produces_smoothed_series(sample_timeseries_df):
    gen = EWMAFeatureGenerator(["admissions"], [7])
    result = gen.generate(sample_timeseries_df)
    col = "admissions_ewma_7"
    assert col in result.dataframe.columns
    # EWMA should have lower variance than the raw series (smoothing effect)
    assert result.dataframe[col].dropna().var() <= sample_timeseries_df["admissions"].var()


def test_trend_dynamics_generator_produces_all_families(sample_timeseries_df, generator_config):
    gen = TrendDynamicsGenerator(
        ["admissions"],
        generator_config.trend_window,
        generator_config.momentum_window,
        generator_config.volatility_window,
        generator_config.rate_of_change_periods,
        generator_config.rolling_zscore_window,
        generator_config.difference_periods,
    )
    result = gen.generate(sample_timeseries_df)
    expected_prefixes = [
        "admissions_trend_slope", "admissions_growth_rate", "admissions_acceleration",
        "admissions_momentum", "admissions_volatility", "admissions_roc",
        "admissions_rolling_zscore", "admissions_cumulative_sum", "admissions_diff",
    ]
    for prefix in expected_prefixes:
        assert any(c.startswith(prefix) for c in result.dataframe.columns), f"missing {prefix}"


def test_trend_dynamics_no_infinite_values_on_clean_data(sample_timeseries_df, generator_config):
    gen = TrendDynamicsGenerator(
        ["admissions"], generator_config.trend_window, generator_config.momentum_window,
        generator_config.volatility_window, generator_config.rate_of_change_periods,
        generator_config.rolling_zscore_window, generator_config.difference_periods,
    )
    result = gen.generate(sample_timeseries_df)
    new_cols = [c for c in result.dataframe.columns if c not in sample_timeseries_df.columns]
    for col in new_cols:
        assert not np.isinf(result.dataframe[col].dropna()).any(), f"{col} contains inf"


def test_calendar_generator_produces_expected_fields(sample_timeseries_df):
    gen = CalendarFeatureGenerator("date")
    result = gen.generate(sample_timeseries_df)
    for expected in ["day_of_week", "is_weekend", "month", "quarter", "year", "day_of_week_sin", "day_of_week_cos", "is_holiday"]:
        assert expected in result.dataframe.columns


def test_calendar_generator_cyclical_encoding_bounded(sample_timeseries_df):
    gen = CalendarFeatureGenerator("date")
    result = gen.generate(sample_timeseries_df)
    assert result.dataframe["day_of_week_sin"].between(-1.0001, 1.0001).all()
    assert result.dataframe["day_of_week_cos"].between(-1.0001, 1.0001).all()


def test_calendar_generator_holiday_flag(sample_timeseries_df):
    holiday = sample_timeseries_df["date"].iloc[10]
    gen = CalendarFeatureGenerator("date", holiday_dates=[holiday])
    result = gen.generate(sample_timeseries_df)
    assert result.dataframe["is_holiday"].iloc[10] == 1
    assert result.dataframe["is_holiday"].iloc[0] == 0
