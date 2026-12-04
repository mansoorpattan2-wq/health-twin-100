"""
Exponentially Weighted Moving Average (EWMA) Feature Generator.

Design rationale
-----------------
EWMA weights recent observations more heavily than a flat rolling mean,
so it adapts faster to a regime change (e.g., a sudden admissions surge)
while still smoothing day-to-day noise — a middle ground between a raw
lag (no smoothing, fully reactive) and a long rolling mean (heavy
smoothing, slow to react). Like rolling features, the series is shifted
by one day before the EWMA is computed to prevent same-day leakage.
"""

from __future__ import annotations

import pandas as pd

from src.feature_engineering.base.base_generator import (
    BaseFeatureGenerator,
    FeatureCategory,
    FeatureDefinition,
    GenerationResult,
)


class EWMAFeatureGenerator(BaseFeatureGenerator):
    name = "ewma_feature_generator"

    def __init__(self, target_columns: list[str], spans: list[int]):
        self.target_columns = target_columns
        self.spans = spans

    def generate(self, df: pd.DataFrame) -> GenerationResult:
        out = df.copy()
        definitions: list[FeatureDefinition] = []
        warnings: list[str] = []

        for col in self.target_columns:
            if col not in df.columns:
                warnings.append(self._missing_input_warning(col))
                continue

            shifted = df[col].shift(1)

            for span in self.spans:
                output_col = f"{col}_ewma_{span}"
                out[output_col] = shifted.ewm(span=span, adjust=False, min_periods=max(2, span // 2)).mean()
                definitions.append(
                    FeatureDefinition(
                        name=output_col,
                        description=f"Exponentially weighted moving average of '{col}' with span={span}",
                        formula=f"EWMA({col}, span={span})",
                        business_meaning=(
                            f"A recency-weighted average of {col} — reacts faster to recent "
                            f"shifts than an equal-weight rolling mean of the same length"
                        ),
                        category=FeatureCategory.EWMA,
                        data_type="float",
                        dependencies=[col],
                        input_columns=[col],
                        output_column=output_col,
                        expected_range=None,
                        version=self.version,
                        author=self.author,
                        forecast_horizon_relevance=["7_day", "14_day"] if span <= 7 else ["14_day", "30_day"],
                        tags=["ewma", "smoothing", "time_series", f"span_{span}"],
                    )
                )
        return GenerationResult(dataframe=out, definitions=definitions, warnings=warnings)
