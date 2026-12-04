"""
Recommendation Optimizer (Module 7).

Design rationale
-----------------
Scores every scenario (including baseline) via a weighted composite of
six named dimensions — risk, cost, confidence, capacity, feasibility,
policy compliance — the same transparent-composite pattern used
everywhere in this project, but here the composite drives an actual
ranking and selection decision (best / runner-up / rejected), not just a
descriptive report. This is the concrete difference between Module 4
(compare, stay neutral) and Module 7 (commit to a recommendation).

**Feasibility** and **policy compliance** are the two dimensions that
can make an otherwise-attractive scenario (low risk, low cost) rejected
outright: a scenario is feasibility-penalized if it implies a negative
staffing delta driving current staffing to zero or below (checked
structurally via the Resource Plan's own numbers) or exceeds its own
declared `budget_ceiling`; it is compliance-penalized per triggered
policy from the Policy Simulator. **Rejection is a hard floor, not just
a low rank**: any scenario scoring below `rejection_score_threshold` is
placed in `rejected` regardless of how it would rank relative to other
rejected scenarios, so "rejected" always means "failed an absolute bar,"
not merely "worse than something else."
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.digital_twin.configuration.digital_twin_config import OptimizationWeights
from src.digital_twin.cost_engine.cost_engine import CostBreakdown
from src.digital_twin.simulation_engine.simulation_engine import SimulationResult
from src.utils.exceptions import OptimizationRankingError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ScenarioScore:
    scenario_name: str
    composite_score: float
    component_scores: dict[str, float]
    status: str
    rationale: str

    def to_dict(self) -> dict:
        return {
            "scenario_name": self.scenario_name, "composite_score": round(self.composite_score, 4),
            "component_scores": {k: round(v, 4) for k, v in self.component_scores.items()},
            "status": self.status, "rationale": self.rationale,
        }


@dataclass
class OptimizationReport:
    best: ScenarioScore | None
    runners_up: list[ScenarioScore]
    rejected: list[ScenarioScore]

    def to_dict(self) -> dict:
        return {
            "best": self.best.to_dict() if self.best else None,
            "runners_up": [s.to_dict() for s in self.runners_up], "rejected": [s.to_dict() for s in self.rejected],
        }

    def to_markdown(self) -> str:
        lines = ["# Recommendation Optimizer", ""]
        if self.best:
            lines += [f"## Best Scenario: `{self.best.scenario_name}`", "", f"- Composite score: {self.best.composite_score:.3f}", f"- {self.best.rationale}", ""]
        else:
            lines += ["## No viable scenario found — all scenarios were rejected.", ""]
        lines += ["## Runner-up Scenarios", ""]
        lines += [f"- `{s.scenario_name}` (score={s.composite_score:.3f}): {s.rationale}" for s in self.runners_up] or ["None."]
        lines += ["", "## Rejected Scenarios", ""]
        lines += [f"- `{s.scenario_name}`: {s.rationale}" for s in self.rejected] or ["None."]
        return "\n".join(lines)


class RecommendationOptimizer:
    """Scores, ranks, and selects the optimal scenario from a set of simulated alternatives."""

    def __init__(self, weights: OptimizationWeights):
        self.weights = weights

    def optimize(self, results_and_costs: list[tuple[SimulationResult, CostBreakdown]]) -> OptimizationReport:
        with StageTimer(logger, "recommendation_optimizer") as timer:
            if not results_and_costs:
                raise OptimizationRankingError("No scenarios provided to optimize over")

            risk_scores = [r.risk_report.overall_score for r, _ in results_and_costs]
            costs = [c.total_cost for _, c in results_and_costs]
            worst_risk, worst_cost = max(risk_scores) or 1.0, max(costs) or 1.0

            scored = []
            for result, cost in results_and_costs:
                risk_component = 1.0 - (result.risk_report.overall_score / worst_risk) if worst_risk > 0 else 1.0
                cost_component = 1.0 - (cost.total_cost / worst_cost) if worst_cost > 0 else 1.0
                confidence_component = result.confidence_report.decision_confidence_score / 100
                capacity_component = result.capacity_report.capacity_health_score
                feasibility_component = self._feasibility(result, cost)
                compliance_component = self._compliance(result)

                components = {
                    "risk": risk_component, "cost": cost_component, "confidence": confidence_component,
                    "capacity": capacity_component, "feasibility": feasibility_component, "policy_compliance": compliance_component,
                }
                weights = {
                    "risk": self.weights.risk_weight, "cost": self.weights.cost_weight, "confidence": self.weights.confidence_weight,
                    "capacity": self.weights.capacity_weight, "feasibility": self.weights.feasibility_weight,
                    "policy_compliance": self.weights.policy_compliance_weight,
                }
                total_weight = sum(weights.values()) or 1.0
                composite = sum(components[k] * weights[k] for k in components) / total_weight

                scored.append((result.scenario.name, composite, components))

            scored.sort(key=lambda x: -x[1])

            best_score = None
            runners_up: list[ScenarioScore] = []
            rejected: list[ScenarioScore] = []
            for i, (name, composite, components) in enumerate(scored):
                if composite < self.weights.rejection_score_threshold:
                    rejected.append(ScenarioScore(
                        scenario_name=name, composite_score=composite, component_scores=components, status="rejected",
                        rationale=f"Composite score {composite:.3f} falls below the rejection threshold ({self.weights.rejection_score_threshold:.2f}); "
                                  f"weakest component: {min(components, key=components.get)}.",
                    ))
                elif best_score is None:
                    best_score = ScenarioScore(
                        scenario_name=name, composite_score=composite, component_scores=components, status="best",
                        rationale=f"Highest composite score ({composite:.3f}) among viable scenarios; "
                                  f"strongest component: {max(components, key=components.get)}.",
                    )
                else:
                    runners_up.append(ScenarioScore(
                        scenario_name=name, composite_score=composite, component_scores=components, status="runner_up",
                        rationale=f"Viable (score={composite:.3f}) but below the top-ranked scenario.",
                    ))

            timer.rows_processed = len(scored)
            return OptimizationReport(best=best_score, runners_up=runners_up, rejected=rejected)

    def _feasibility(self, result: SimulationResult, cost: CostBreakdown) -> float:
        penalties = 0.0
        if any(p.current_assumed_count <= 0 for p in result.resource_plan.projections):
            penalties += 0.5  # a staffing delta drove some resource count to zero or below
        if result.scenario.budget_ceiling is not None and cost.total_cost > result.scenario.budget_ceiling:
            penalties += 0.5
        return max(0.0, 1.0 - penalties)

    def _compliance(self, result: SimulationResult) -> float:
        n_triggered = sum(1 for p in result.policy_evaluations if p.triggered)
        if not result.policy_evaluations:
            return 1.0
        return max(0.0, 1.0 - n_triggered / len(result.policy_evaluations))
