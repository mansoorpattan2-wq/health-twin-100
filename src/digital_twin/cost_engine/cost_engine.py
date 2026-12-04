"""
Cost & Efficiency Engine (Module 6).

Design rationale
-----------------
Every cost line is a transparent multiplication of a configured unit
cost by a quantity already computed by another engine — staffing cost
from the Resource Plan's current-plus-delta counts, expansion cost from
the scenario's `bed_capacity_delta`, emergency cost as a flat
configured cost triggered by `scenario.emergency_event`, and a
shortfall penalty cost representing the operational/quality cost of an
*unresolved* resource gap. No cost number here is estimated by a model —
every one is `unit_cost * quantity`, shown in the breakdown, so a reader
can recompute any total by hand from the reported line items.

Efficiency gain is expressed relative to the baseline's total cost divided
by the metric it's producing (occupied beds served), which lets two
scenarios with different total costs be compared on a "cost per unit of
capacity served" basis, not just raw totals — this is what "efficiency
gain," as distinct from "cost savings," concretely means.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.digital_twin.configuration.digital_twin_config import CostSettings
from src.digital_twin.simulation_engine.simulation_engine import SimulationResult
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class CostBreakdown:
    scenario_name: str
    staffing_cost: float
    expansion_cost: float
    emergency_cost: float
    shortfall_penalty_cost: float
    total_cost: float
    cost_per_occupied_bed: float

    def to_dict(self) -> dict:
        return {
            "scenario_name": self.scenario_name, "staffing_cost": round(self.staffing_cost, 2),
            "expansion_cost": round(self.expansion_cost, 2), "emergency_cost": round(self.emergency_cost, 2),
            "shortfall_penalty_cost": round(self.shortfall_penalty_cost, 2), "total_cost": round(self.total_cost, 2),
            "cost_per_occupied_bed": round(self.cost_per_occupied_bed, 2),
        }

    def to_markdown(self) -> str:
        return "\n".join([
            f"### Cost Breakdown — `{self.scenario_name}` (per day)", "",
            f"- Staffing: ${self.staffing_cost:,.0f}", f"- Capacity expansion: ${self.expansion_cost:,.0f}",
            f"- Emergency response: ${self.emergency_cost:,.0f}", f"- Unresolved shortfall penalty: ${self.shortfall_penalty_cost:,.0f}",
            f"- **Total: ${self.total_cost:,.0f}/day**", f"- Cost per occupied bed: ${self.cost_per_occupied_bed:,.2f}", "",
        ])


class CostEfficiencyEngine:
    """Computes a fully transparent daily cost breakdown from a scenario's simulation result."""

    def __init__(self, settings: CostSettings):
        self.settings = settings

    def compute(self, result: SimulationResult) -> CostBreakdown:
        with StageTimer(logger, "cost_efficiency_engine", extra={"scenario": result.scenario.name}) as timer:
            resource_map = {p.resource_type: p for p in result.resource_plan.projections}
            nurses = resource_map["medical_staff_nurses"].current_assumed_count
            case_workers = resource_map["case_workers"].current_assumed_count
            support_staff = resource_map["support_staff"].current_assumed_count

            staffing_cost = (
                nurses * self.settings.cost_per_nurse_day + case_workers * self.settings.cost_per_case_worker_day +
                support_staff * self.settings.cost_per_support_staff_day
            )
            expansion_cost = max(0, result.scenario.bed_capacity_delta) * self.settings.cost_per_expanded_bed_day
            emergency_cost = self.settings.emergency_response_cost_flat if result.scenario.emergency_event else 0.0

            unresolved_shortfall_units = sum(max(0.0, p.shortfall) for p in result.resource_plan.projections)
            shortfall_penalty_cost = unresolved_shortfall_units * self.settings.cost_per_unmet_shortfall_unit

            total_cost = staffing_cost + expansion_cost + emergency_cost + shortfall_penalty_cost
            avg_occupied_beds = sum(v * result.effective_bed_capacity for v in result.occupancy_forecast.point_forecast) / len(result.occupancy_forecast.point_forecast)
            cost_per_bed = total_cost / max(1.0, avg_occupied_beds)

            timer.rows_processed = 1
            return CostBreakdown(
                scenario_name=result.scenario.name, staffing_cost=staffing_cost, expansion_cost=expansion_cost,
                emergency_cost=emergency_cost, shortfall_penalty_cost=shortfall_penalty_cost, total_cost=total_cost,
                cost_per_occupied_bed=cost_per_bed,
            )

    def efficiency_gain(self, baseline_cost: CostBreakdown, scenario_cost: CostBreakdown) -> float:
        """Positive means the scenario is more cost-efficient per occupied bed than baseline."""
        if baseline_cost.cost_per_occupied_bed == 0:
            return 0.0
        return (baseline_cost.cost_per_occupied_bed - scenario_cost.cost_per_occupied_bed) / baseline_cost.cost_per_occupied_bed
