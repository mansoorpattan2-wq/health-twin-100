"""
Trend & Dynamics Feature Generator.

Design rationale
-----------------
This generator groups every feature that describes *how the series is
moving*, rather than its level (that's rolling statistics) or its
calendar position (that's calendar features). Grouping them here — trend
indicator, growth rate, acceleration, momentum, volatility, rate of
change, rolling z-score, cumulative statistics, and simple differences —
keeps every "dynamics" feature computed from the same shifted base series,
so they are guaranteed consistent with each other (e.g., acceleration is
always the diff of the exact growth-rate series exposed as its own
feature, not a separately-derived approximation).

All of these are anti-leakage by construction: every computation starts
from `df[col].shift(1)`, so no feature for day t ever uses day t's target
value, matching the same discipline as the rolling/EWMA generators.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.feature_engineering.base.base_generator import (
    BaseFeatureGenerator,
    FeatureCategory,
    FeatureDefinition,
    GenerationResult,
)


class TrendDynamicsGenerator(BaseFeatureGenerator):
    name = "trend_dynamics_generator"

    def __init__(
        self,
        target_columns: list[str],
        trend_window: int,
        momentum_window: int,
        volatility_window: int,
        rate_of_change_periods: list[int],
        rolling_zscore_window: int,
        difference_periods: list[int],
    ):
        self.target_columns = target_columns
        self.trend_window = trend_window
        self.momentum_window = momentum_window
        self.volatility_window = volatility_window
        self.rate_of_change_periods = rate_of_change_periods
        self.rolling_zscore_window = rolling_zscore_window
        self.difference_periods = difference_periods

    def generate(self, df: pd.DataFrame) -> GenerationResult:
        out = df.copy()
        definitions: list[FeatureDefinition] = []
        warnings: list[str] = []

        for col in self.target_columns:
            if col not in df.columns:
                warnings.append(self._missing_input_warning(col))
                continue

            shifted = df[col].shift(1)

            definitions += self._trend(out, col, shifted)
            definitions += self._growth_rate(out, col, shifted)
            definitions += self._acceleration(out, col)  # depends on growth rate just computed
            definitions += self._momentum(out, col, shifted)
            definitions += self._volatility(out, col, shifted)
            definitions += self._rate_of_change(out, col, shifted)
            definitions += self._rolling_zscore(out, col, shifted)
            definitions += self._cumulative(out, col, shifted)
            definitions += self._difference(out, col, shifted)

        return GenerationResult(dataframe=out, definitions=definitions, warnings=warnings)

    # ------------------------------------------------------------------

    def _trend(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        """Local linear-regression slope over a rolling window — quantifies
        current momentum direction/strength as a single interpretable number."""
        window = self.trend_window
        output_col = f"{col}_trend_slope_{window}"

        def _slope(values: np.ndarray) -> float:
            if np.isnan(values).sum() > len(values) // 2:
                return np.nan
            x = np.arange(len(values))
            mask = ~np.isnan(values)
            if mask.sum() < 2:
                return np.nan
            coeffs = np.polyfit(x[mask], values[mask], deg=1)
            return float(coeffs[0])

        out[output_col] = shifted.rolling(window=window, min_periods=max(3, window // 2)).apply(
            _slope, raw=True
        )
        return [
            FeatureDefinition(
                name=output_col,
                description=f"Slope of a linear fit to '{col}' over the trailing {window} day(s)",
                formula=f"OLS_slope({col}[t-{window}:t-1])",
                business_meaning="Current directional momentum: positive means rising, negative means falling, magnitude is the rate",
                category=FeatureCategory.TREND,
                data_type="float",
                dependencies=[col],
                input_columns=[col],
                output_column=output_col,
                expected_range=None,
                version=self.version,
                author=self.author,
                forecast_horizon_relevance=["7_day", "14_day", "30_day"],
                tags=["trend", "momentum_direction", "time_series"],
            )
        ]

    def _growth_rate(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        output_col = f"{col}_growth_rate_7"
        prior = shifted.shift(7)
        out[output_col] = (shifted - prior) / prior.replace(0, np.nan)
        return [
            FeatureDefinition(
                name=output_col,
                description=f"Week-over-week percentage change in '{col}'",
                formula=f"({col}[t-1] - {col}[t-8]) / {col}[t-8]",
                business_meaning="Normalized growth rate — comparable across facilities of different baseline size",
                category=FeatureCategory.GROWTH,
                data_type="float",
                dependencies=[col],
                input_columns=[col],
                output_column=output_col,
                expected_range=None,
                version=self.version,
                author=self.author,
                forecast_horizon_relevance=["7_day", "14_day"],
                tags=["growth_rate", "normalized", "time_series"],
            )
        ]

    def _acceleration(self, out: pd.DataFrame, col: str) -> list[FeatureDefinition]:
        growth_col = f"{col}_growth_rate_7"
        output_col = f"{col}_acceleration_7"
        out[output_col] = out[growth_col].diff()
        return [
            FeatureDefinition(
                name=output_col,
                description=f"Change in the week-over-week growth rate of '{col}' (second derivative of level)",
                formula=f"diff({growth_col})",
                business_meaning="Whether growth itself is speeding up or slowing down — flags inflection points",
                category=FeatureCategory.ACCELERATION,
                data_type="float",
                dependencies=[growth_col],
                input_columns=[col],
                output_column=output_col,
                expected_range=None,
                version=self.version,
                author=self.author,
                forecast_horizon_relevance=["7_day", "14_day"],
                tags=["acceleration", "inflection", "time_series"],
            )
        ]

    def _momentum(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        window = self.momentum_window
        output_col = f"{col}_momentum_{window}"
        out[output_col] = shifted - shifted.shift(window)
        return [
            FeatureDefinition(
                name=output_col,
                description=f"Absolute change in '{col}' over the trailing {window} day(s)",
                formula=f"{col}[t-1] - {col}[t-1-{window}]",
                business_meaning="Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)",
                category=FeatureCategory.MOMENTUM,
                data_type="float",
                dependencies=[col],
                input_columns=[col],
                output_column=output_col,
                expected_range=None,
                version=self.version,
                author=self.author,
                forecast_horizon_relevance=["7_day", "14_day"],
                tags=["momentum", "time_series"],
            )
        ]

    def _volatility(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        window = self.volatility_window
        output_col = f"{col}_volatility_{window}"
        rolling_std = shifted.rolling(window=window, min_periods=max(3, window // 2)).std()
        rolling_mean = shifted.rolling(window=window, min_periods=max(3, window // 2)).mean()
        out[output_col] = rolling_std / rolling_mean.replace(0, np.nan)
        return [
            FeatureDefinition(
                name=output_col,
                description=f"Coefficient of variation of '{col}' over the trailing {window} day(s)",
                formula=f"std({col}[t-{window}:t-1]) / mean({col}[t-{window}:t-1])",
                business_meaning="How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load",
                category=FeatureCategory.VOLATILITY,
                data_type="float",
                dependencies=[col],
                input_columns=[col],
                output_column=output_col,
                expected_range=(0.0, None),
                version=self.version,
                author=self.author,
                forecast_horizon_relevance=["7_day", "14_day", "30_day"],
                tags=["volatility", "risk", "time_series"],
            )
        ]

    def _rate_of_change(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        definitions = []
        for period in self.rate_of_change_periods:
            output_col = f"{col}_roc_{period}"
            prior = shifted.shift(period)
            out[output_col] = (shifted - prior) / prior.replace(0, np.nan) * 100
            definitions.append(
                FeatureDefinition(
                    name=output_col,
                    description=f"Percentage rate of change of '{col}' over {period} day(s)",
                    formula=f"({col}[t-1] - {col}[t-1-{period}]) / {col}[t-1-{period}] * 100",
                    business_meaning=f"Percent change over the last {period} day(s) — a normalized short-term momentum signal",
                    category=FeatureCategory.RATE_OF_CHANGE,
                    data_type="float",
                    dependencies=[col],
                    input_columns=[col],
                    output_column=output_col,
                    expected_range=None,
                    version=self.version,
                    author=self.author,
                    forecast_horizon_relevance=["7_day"],
                    tags=["rate_of_change", "time_series", f"period_{period}"],
                )
            )
        return definitions

    def _rolling_zscore(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        window = self.rolling_zscore_window
        output_col = f"{col}_rolling_zscore_{window}"
        rolling_mean = shifted.rolling(window=window, min_periods=max(3, window // 2)).mean()
        rolling_std = shifted.rolling(window=window, min_periods=max(3, window // 2)).std()
        out[output_col] = (shifted - rolling_mean) / rolling_std.replace(0, np.nan)
        return [
            FeatureDefinition(
                name=output_col,
                description=f"Standardized deviation of the most recent value of '{col}' from its own trailing {window}-day distribution",
                formula=f"({col}[t-1] - rolling_mean) / rolling_std",
                business_meaning="How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal",
                category=FeatureCategory.ROLLING_ZSCORE,
                data_type="float",
                dependencies=[col],
                input_columns=[col],
                output_column=output_col,
                expected_range=None,
                version=self.version,
                author=self.author,
                forecast_horizon_relevance=["7_day"],
                tags=["zscore", "anomaly", "time_series"],
            )
        ]

    def _cumulative(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        output_col = f"{col}_cumulative_sum"
        out[output_col] = shifted.cumsum()
        return [
            FeatureDefinition(
                name=output_col,
                description=f"Running cumulative sum of '{col}' up to (not including) the current day",
                formula=f"cumsum({col}[:t-1])",
                business_meaning="Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone",
                category=FeatureCategory.CUMULATIVE,
                data_type="float",
                dependencies=[col],
                input_columns=[col],
                output_column=output_col,
                expected_range=(0.0, None),
                version=self.version,
                author=self.author,
                forecast_horizon_relevance=["30_day", "90_day"],
                tags=["cumulative", "time_series"],
            )
        ]

    def _difference(self, out: pd.DataFrame, col: str, shifted: pd.Series) -> list[FeatureDefinition]:
        definitions = []
        for period in self.difference_periods:
            output_col = f"{col}_diff_{period}"
            out[output_col] = shifted.diff(period)
            definitions.append(
                FeatureDefinition(
                    name=output_col,
                    description=f"Simple difference of '{col}' from {period} day(s) earlier",
                    formula=f"{col}[t-1] - {col}[t-1-{period}]",
                    business_meaning=f"Raw change over {period} day(s) — the un-normalized counterpart to rate of change",
                    category=FeatureCategory.DIFFERENCE,
                    data_type="float",
                    dependencies=[col],
                    input_columns=[col],
                    output_column=output_col,
                    expected_range=None,
                    version=self.version,
                    author=self.author,
                    forecast_horizon_relevance=["7_day"],
                    tags=["difference", "time_series", f"period_{period}"],
                )
            )
        return definitions
