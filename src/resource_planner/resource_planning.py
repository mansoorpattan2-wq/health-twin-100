"""
Resource Planning Engine (Module 3).

Design rationale
-----------------
Staffing ratios (patients-per-nurse, patients-per-case-worker,
beds-per-support-staff) are explicit, named, configurable constants
rather than learned or hardcoded — these are real operational policy
numbers a facility administrator sets, not something a forecasting
model should infer. The engine's job is purely arithmetic translation:
forecasted demand (occupied beds) times a ratio equals required staff,
compared against a configurable "current staffing" assumption to compute
a shortfall.

Shelters, medical staff, case workers, beds, and support resources are
all covered by the same generic `_project_resource` computation with a
different ratio and label per resource type — this is deliberately
uniform rather than several hand-written near-duplicate methods, so
adding a new resource type later is a one-line addition, not a new method.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from src.decision_engine.configuration.decision_config import CapacitySettings, ResourceSettings
from src.decision_engine.forecast_generator import MetricForecast
from src.utils.exceptions import ResourcePlanningError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ResourceProjection:
    resource_type: str
    current_assumed_count: float
    peak_projected_need: float
    peak_date: str
    shortfall: float
    shortfall_ratio: float
    recommendation: str

    def to_dict(self) -> dict:
        return {
            "resource_type": self.resource_type, "current_assumed_count": round(self.current_assumed_count, 2),
            "peak_projected_need": round(self.peak_projected_need, 2), "peak_date": self.peak_date,
            "shortfall": round(self.shortfall, 2), "shortfall_ratio": round(self.shortfall_ratio, 4),
            "recommendation": self.recommendation,
        }


@dataclass
class ResourcePlanReport:
    projections: list[ResourceProjection]
    max_shortfall_ratio: float
    narrative: str

    def to_dict(self) -> dict:
        return {
            "projections": [p.to_dict() for p in self.projections],
            "max_shortfall_ratio": round(self.max_shortfall_ratio, 4), "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = ["# Resource Planning Report", "", self.narrative, "", "## Projections", ""]
        for p in self.projections:
            lines.append(
                f"- **{p.resource_type}**: current={p.current_assumed_count:.1f}, "
                f"peak need={p.peak_projected_need:.1f} on {p.peak_date}, shortfall={p.shortfall:.1f} "
                f"({p.shortfall_ratio:+.1%}) — {p.recommendation}"
            )
        return "\n".join(lines)


class ResourcePlanningEngine:
    """Projects future resource demand from forecasted occupancy and flags shortfalls against current staffing."""

    def __init__(self, capacity: CapacitySettings, resources: ResourceSettings):
        self.capacity = capacity
        self.resources = resources

    def plan(
        self, occupancy_forecast: MetricForecast,
        current_nurses: float, current_case_workers: float, current_support_staff: float, current_beds: float | None = None,
    ) -> ResourcePlanReport:
        with StageTimer(logger, "resource_planning_engine"):
            occupied_beds_forecast = [v * self.capacity.total_bed_capacity for v in occupancy_forecast.point_forecast]
            beds_capacity = current_beds if current_beds is not None else self.capacity.total_bed_capacity

            projections = [
                self._project_resource(
                    "medical_staff_nurses", current_nurses, occupied_beds_forecast, occupancy_forecast.dates,
                    self.resources.patients_per_nurse,
                ),
                self._project_resource(
                    "case_workers", current_case_workers, occupied_beds_forecast, occupancy_forecast.dates,
                    self.resources.patients_per_case_worker,
                ),
                self._project_resource(
                    "support_staff", current_support_staff, occupied_beds_forecast, occupancy_forecast.dates,
                    self.resources.beds_per_support_staff,
                ),
                self._project_beds(beds_capacity, occupied_beds_forecast, occupancy_forecast.dates),
            ]

            max_shortfall = max((p.shortfall_ratio for p in projections), default=0.0)
            narrative = self._narrative(projections, max_shortfall)

            return ResourcePlanReport(projections=projections, max_shortfall_ratio=max_shortfall, narrative=narrative)

    def _project_resource(self, resource_type: str, current_count: float, occupied_beds_forecast: list[float], dates: list[str], patients_per_unit: float) -> ResourceProjection:
        required = [beds / patients_per_unit for beds in occupied_beds_forecast]
        peak_idx = int(np.argmax(required))
        peak_need, peak_date = required[peak_idx], dates[peak_idx]
        shortfall = peak_need - current_count
        shortfall_ratio = shortfall / current_count if current_count > 0 else (1.0 if shortfall > 0 else 0.0)
        recommendation = self._recommend(resource_type, shortfall_ratio)
        return ResourceProjection(
            resource_type=resource_type, current_assumed_count=current_count, peak_projected_need=peak_need,
            peak_date=peak_date, shortfall=shortfall, shortfall_ratio=shortfall_ratio, recommendation=recommendation,
        )

    def _project_beds(self, current_beds: float, occupied_beds_forecast: list[float], dates: list[str]) -> ResourceProjection:
        peak_idx = int(np.argmax(occupied_beds_forecast))
        peak_need, peak_date = occupied_beds_forecast[peak_idx], dates[peak_idx]
        shortfall = peak_need - current_beds
        shortfall_ratio = shortfall / current_beds if current_beds > 0 else 0.0
        recommendation = self._recommend("beds", shortfall_ratio)
        return ResourceProjection(
            resource_type="beds", current_assumed_count=current_beds, peak_projected_need=peak_need,
            peak_date=peak_date, shortfall=shortfall, shortfall_ratio=shortfall_ratio, recommendation=recommendation,
        )

    def _recommend(self, resource_type: str, shortfall_ratio: float) -> str:
        if shortfall_ratio > self.resources.shortage_buffer_pct:
            return f"Increase {resource_type} allocation — projected need exceeds current by {shortfall_ratio:.1%}"
        if shortfall_ratio < -self.resources.shortage_buffer_pct:
            return f"Current {resource_type} allocation exceeds projected need by {abs(shortfall_ratio):.1%} — no action needed"
        return f"Current {resource_type} allocation is adequate for projected need"

    def _narrative(self, projections: list[ResourceProjection], max_shortfall: float) -> str:
        shortages = [p for p in projections if p.shortfall_ratio > self.resources.shortage_buffer_pct]
        if not shortages:
            return "No resource shortages projected within the forecast horizon at current staffing/bed assumptions."
        names = ", ".join(p.resource_type for p in shortages)
        return f"Projected shortfalls in: {names}. Largest relative shortfall: {max_shortfall:.1%}."
