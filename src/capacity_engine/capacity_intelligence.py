"""
Capacity Intelligence Engine (Module 1).

Design rationale
-----------------
Occupancy is treated as the primary capacity signal (it's the direct
"how full are we" metric Phase 1 already collects), with admissions
forecast used to project forward stress *before* occupancy itself
reflects it — this is what turns capacity intelligence from a rear-view
mirror ("we're at 92% today") into a forward-looking instrument ("we
expect 92% in 4 days"), which is the entire point of a decision system
sitting on top of a forecasting platform rather than just a live-metrics
dashboard.

Capacity Health Score is a single composite (0-1) built from named
subscores (current utilization headroom, forecast stress, trend
direction) — the same transparent-composite pattern used for every score
in this project — so "why is capacity health low" is always traceable to
a specific subscore, not a single opaque number.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.decision_engine.configuration.decision_config import CapacitySettings
from src.decision_engine.forecast_generator import MetricForecast
from src.utils.exceptions import CapacityComputationError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class CapacityReport:
    current_occupancy_pct: float
    available_capacity_beds: float
    capacity_buffer_pct: float
    rolling_trend_direction: str
    rolling_trend_slope: float
    expected_stress_days: list[str]  # forecast dates where occupancy is expected to cross the warning threshold
    peak_forecast_occupancy_pct: float
    peak_forecast_date: str
    capacity_status: str  # normal | watch | stress | critical
    capacity_health_score: float
    health_subscores: dict[str, float]
    operational_summary: str

    def to_dict(self) -> dict:
        return {
            "current_occupancy_pct": round(self.current_occupancy_pct, 4),
            "available_capacity_beds": round(self.available_capacity_beds, 2),
            "capacity_buffer_pct": round(self.capacity_buffer_pct, 4),
            "rolling_trend_direction": self.rolling_trend_direction,
            "rolling_trend_slope": round(self.rolling_trend_slope, 5),
            "expected_stress_days": self.expected_stress_days,
            "peak_forecast_occupancy_pct": round(self.peak_forecast_occupancy_pct, 4),
            "peak_forecast_date": self.peak_forecast_date,
            "capacity_status": self.capacity_status,
            "capacity_health_score": round(self.capacity_health_score, 4),
            "health_subscores": {k: round(v, 4) for k, v in self.health_subscores.items()},
            "operational_summary": self.operational_summary,
        }

    def to_markdown(self) -> str:
        return "\n".join([
            "# Capacity Intelligence Report", "",
            f"**Status: {self.capacity_status.upper()}** (Health Score: {self.capacity_health_score:.1%})", "",
            f"- Current occupancy: {self.current_occupancy_pct:.1%}",
            f"- Available capacity: {self.available_capacity_beds:.0f} beds",
            f"- Capacity buffer: {self.capacity_buffer_pct:.1%}",
            f"- Rolling trend: {self.rolling_trend_direction} (slope={self.rolling_trend_slope:.4f}/day)",
            f"- Peak forecast occupancy: {self.peak_forecast_occupancy_pct:.1%} on {self.peak_forecast_date}",
            f"- Expected stress day(s): {', '.join(self.expected_stress_days) or 'none'}",
            "", "## Health Subscores", "",
            *[f"- {k.replace('_', ' ').title()}: {v:.1%}" for k, v in self.health_subscores.items()],
            "", "## Operational Summary", "", self.operational_summary, "",
        ])


class CapacityIntelligenceEngine:
    """Computes current and forecast-forward capacity metrics and a composite Capacity Health Score."""

    def __init__(self, settings: CapacitySettings):
        self.settings = settings

    def analyze(self, occupancy_series: pd.Series, occupancy_forecast: MetricForecast) -> CapacityReport:
        with StageTimer(logger, "capacity_intelligence_engine") as timer:
            if occupancy_series.empty:
                raise CapacityComputationError("Occupancy series is empty — cannot compute capacity intelligence")

            current_occupancy = float(occupancy_series.iloc[-1])
            available_beds = max(0.0, (1 - current_occupancy) * self.settings.total_bed_capacity)
            buffer_pct = 1 - current_occupancy

            trend_direction, trend_slope = self._rolling_trend(occupancy_series)

            peak_value = max(occupancy_forecast.point_forecast)
            peak_idx = occupancy_forecast.point_forecast.index(peak_value)
            peak_date = occupancy_forecast.dates[peak_idx]

            stress_days = [
                d for d, v in zip(occupancy_forecast.dates, occupancy_forecast.point_forecast)
                if v >= self.settings.stress_warning_threshold
            ]

            status = self._status(current_occupancy, peak_value)
            health_subscores = self._health_subscores(current_occupancy, peak_value, trend_slope)
            health_score = float(np.mean(list(health_subscores.values())))

            summary = self._summary(status, current_occupancy, peak_value, peak_date, trend_direction, stress_days)

            timer.rows_processed = len(occupancy_series)
            return CapacityReport(
                current_occupancy_pct=current_occupancy, available_capacity_beds=available_beds,
                capacity_buffer_pct=buffer_pct, rolling_trend_direction=trend_direction, rolling_trend_slope=trend_slope,
                expected_stress_days=stress_days, peak_forecast_occupancy_pct=peak_value, peak_forecast_date=peak_date,
                capacity_status=status, capacity_health_score=health_score, health_subscores=health_subscores,
                operational_summary=summary,
            )

    def _rolling_trend(self, series: pd.Series) -> tuple[str, float]:
        window = min(self.settings.trend_window_days, len(series))
        recent = series.iloc[-window:]
        if len(recent) < 2:
            return "insufficient data", 0.0
        x = np.arange(len(recent))
        slope = float(np.polyfit(x, recent.values, deg=1)[0])
        direction = "rising" if slope > 0.001 else "falling" if slope < -0.001 else "stable"
        return direction, slope

    def _status(self, current: float, peak_forecast: float) -> str:
        worst = max(current, peak_forecast)
        if worst >= self.settings.stress_critical_threshold:
            return "critical"
        if worst >= self.settings.stress_warning_threshold:
            return "stress"
        if worst >= self.settings.stress_warning_threshold - 0.10:
            return "watch"
        return "normal"

    def _health_subscores(self, current: float, peak_forecast: float, trend_slope: float) -> dict[str, float]:
        # Headroom is scored relative to the buffer needed to reach the warning line, not relative
        # to raw distance-to-critical from zero occupancy — the latter made even a comfortably normal
        # occupancy level (e.g. 65%) score as low "headroom" simply because 65% is most of the way to
        # 95%, which contradicted the plain-language capacity_status ("normal") shown alongside it.
        safe_margin = max(1e-6, self.settings.stress_critical_threshold - self.settings.stress_warning_threshold)
        current_buffer = max(0.0, self.settings.stress_warning_threshold - current)
        forecast_buffer = max(0.0, self.settings.stress_warning_threshold - peak_forecast)
        current_headroom = min(1.0, current_buffer / safe_margin + 0.5) if current < self.settings.stress_warning_threshold else max(0.0, 1.0 - (current - self.settings.stress_warning_threshold) / safe_margin)
        forecast_headroom = min(1.0, forecast_buffer / safe_margin + 0.5) if peak_forecast < self.settings.stress_warning_threshold else max(0.0, 1.0 - (peak_forecast - self.settings.stress_warning_threshold) / safe_margin)
        # A flat trend (slope=0) scores 1.0; a rising trend is penalized proportionally, using a fixed
        # scale (not the warning-to-critical margin, which can be small and made even mild trends
        # score unreasonably low).
        trend_score = max(0.0, min(1.0, 1.0 - max(0.0, trend_slope) * 50))
        return {"current_headroom": current_headroom, "forecast_headroom": forecast_headroom, "trend_stability": trend_score}

    def _summary(self, status: str, current: float, peak: float, peak_date: str, trend: str, stress_days: list[str]) -> str:
        if status == "critical":
            return (
                f"Capacity is at CRITICAL risk: current occupancy {current:.1%}, forecast to reach {peak:.1%} "
                f"by {peak_date}. The {trend} trend and {len(stress_days)} forecast day(s) above the warning "
                f"threshold indicate immediate operational attention is needed."
            )
        if status == "stress":
            return (
                f"Capacity is under STRESS: forecast occupancy reaches {peak:.1%} on {peak_date} "
                f"({len(stress_days)} day(s) above threshold). Trend is {trend}."
            )
        if status == "watch":
            return f"Capacity is approaching stress levels (peak forecast {peak:.1%} on {peak_date}); trend is {trend} — worth monitoring."
        return f"Capacity is NORMAL: current {current:.1%}, forecast peak {peak:.1%}; trend is {trend}."
