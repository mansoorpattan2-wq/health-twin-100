"""
Resource Simulator (Module 5).

Design rationale
-----------------
Reuses Phase 6's `ResourcePlanReport` (already computed per scenario by
the Simulation Engine) rather than recomputing resource projections —
this module's genuinely new contribution is the **optimization
suggestion**: for each resource type still showing a shortfall, it
computes the minimal additional delta that would bring the shortfall to
zero (a simple closed-form solve: `shortfall` is already `peak_need -
current`, so the minimal delta *is* the shortfall — reported explicitly
rather than left for the reader to infer). Utilization is computed
directly from the same resource projections, so utilization and
shortfall reported here can never be inconsistent with the resource plan
they're derived from.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.resource_planner.resource_planning import ResourcePlanReport
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ResourceOptimizationSuggestion:
    resource_type: str
    current_shortfall: float
    minimal_delta_to_resolve: float
    projected_utilization_after_fix: float

    def to_dict(self) -> dict:
        return {
            "resource_type": self.resource_type, "current_shortfall": round(self.current_shortfall, 2),
            "minimal_delta_to_resolve": round(self.minimal_delta_to_resolve, 2),
            "projected_utilization_after_fix": round(self.projected_utilization_after_fix, 4),
        }


@dataclass
class ResourceSimulationReport:
    scenario_name: str
    utilization_by_resource: dict[str, float]
    suggestions: list[ResourceOptimizationSuggestion]
    narrative: str

    def to_dict(self) -> dict:
        return {
            "scenario_name": self.scenario_name,
            "utilization_by_resource": {k: round(v, 4) for k, v in self.utilization_by_resource.items()},
            "suggestions": [s.to_dict() for s in self.suggestions], "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = [f"### Resource Simulation — `{self.scenario_name}`", "", "**Utilization:**", ""]
        lines += [f"- {k}: {v:.1%}" for k, v in self.utilization_by_resource.items()]
        lines += ["", "**Optimization suggestions:**", ""]
        lines += [
            f"- {s.resource_type}: add {s.minimal_delta_to_resolve:.1f} to resolve shortfall "
            f"(utilization after fix: {s.projected_utilization_after_fix:.1%})"
            for s in self.suggestions
        ] or ["  None needed — no shortfalls detected."]
        lines += ["", self.narrative, ""]
        return "\n".join(lines)


class ResourceSimulator:
    """Derives utilization and minimal-fix optimization suggestions from an already-computed resource plan."""

    def simulate(self, scenario_name: str, resource_plan: ResourcePlanReport) -> ResourceSimulationReport:
        with StageTimer(logger, "resource_simulator", extra={"scenario": scenario_name}) as timer:
            utilization = {
                p.resource_type: p.peak_projected_need / max(1e-6, p.current_assumed_count) for p in resource_plan.projections
            }
            suggestions = [
                ResourceOptimizationSuggestion(
                    resource_type=p.resource_type, current_shortfall=p.shortfall, minimal_delta_to_resolve=max(0.0, p.shortfall),
                    projected_utilization_after_fix=p.peak_projected_need / max(1e-6, p.current_assumed_count + max(0.0, p.shortfall)),
                )
                for p in resource_plan.projections if p.shortfall > 0
            ]
            narrative = (
                f"{len(suggestions)} resource type(s) require adjustment to fully meet projected peak demand."
                if suggestions else "All resource types are adequately provisioned for projected peak demand."
            )
            timer.rows_processed = len(resource_plan.projections)
            return ResourceSimulationReport(scenario_name=scenario_name, utilization_by_resource=utilization, suggestions=suggestions, narrative=narrative)
