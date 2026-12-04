"""
Autocorrelation Lab (Module 5).

Design rationale
-----------------
ACF tells us which lags are correlated with the current value at all
(including indirectly, through intermediate lags); PACF isolates the
*direct* relationship at each lag after controlling for shorter lags —
the two together are what determine which lag features (Phase 2) actually
carry independent information versus which are redundant restatements of
a shorter lag. "Memory length" here is operationalized concretely as the
last lag at which ACF remains statistically significant (outside the
95% confidence band under a white-noise null) — a defensible, reproducible
definition rather than a vague notion of "how much history matters."
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import acf, pacf

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class AutocorrelationDiagnostics:
    column: str
    acf_values: list[float]
    pacf_values: list[float]
    significant_lags: list[int]
    memory_length: int
    forecast_horizon_insight: str

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "acf_values": [round(v, 4) for v in self.acf_values],
            "pacf_values": [round(v, 4) for v in self.pacf_values],
            "significant_lags": self.significant_lags,
            "memory_length": self.memory_length,
            "forecast_horizon_insight": self.forecast_horizon_insight,
        }

    def to_markdown(self) -> str:
        return "\n".join([
            f"### `{self.column}`",
            "",
            f"- **Statistically significant lags (95% CI):** {self.significant_lags}",
            f"- **Memory length:** {self.memory_length} day(s) — last lag with significant autocorrelation",
            f"- **Forecast horizon insight:** {self.forecast_horizon_insight}",
            "",
        ])


class AutocorrelationLab:
    """Computes ACF/PACF, identifies significant lags, and derives a memory-length estimate."""

    def __init__(self, max_lags: int = 30):
        self.max_lags = max_lags

    def analyze(self, df: pd.DataFrame, target_columns: list[str]) -> dict[str, AutocorrelationDiagnostics]:
        with StageTimer(logger, "autocorrelation_lab") as timer:
            results = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"autocorrelation_lab: column '{col}' not present, skipping", extra={"stage": "autocorrelation_lab"})
                    continue
                series = df[col].dropna()
                n_lags = min(self.max_lags, len(series) // 2 - 1)
                if n_lags < 2:
                    logger.warning(f"autocorrelation_lab: '{col}' too short for ACF/PACF", extra={"stage": "autocorrelation_lab"})
                    continue
                results[col] = self._analyze_series(col, series, n_lags)
            timer.rows_processed = len(df)
            return results

    def _analyze_series(self, col: str, series: pd.Series, n_lags: int) -> AutocorrelationDiagnostics:
        acf_values, confint = acf(series, nlags=n_lags, alpha=0.05, fft=True)
        pacf_values = pacf(series, nlags=n_lags)

        # A lag is "significant" if its ACF confidence interval excludes zero (post lag-0)
        significant_lags = []
        for lag in range(1, n_lags + 1):
            lower, upper = confint[lag][0] - acf_values[lag], confint[lag][1] - acf_values[lag]
            if not (lower <= 0 <= upper):
                significant_lags.append(lag)

        memory_length = max(significant_lags) if significant_lags else 0
        insight = self._insight(significant_lags, memory_length)

        return AutocorrelationDiagnostics(
            column=col, acf_values=acf_values.tolist(), pacf_values=pacf_values.tolist(),
            significant_lags=significant_lags, memory_length=memory_length,
            forecast_horizon_insight=insight,
        )

    def _insight(self, significant_lags: list[int], memory_length: int) -> str:
        if not significant_lags:
            return "No lags show significant autocorrelation — the series behaves close to white noise; lag features may add little value."
        has_weekly = 7 in significant_lags or 14 in significant_lags
        weekly_note = " Lag-7/14 significance confirms a weekly cycle worth encoding explicitly." if has_weekly else ""
        if memory_length <= 7:
            horizon_note = "supports short-horizon (7-day) forecasting well but offers limited direct signal for 30+ day horizons"
        elif memory_length <= 14:
            horizon_note = "supports both 7- and 14-day horizons reasonably well"
        else:
            horizon_note = "supports longer-horizon forecasting; the series retains memory well beyond two weeks"
        return f"Significant autocorrelation extends to lag {memory_length}, which {horizon_note}.{weekly_note}"
