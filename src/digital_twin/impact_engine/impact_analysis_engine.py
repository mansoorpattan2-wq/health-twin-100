"""
Impact Analysis Engine (Module 3).

Design rationale
-----------------
Every impact number here is a direct diff between two already-computed
`SimulationResult` objects (a scenario vs. the baseline) — this module
performs no simulation of its own, only comparison, consistent with the
"reporting/analysis layers never recompute" discipline used throughout
this project. Diffing forces internal consistency: a scenario's reported
"capacity difference" can never disagree with what a reader would get by
manually subtracting the two capacity reports, because that subtraction
*is* the implementation.

Cost difference is computed via the Cost Engine (Module 6) applied to
both the baseline and the scenario, then diffed — again, comparison, not
independent computation — so the impact report and the cost report can
never silently drift apart.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.digital_twin.cost_engine.cost_engine import CostBreakdown
from src.digital_twin.simulation_engine.simulation_engine import SimulationResult
from src.utils.exceptions import ImpactAnalysisError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ImpactSummary:
    scenario_name: str
    forecast_change_admissions_pct: float
    forecast_change_occupancy_pct_points: float
    capacity_health_delta: float
    capacity_status_changed: bool
    risk_score_delta: float
    risk_level_changed: bool
    confidence_score_delta: float
    cost_delta: float
    resource_shortfall_delta: float
    n_new_alerts: int
    n_new_recommendations: int
    operational_impact_narrative: str
    decision_impact_narrative: str

    def to_dict(self) -> dict:
        return {
            "scenario_name": self.scenario_name,
            "forecast_change_admissions_pct": round(self.forecast_change_admissions_pct, 4),
            "forecast_change_occupancy_pct_points": round(self.forecast_change_occupancy_pct_points, 4),
            "capacity_health_delta": round(self.capacity_health_delta, 4),
            "capacity_status_changed": self.capacity_status_changed,
            "risk_score_delta": round(self.risk_score_delta, 4),
            "risk_level_changed": self.risk_level_changed,
            "confidence_score_delta": round(self.confidence_score_delta, 2),
            "cost_delta": round(self.cost_delta, 2),
            "resource_shortfall_delta": round(self.resource_shortfall_delta, 4),
            "n_new_alerts": self.n_new_alerts,
            "n_new_recommendations": self.n_new_recommendations,
            "operational_impact_narrative": self.operational_impact_narrative,
            "decision_impact_narrative": self.decision_impact_narrative,
        }

    def to_markdown(self) -> str:
        return "\n".join([
            f"### Impact of `{self.scenario_name}` vs. baseline", "",
            f"- Admissions forecast change: {self.forecast_change_admissions_pct:+.1%}",
            f"- Occupancy forecast change: {self.forecast_change_occupancy_pct_points:+.1f} percentage points",
            f"- Capacity health delta: {self.capacity_health_delta:+.1%}" + (" (status changed)" if self.capacity_status_changed else ""),
            f"- Risk score delta: {self.risk_score_delta:+.3f}" + (" (level changed)" if self.risk_level_changed else ""),
            f"- Confidence score delta: {self.confidence_score_delta:+.1f}",
            f"- Cost delta: ${self.cost_delta:+,.0f}/day",
            f"- Resource shortfall delta: {self.resource_shortfall_delta:+.1%}",
            f"- New alerts: {self.n_new_alerts}, new recommendations: {self.n_new_recommendations}",
            "", self.operational_impact_narrative, "", self.decision_impact_narrative, "",
        ])


class ImpactAnalysisEngine:
    """Computes a structured, evidence-linked diff between a scenario's simulation and the baseline."""

    def analyze(self, baseline: SimulationResult, scenario_result: SimulationResult, baseline_cost: CostBreakdown, scenario_cost: CostBreakdown) -> ImpactSummary:
        with StageTimer(logger, "impact_analysis_engine", extra={"scenario": scenario_result.scenario.name}) as timer:
            baseline_admissions_avg = sum(baseline.admissions_forecast.point_forecast) / len(baseline.admissions_forecast.point_forecast)
            scenario_admissions_avg = sum(scenario_result.admissions_forecast.point_forecast) / len(scenario_result.admissions_forecast.point_forecast)
            admissions_change_pct = (scenario_admissions_avg - baseline_admissions_avg) / (baseline_admissions_avg + 1e-6)

            baseline_occ_avg = sum(baseline.occupancy_forecast.point_forecast) / len(baseline.occupancy_forecast.point_forecast)
            scenario_occ_avg = sum(scenario_result.occupancy_forecast.point_forecast) / len(scenario_result.occupancy_forecast.point_forecast)
            occupancy_change_points = scenario_occ_avg - baseline_occ_avg

            capacity_health_delta = scenario_result.capacity_report.capacity_health_score - baseline.capacity_report.capacity_health_score
            capacity_status_changed = scenario_result.capacity_report.capacity_status != baseline.capacity_report.capacity_status

            risk_score_delta = scenario_result.risk_report.overall_score - baseline.risk_report.overall_score
            risk_level_changed = scenario_result.risk_report.overall_level != baseline.risk_report.overall_level

            confidence_delta = scenario_result.confidence_report.decision_confidence_score - baseline.confidence_report.decision_confidence_score
            cost_delta = scenario_cost.total_cost - baseline_cost.total_cost
            resource_shortfall_delta = scenario_result.resource_plan.max_shortfall_ratio - baseline.resource_plan.max_shortfall_ratio

            n_new_alerts = max(0, len(scenario_result.alerts) - len(baseline.alerts))
            n_new_recommendations = max(0, len(scenario_result.prioritized_recommendations) - len(baseline.prioritized_recommendations))

            operational_narrative = self._operational_narrative(admissions_change_pct, occupancy_change_points, capacity_status_changed, scenario_result)
            decision_narrative = self._decision_narrative(risk_level_changed, confidence_delta, n_new_recommendations, scenario_result)

            timer.rows_processed = 1
            return ImpactSummary(
                scenario_name=scenario_result.scenario.name, forecast_change_admissions_pct=admissions_change_pct,
                forecast_change_occupancy_pct_points=occupancy_change_points, capacity_health_delta=capacity_health_delta,
                capacity_status_changed=capacity_status_changed, risk_score_delta=risk_score_delta, risk_level_changed=risk_level_changed,
                confidence_score_delta=confidence_delta, cost_delta=cost_delta, resource_shortfall_delta=resource_shortfall_delta,
                n_new_alerts=n_new_alerts, n_new_recommendations=n_new_recommendations,
                operational_impact_narrative=operational_narrative, decision_impact_narrative=decision_narrative,
            )

    def _operational_narrative(self, admissions_change_pct, occupancy_change_points, status_changed, scenario_result) -> str:
        direction = "increase" if admissions_change_pct > 0 else "decrease" if admissions_change_pct < 0 else "no change"
        status_note = f" Capacity status shifts to **{scenario_result.capacity_report.capacity_status.upper()}**." if status_changed else ""
        return (
            f"**Operational impact:** A {abs(admissions_change_pct):.1%} {direction} in admissions demand shifts average "
            f"occupancy by {occupancy_change_points:+.1f} percentage points.{status_note}"
        )

    def _decision_narrative(self, risk_level_changed, confidence_delta, n_new_recommendations, scenario_result) -> str:
        risk_note = f" Overall risk level changes to **{scenario_result.risk_report.overall_level.value.upper()}**." if risk_level_changed else ""
        conf_direction = "increases" if confidence_delta > 0 else "decreases" if confidence_delta < 0 else "is unchanged"
        return (
            f"**Decision impact:** Decision Confidence {conf_direction} by {abs(confidence_delta):.1f} points.{risk_note} "
            f"{n_new_recommendations} additional recommendation(s) are triggered relative to baseline."
        )
