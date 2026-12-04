"""
Trend Lab (Module 2).

Design rationale
-----------------
Trend diagnostics here are deliberately *interpretive*, not just
numerical: each metric is accompanied by a plain-language explanation of
what it means and why it matters for forecasting, because this platform's
output is meant to justify modeling choices to a human reviewer (a
modeler deciding on differencing, or a stakeholder reading the research
report), not just to a downstream script. Trend strength and structural
shifts are computed via STL, consistent with Phase 2's diagnostics
approach, so the two phases never disagree about what "trend strength"
means for the same series.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL

from src.utils.exceptions import InsufficientDataError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class TrendDiagnostics:
    column: str
    trend_slope_overall: float
    recent_growth_rate: float
    recent_acceleration: float
    trend_strength: float
    trend_persistence: float
    structural_shift_detected: bool
    interpretation: str

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "trend_slope_overall": round(self.trend_slope_overall, 5),
            "recent_growth_rate": round(self.recent_growth_rate, 5),
            "recent_acceleration": round(self.recent_acceleration, 5),
            "trend_strength": round(self.trend_strength, 4),
            "trend_persistence": round(self.trend_persistence, 4),
            "structural_shift_detected": self.structural_shift_detected,
            "interpretation": self.interpretation,
        }

    def to_markdown(self) -> str:
        return "\n".join([
            f"### `{self.column}`",
            "",
            f"- **Overall trend slope:** {self.trend_slope_overall:.4f} units/day",
            f"- **Recent growth rate (7-day):** {self.recent_growth_rate:.2%}",
            f"- **Recent acceleration:** {self.recent_acceleration:.4f}",
            f"- **Trend strength:** {self.trend_strength:.3f} (0=no trend, 1=trend-dominated)",
            f"- **Trend persistence:** {self.trend_persistence:.3f} (fraction of windows moving in the same direction)",
            f"- **Structural shift detected:** {self.structural_shift_detected}",
            f"- **Interpretation:** {self.interpretation}",
            "",
        ])


class TrendLab:
    """Computes deep trend diagnostics on target time-series columns."""

    def __init__(self, seasonal_period: int = 7, min_observations: int = 21):
        self.seasonal_period = seasonal_period
        self.min_observations = min_observations

    def analyze(self, df: pd.DataFrame, target_columns: list[str], date_column: str) -> dict[str, TrendDiagnostics]:
        with StageTimer(logger, "trend_lab") as timer:
            df = df.sort_values(date_column)
            results = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"trend_lab: column '{col}' not present, skipping", extra={"stage": "trend_lab"})
                    continue
                series = df[col].dropna()
                if len(series) < self.min_observations:
                    logger.warning(
                        f"trend_lab: '{col}' has too few observations ({len(series)}) for reliable trend diagnostics",
                        extra={"stage": "trend_lab"},
                    )
                    continue
                results[col] = self._analyze_series(col, series)
            timer.rows_processed = len(df)
            return results

    def _analyze_series(self, col: str, series: pd.Series) -> TrendDiagnostics:
        x = np.arange(len(series))
        overall_slope = float(np.polyfit(x, series.values, deg=1)[0])

        recent_window = min(14, len(series) - 1)
        recent = series.iloc[-recent_window:]
        prior = series.iloc[-(2 * recent_window):-recent_window] if len(series) >= 2 * recent_window else series.iloc[:recent_window]
        recent_growth_rate = (
            float((recent.mean() - prior.mean()) / prior.mean()) if prior.mean() != 0 else 0.0
        )

        window_slopes = self._windowed_slopes(series, window=7)
        recent_acceleration = float(np.diff(window_slopes[-5:]).mean()) if len(window_slopes) >= 6 else 0.0

        trend_strength, structural_shift = self._stl_trend_strength_and_shift(series)
        trend_persistence = self._persistence(window_slopes)

        interpretation = self._interpret(overall_slope, trend_strength, trend_persistence, structural_shift)

        return TrendDiagnostics(
            column=col,
            trend_slope_overall=overall_slope,
            recent_growth_rate=recent_growth_rate,
            recent_acceleration=recent_acceleration,
            trend_strength=trend_strength,
            trend_persistence=trend_persistence,
            structural_shift_detected=structural_shift,
            interpretation=interpretation,
        )

    def _windowed_slopes(self, series: pd.Series, window: int) -> np.ndarray:
        values = series.values
        slopes = []
        for start in range(0, len(values) - window + 1, window):
            chunk = values[start:start + window]
            if len(chunk) < 3:
                continue
            slopes.append(np.polyfit(np.arange(len(chunk)), chunk, deg=1)[0])
        return np.array(slopes)

    def _persistence(self, window_slopes: np.ndarray) -> float:
        if len(window_slopes) < 2:
            return 0.0
        signs = np.sign(window_slopes)
        same_direction = (signs[1:] == signs[:-1]).mean()
        return float(same_direction)

    def _stl_trend_strength_and_shift(self, series: pd.Series) -> tuple[float, bool]:
        if len(series) < self.min_observations:
            return 0.0, False
        try:
            stl = STL(series.reset_index(drop=True), period=self.seasonal_period, robust=True).fit()
            resid_var = np.var(stl.resid)
            denom = np.var(stl.trend + stl.resid)
            trend_strength = max(0.0, min(1.0, 1 - resid_var / denom)) if denom > 0 else 0.0

            # Structural shift heuristic: split the trend component in half and compare means
            # relative to the overall trend's own variability — a simple, transparent test
            # (formal change-point detection is Module 6's responsibility, not duplicated here).
            trend_component = stl.trend
            midpoint = len(trend_component) // 2
            first_half_mean = trend_component[:midpoint].mean()
            second_half_mean = trend_component[midpoint:].mean()
            trend_std = trend_component.std() or 1.0
            shift_detected = abs(second_half_mean - first_half_mean) > 1.5 * trend_std

            return float(trend_strength), bool(shift_detected)
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"STL trend decomposition failed: {exc}", extra={"stage": "trend_lab"})
            return 0.0, False

    def _interpret(self, slope: float, strength: float, persistence: float, shift: bool) -> str:
        direction = "rising" if slope > 0 else "falling" if slope < 0 else "flat"
        strength_desc = "strong" if strength > 0.6 else "moderate" if strength > 0.3 else "weak"
        persistence_desc = "consistent" if persistence > 0.7 else "inconsistent"
        shift_note = " A structural shift was detected partway through the series — consider segmenting training data at that point." if shift else ""
        return (
            f"The series shows a {strength_desc} {direction} trend with {persistence_desc} direction across "
            f"recent windows. This matters for forecasting because a {strength_desc} trend component means "
            f"models should either explicitly capture trend (e.g., trend feature, differencing) or risk "
            f"systematically under/over-predicting as the series moves away from its historical mean.{shift_note}"
        )
