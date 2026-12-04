"""Policy Simulator (Module 8) - aggregates per-scenario policy evaluations (already computed by Phase 6's PolicyEngine inside the Simulation Engine) into a cross-scenario compliance report."""
from __future__ import annotations
from dataclasses import dataclass
from src.digital_twin.simulation_engine.simulation_engine import SimulationResult
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class PolicyComplianceRow:
    scenario_name: str
    n_triggered: int
    n_total: int
    triggered_names: list[str]

    def to_dict(self) -> dict:
        return {"scenario_name": self.scenario_name, "n_triggered": self.n_triggered, "n_total": self.n_total, "triggered_names": self.triggered_names}


@dataclass
class PolicyComplianceReport:
    rows: list[PolicyComplianceRow]

    def to_dict(self) -> dict:
        return {"rows": [r.to_dict() for r in self.rows]}

    def to_markdown(self) -> str:
        lines = ["# Policy Compliance Across Scenarios", ""]
        for r in self.rows:
            status = "COMPLIANT" if r.n_triggered == 0 else f"{r.n_triggered}/{r.n_total} POLICIES TRIGGERED"
            lines.append(f"- `{r.scenario_name}`: {status}" + (f" — {', '.join(r.triggered_names)}" if r.triggered_names else ""))
        return "\n".join(lines)


class PolicySimulator:
    def simulate(self, results: list[SimulationResult]) -> PolicyComplianceReport:
        rows = [
            PolicyComplianceRow(
                scenario_name=r.scenario.name, n_triggered=sum(1 for p in r.policy_evaluations if p.triggered),
                n_total=len(r.policy_evaluations), triggered_names=[p.policy_name for p in r.policy_evaluations if p.triggered],
            )
            for r in results
        ]
        return PolicyComplianceReport(rows=rows)
