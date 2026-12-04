"""
Calendar Intelligence Generator.

Design rationale
-----------------
Calendar features directly encode the dominant *known* drivers of
operational demand (weekly cycle, month/quarter boundaries, holidays)
rather than forcing lag/rolling features to rediscover them statistically.
Day-of-week and day-of-year are additionally cyclically encoded via
sin/cos so that adjacent points on the cycle (e.g., day 6 and day 0)
are numerically adjacent too — a plain integer encoding would falsely
tell a model that Sunday (6) and Monday (0) are far apart.

Holiday integration is implemented as a hook: `holiday_dates` is a
configurable list of ISO date strings (from `FESchemaConfig`), not a
hardcoded calendar library dependency, so a deployment can supply its
own regional/facility-specific holiday list without a code change.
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


class CalendarFeatureGenerator(BaseFeatureGenerator):
    name = "calendar_feature_generator"

    def __init__(self, date_column: str, holiday_dates: list[str] | None = None):
        self.date_column = date_column
        self.holiday_dates = set(pd.to_datetime(holiday_dates)) if holiday_dates else set()

    def generate(self, df: pd.DataFrame) -> GenerationResult:
        warnings: list[str] = []
        if self.date_column not in df.columns:
            warnings.append(self._missing_input_warning(self.date_column))
            return GenerationResult(dataframe=df.copy(), definitions=[], warnings=warnings)

        out = df.copy()
        dt = pd.to_datetime(out[self.date_column])
        definitions: list[FeatureDefinition] = []

        simple_fields = {
            "day_of_week": (dt.dt.dayofweek, "int", "0=Monday..6=Sunday"),
            "week_of_year": (dt.dt.isocalendar().week.astype("Int64"), "int", "ISO week number (1-53)"),
            "month": (dt.dt.month, "int", "Calendar month (1-12)"),
            "quarter": (dt.dt.quarter, "int", "Calendar quarter (1-4)"),
            "year": (dt.dt.year, "int", "Calendar year"),
        }
        for feature_name, (series, dtype, meaning) in simple_fields.items():
            out[feature_name] = series
            definitions.append(
                self._definition(feature_name, feature_name, meaning, dtype, ["calendar"])
            )

        flag_fields = {
            "is_weekend": (dt.dt.dayofweek.isin([5, 6]), "Saturday or Sunday"),
            "is_month_start": (dt.dt.is_month_start, "First calendar day of the month"),
            "is_month_end": (dt.dt.is_month_end, "Last calendar day of the month"),
            "is_quarter_start": (dt.dt.is_quarter_start, "First calendar day of the quarter"),
            "is_quarter_end": (dt.dt.is_quarter_end, "Last calendar day of the quarter"),
        }
        for feature_name, (series, meaning) in flag_fields.items():
            out[feature_name] = series.astype(int)
            definitions.append(
                self._definition(feature_name, feature_name, meaning, "int (0/1)", ["calendar", "flag"])
            )

        # Cyclical encoding — avoids the false discontinuity of a linear day-of-week/day-of-year integer
        out["day_of_week_sin"] = np.sin(2 * np.pi * dt.dt.dayofweek / 7)
        out["day_of_week_cos"] = np.cos(2 * np.pi * dt.dt.dayofweek / 7)
        out["day_of_year_sin"] = np.sin(2 * np.pi * dt.dt.dayofyear / 365.25)
        out["day_of_year_cos"] = np.cos(2 * np.pi * dt.dt.dayofyear / 365.25)
        for name in ("day_of_week_sin", "day_of_week_cos", "day_of_year_sin", "day_of_year_cos"):
            definitions.append(
                self._definition(
                    name, name,
                    "Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent",
                    "float", ["calendar", "cyclical_encoding"],
                    category=FeatureCategory.CYCLICAL_ENCODING,
                )
            )

        # Holiday hook
        out["is_holiday"] = dt.isin(self.holiday_dates).astype(int)
        definitions.append(
            self._definition(
                "is_holiday", "is_holiday",
                "Configurable holiday flag — populated from FESchemaConfig.holiday_dates",
                "int (0/1)", ["calendar", "holiday"],
            )
        )

        return GenerationResult(dataframe=out, definitions=definitions, warnings=warnings)

    def _definition(
        self,
        name: str,
        output_col: str,
        meaning: str,
        dtype: str,
        tags: list[str],
        category: FeatureCategory = FeatureCategory.CALENDAR,
    ) -> FeatureDefinition:
        return FeatureDefinition(
            name=name,
            description=f"Calendar feature: {meaning}",
            formula=f"derived from '{self.date_column}'",
            business_meaning=meaning,
            category=category,
            data_type=dtype,
            dependencies=[self.date_column],
            input_columns=[self.date_column],
            output_column=output_col,
            expected_range=None,
            version=self.version,
            author=self.author,
            forecast_horizon_relevance=["7_day", "14_day", "30_day", "90_day"],
            tags=tags,
        )
