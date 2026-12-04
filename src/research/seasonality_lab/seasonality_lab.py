"""
Seasonality Lab (Module 3).

Design rationale
-----------------
Weekly, monthly, and annual seasonality are each tested independently via
STL decomposition at the corresponding period, rather than assuming only
one cycle exists — operational healthcare data plausibly has a strong
weekly cycle (elective admissions dropping on weekends) *and* a weaker
annual cycle (seasonal illness patterns), and a single-period test would
only ever find the strongest one. Annual seasonality is only tested when
enough history exists (at least two full cycles) to avoid mistaking a
single year's shape for a genuine repeating pattern — a common overfitting
trap this lab explicitly guards against and reports on, rather than
silently attempting the test anyway.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class SeasonalCycleResult:
    cycle_name: str
    period_days: int
    strength: float
    testable: bool
    reason_if_not_testable: str = ""


@dataclass
class SeasonalityDiagnostics:
    column: str
    cycles: list[SeasonalCycleResult]
    dominant_cycle: str
    dominant_strength: float
    confidence: str
    forecast_implications: str

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "cycles": [
                {
                    "cycle_name": c.cycle_name, "period_days": c.period_days,
                    "strength": round(c.strength, 4), "testable": c.testable,
                    "reason_if_not_testable": c.reason_if_not_testable,
                }
                for c in self.cycles
            ],
            "dominant_cycle": self.dominant_cycle,
            "dominant_strength": round(self.dominant_strength, 4),
            "confidence": self.confidence,
            "forecast_implications": self.forecast_implications,
        }

    def to_markdown(self) -> str:
        lines = [f"### `{self.column}`", ""]
        for c in self.cycles:
            if c.testable:
                lines.append(f"- **{c.cycle_name}** (period={c.period_days}d): strength={c.strength:.3f}")
            else:
                lines.append(f"- **{c.cycle_name}**: not testable — {c.reason_if_not_testable}")
        lines += [
            "",
            f"- **Dominant cycle:** {self.dominant_cycle} (strength={self.dominant_strength:.3f})",
            f"- **Confidence:** {self.confidence}",
            f"- **Forecast implications:** {self.forecast_implications}",
            "",
        ]
        return "\n".join(lines)


class SeasonalityLab:
    """Tests for weekly, monthly, and annual seasonality via STL decomposition at each period."""

    CYCLES = [("weekly", 7), ("monthly", 30), ("annual", 365)]

    def analyze(self, df: pd.DataFrame, target_columns: list[str], date_column: str) -> dict[str, SeasonalityDiagnostics]:
        with StageTimer(logger, "seasonality_lab") as timer:
            df = df.sort_values(date_column)
            results = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"seasonality_lab: column '{col}' not present, skipping", extra={"stage": "seasonality_lab"})
                    continue
                series = df[col].dropna().reset_index(drop=True)
                if len(series) < 14:
                    logger.warning(f"seasonality_lab: '{col}' too short for any cycle test", extra={"stage": "seasonality_lab"})
                    continue
                results[col] = self._analyze_series(col, series)
            timer.rows_processed = len(df)
            return results

    def _analyze_series(self, col: str, series: pd.Series) -> SeasonalityDiagnostics:
        cycles = []
        for name, period in self.CYCLES:
            min_required = period * 3  # require 3 full cycles for a trustworthy STL seasonal estimate
            if len(series) < min_required:
                cycles.append(
                    SeasonalCycleResult(
                        cycle_name=name, period_days=period, strength=0.0, testable=False,
                        reason_if_not_testable=f"needs >= {min_required} observations (3 full cycles), has {len(series)}",
                    )
                )
                continue
            try:
                stl = STL(series, period=period, robust=True).fit()
                resid_var = np.var(stl.resid)
                denom = np.var(stl.seasonal + stl.resid)
                strength = max(0.0, min(1.0, 1 - resid_var / denom)) if denom > 0 else 0.0
                cycles.append(SeasonalCycleResult(cycle_name=name, period_days=period, strength=float(strength), testable=True))
            except Exception as exc:  # noqa: BLE001
                cycles.append(
                    SeasonalCycleResult(
                        cycle_name=name, period_days=period, strength=0.0, testable=False,
                        reason_if_not_testable=f"STL decomposition failed: {exc}",
                    )
                )

        testable_cycles = [c for c in cycles if c.testable]
        if testable_cycles:
            dominant = max(testable_cycles, key=lambda c: c.strength)
            dominant_cycle, dominant_strength = dominant.cycle_name, dominant.strength
        else:
            dominant_cycle, dominant_strength = "none", 0.0

        confidence = self._confidence(dominant_strength, len(series))
        implications = self._implications(dominant_cycle, dominant_strength)

        return SeasonalityDiagnostics(
            column=col, cycles=cycles, dominant_cycle=dominant_cycle,
            dominant_strength=dominant_strength, confidence=confidence,
            forecast_implications=implications,
        )

    def _confidence(self, strength: float, n_obs: int) -> str:
        if n_obs < 90:
            return "low (limited history)"
        if strength > 0.6:
            return "high"
        if strength > 0.3:
            return "moderate"
        return "low"

    def _implications(self, dominant_cycle: str, strength: float) -> str:
        if dominant_cycle == "none" or strength < 0.2:
            return "No strong seasonal cycle detected — calendar features may add limited value; prioritize lag/trend features."
        if dominant_cycle == "weekly":
            return (
                "Strong weekly seasonality — ensure lag-7 features and day-of-week calendar features are included; "
                "a 7-day forecast horizon should be highly learnable from this pattern alone."
            )
        if dominant_cycle == "monthly":
            return "Monthly-scale seasonality detected — consider month/week-of-month calendar features and a 30-day evaluation horizon."
        return "Annual seasonality detected — most useful for the 90-day horizon; requires multi-year history to trust fully."
