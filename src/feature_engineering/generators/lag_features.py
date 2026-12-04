"""
Lag Feature Generator.

Design rationale
-----------------
Lag features are the most direct encoding of "recent persistence" and,
critically, of the weekly cycle: lag-7 captures same-weekday behavior
without needing an explicit day-of-week model. Configurable lag windows
(rather than hardcoded 1/7/14) let each facility/metric combination
tune which lags matter once autocorrelation diagnostics (Engine 4) are
run against its own data — a facility with a strong 3-day cycle isn't
forced into the same lag set as one with a strong weekly cycle.
"""

from __future__ import annotations

import pandas as pd

from src.feature_engineering.base.base_generator import (
    BaseFeatureGenerator,
    FeatureCategory,
    FeatureDefinition,
    GenerationResult,
)


class LagFeatureGenerator(BaseFeatureGenerator):
    name = "lag_feature_generator"

    def __init__(self, target_columns: list[str], lag_windows: list[int]):
        self.target_columns = target_columns
        self.lag_windows = lag_windows

    def generate(self, df: pd.DataFrame) -> GenerationResult:
        out = df.copy()
        definitions: list[FeatureDefinition] = []
        warnings: list[str] = []

        for col in self.target_columns:
            if col not in df.columns:
                warnings.append(self._missing_input_warning(col))
                continue
            for lag in self.lag_windows:
                output_col = f"{col}_lag_{lag}"
                out[output_col] = df[col].shift(lag)
                definitions.append(
                    FeatureDefinition(
                        name=output_col,
                        description=f"Value of '{col}' observed {lag} day(s) earlier",
                        formula=f"{col}[t - {lag}]",
                        business_meaning=(
                            f"What {col} was {lag} day(s) ago — a direct persistence signal, "
                            f"and for lag=7/14 a same-weekday comparison"
                        ),
                        category=FeatureCategory.LAG,
                        data_type="float",
                        dependencies=[col],
                        input_columns=[col],
                        output_column=output_col,
                        expected_range=None,
                        version=self.version,
                        author=self.author,
                        forecast_horizon_relevance=self._horizon_relevance(lag),
                        tags=["lag", "persistence", "time_series", f"lag_{lag}"],
                    )
                )
        return GenerationResult(dataframe=out, definitions=definitions, warnings=warnings)

    def _horizon_relevance(self, lag: int) -> list[str]:
        """Shorter lags matter most for short horizons; longer lags remain
        informative further out since they anchor a longer-run level."""
        if lag <= 3:
            return ["7_day"]
        if lag <= 14:
            return ["7_day", "14_day"]
        return ["14_day", "30_day", "90_day"]
