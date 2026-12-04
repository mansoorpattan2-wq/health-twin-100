"""
Rolling Statistics Feature Generator.

Design rationale
-----------------
Rolling statistics smooth short-term noise to reveal the underlying level
(mean/median) and local variability (std/var/quantile spread), which a
single lag value cannot express. All windows are shifted by one day
(`.shift(1)` before rolling) so that the feature for day t never includes
day t's own value — this is a deliberate anti-leakage guard: a rolling
mean that includes the current day's target would leak the answer into
the feature, silently inflating apparent model accuracy in a way that
would not hold at real inference time (Engine 5's data-leakage check
also looks for this pattern as a second line of defense).
"""

from __future__ import annotations

import pandas as pd

from src.feature_engineering.base.base_generator import (
    BaseFeatureGenerator,
    FeatureCategory,
    FeatureDefinition,
    GenerationResult,
)

_STAT_FUNCS = {
    "mean": lambda r: r.mean(),
    "median": lambda r: r.median(),
    "std": lambda r: r.std(),
    "var": lambda r: r.var(),
    "min": lambda r: r.min(),
    "max": lambda r: r.max(),
}


class RollingStatisticsGenerator(BaseFeatureGenerator):
    name = "rolling_statistics_generator"

    def __init__(
        self,
        target_columns: list[str],
        windows: list[int],
        stats: list[str],
        quantiles: list[float],
    ):
        self.target_columns = target_columns
        self.windows = windows
        self.stats = stats
        self.quantiles = quantiles

    def generate(self, df: pd.DataFrame) -> GenerationResult:
        out = df.copy()
        definitions: list[FeatureDefinition] = []
        warnings: list[str] = []

        for col in self.target_columns:
            if col not in df.columns:
                warnings.append(self._missing_input_warning(col))
                continue

            shifted = df[col].shift(1)  # anti-leakage: never include day t itself

            for window in self.windows:
                rolling = shifted.rolling(window=window, min_periods=max(2, window // 2))

                for stat in self.stats:
                    if stat not in _STAT_FUNCS:
                        warnings.append(f"[{self.name}] unknown stat '{stat}' skipped")
                        continue
                    output_col = f"{col}_rolling_{window}_{stat}"
                    out[output_col] = _STAT_FUNCS[stat](rolling)
                    definitions.append(self._definition(col, output_col, window, stat))

                for q in self.quantiles:
                    output_col = f"{col}_rolling_{window}_q{int(q * 100)}"
                    out[output_col] = rolling.quantile(q)
                    definitions.append(self._definition(col, output_col, window, f"quantile_{q}"))

        return GenerationResult(dataframe=out, definitions=definitions, warnings=warnings)

    def _definition(self, col: str, output_col: str, window: int, stat: str) -> FeatureDefinition:
        return FeatureDefinition(
            name=output_col,
            description=f"Rolling {stat} of '{col}' over the trailing {window} day(s), excluding the current day",
            formula=f"{stat}({col}[t-{window}:t-1])",
            business_meaning=(
                f"The recent {stat} level of {col} over the last {window} days — "
                f"smooths daily noise to reveal the underlying trend/spread"
            ),
            category=FeatureCategory.ROLLING_STATISTIC,
            data_type="float",
            dependencies=[col],
            input_columns=[col],
            output_column=output_col,
            expected_range=None,
            version=self.version,
            author=self.author,
            forecast_horizon_relevance=["7_day", "14_day", "30_day"] if window <= 14 else ["14_day", "30_day", "90_day"],
            tags=["rolling", stat, "time_series", f"window_{window}"],
        )
