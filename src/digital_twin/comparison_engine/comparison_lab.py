"""
Multi-Scenario Comparison Lab (Module 4).

Design rationale
-----------------
Supports an arbitrary number of scenarios (not hardcoded to two or
three) by operating on a list of already-computed `(SimulationResult,
CostBreakdown)` pairs and producing one row per scenario in a ranking
table — the same tabular-comparison pattern used for Phase 4's model
leaderboard, applied here to operational scenarios instead of models.
Each ranking dimension (forecast, risk, capacity, confidence, cost,
resources, priority) is reported as its own column rather than collapsed
into a single score, so a reader can sort/re-derive their own preferred
ranking; the Recommendation Optimizer (Module 7) is what commits to a
single weighted ranking and a final recommendation — this module stays
descriptive.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.digital_twin.cost_engine.cost_engine import CostBreakdown
from src.digital_twin.simulation_engine.simulation_engine import SimulationResult
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ComparisonRow:
    scenario_name: str
    avg_admissions_forecast: float
    avg_occupancy_forecast: float
    capacity_status: str
    capacity_health_score: float
    risk_level: str
    risk_score: float
    confidence_score: float
    total_cost: float
    max_resource_shortfall_ratio: float
    n_recommendations: int
    n_alerts: int

    def to_dict(self) -> dict:
        return {
            "scenario_name": self.scenario_name, "avg_admissions_forecast": round(self.avg_admissions_forecast, 2),
            "avg_occupancy_forecast": round(self.avg_occupancy_forecast, 4), "capacity_status": self.capacity_status,
            "capacity_health_score": round(self.capacity_health_score, 4), "risk_level": self.risk_level,
            "risk_score": round(self.risk_score, 4), "confidence_score": round(self.confidence_score, 2),
            "total_cost": round(self.total_cost, 2), "max_resource_shortfall_ratio": round(self.max_resource_shortfall_ratio, 4),
            "n_recommendations": self.n_recommendations, "n_alerts": self.n_alerts,
        }


@dataclass
class ComparisonTable:
    rows: list[ComparisonRow]

    def to_dict(self) -> dict:
        return {"rows": [r.to_dict() for r in self.rows]}

    def to_markdown(self) -> str:
        header = "| Scenario | Admissions | Occupancy | Capacity | Risk | Confidence | Cost/day | Shortfall | Recs | Alerts |"
        sep = "|---|---|---|---|---|---|---|---|---|---|"
        lines = [header, sep]
        for r in self.rows:
            lines.append(
                f"| {r.scenario_name} | {r.avg_admissions_forecast:.1f} | {r.avg_occupancy_forecast:.1%} | "
                f"{r.capacity_status} | {r.risk_level} | {r.confidence_score:.0f} | ${r.total_cost:,.0f} | "
                f"{r.max_resource_shortfall_ratio:+.1%} | {r.n_recommendations} | {r.n_alerts} |"
            )
        return "\n".join(lines)

    def ranked_by(self, field_name: str, ascending: bool = True) -> list[ComparisonRow]:
        return sorted(self.rows, key=lambda r: getattr(r, field_name), reverse=not ascending)


class ScenarioComparisonLab:
    """Builds a multi-scenario comparison table from any number of simulation + cost result pairs."""

    def compare(self, results_and_costs: list[tuple[SimulationResult, CostBreakdown]]) -> ComparisonTable:
        with StageTimer(logger, "scenario_comparison_lab") as timer:
            rows = [self._row(result, cost) for result, cost in results_and_costs]
            timer.rows_processed = len(rows)
            return ComparisonTable(rows=rows)

    def _row(self, result: SimulationResult, cost: CostBreakdown) -> ComparisonRow:
        return ComparisonRow(
            scenario_name=result.scenario.name,
            avg_admissions_forecast=sum(result.admissions_forecast.point_forecast) / len(result.admissions_forecast.point_forecast),
            avg_occupancy_forecast=sum(result.occupancy_forecast.point_forecast) / len(result.occupancy_forecast.point_forecast),
            capacity_status=result.capacity_report.capacity_status, capacity_health_score=result.capacity_report.capacity_health_score,
            risk_level=result.risk_report.overall_level.value, risk_score=result.risk_report.overall_score,
            confidence_score=result.confidence_report.decision_confidence_score, total_cost=cost.total_cost,
            max_resource_shortfall_ratio=result.resource_plan.max_shortfall_ratio,
            n_recommendations=len(result.prioritized_recommendations), n_alerts=len(result.alerts),
        )
