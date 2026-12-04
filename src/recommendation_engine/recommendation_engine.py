"""
Recommendation Engine (Module 5).

Design rationale
-----------------
Converts the outputs of every upstream engine — Capacity, Risk, Resource
Planning, and triggered Scenarios — into concrete actions via an explicit
mapping table, not a learned policy. Each recommendation is required to
carry all five fields the brief specifies (reason, evidence, confidence,
expected operational impact, priority-relevant severity) as dataclass
fields, not optional documentation — a recommendation missing any of
these cannot be constructed, which is what "no black-box recommendations"
means operationalized as a type constraint rather than a promise.

Recommendations are generated once per triggered condition (a capacity
stress recommendation, a resource shortage recommendation, etc.) and
deliberately **not** deduplicated into one mega-recommendation, mirroring
the Early Warning Engine's same design choice — an operations manager
needs to see and act on each distinct condition, and the Priority Engine
(Module 6) is what ranks multiple simultaneous recommendations, not this
module.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from src.risk_engine.risk_engine import RiskLevel, RiskReport
from src.scenario_rules.scenario_rule_engine import TriggeredScenario
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


class ActionCategory(str, Enum):
    INCREASE_STAFFING = "increase_staffing"
    EXPAND_CAPACITY = "expand_capacity"
    PREPARE_OVERFLOW = "prepare_overflow_plan"
    MONITOR_CLOSELY = "monitor_closely"
    DELAY_EXPANSION = "delay_expansion"
    MAINTAIN_OPERATIONS = "maintain_current_operations"
    REVIEW_MODEL = "review_model"


@dataclass
class Recommendation:
    action: ActionCategory
    reason: str
    evidence: dict
    confidence: float  # 0-1, from the triggering signal's own confidence, not re-derived
    expected_impact: str
    severity: RiskLevel

    def to_dict(self) -> dict:
        return {
            "action": self.action.value, "reason": self.reason, "evidence": self.evidence,
            "confidence": round(self.confidence, 4), "expected_impact": self.expected_impact,
            "severity": self.severity.value,
        }

    def to_markdown(self) -> str:
        return (
            f"### {self.action.value.replace('_', ' ').title()} — severity: {self.severity.value}\n\n"
            f"- **Reason:** {self.reason}\n- **Evidence:** {self.evidence}\n"
            f"- **Confidence:** {self.confidence:.0%}\n- **Expected impact:** {self.expected_impact}\n"
        )


class RecommendationEngine:
    """Maps capacity, risk, resource, and scenario signals to concrete, evidence-linked recommendations."""

    def generate(
        self, risk_report: RiskReport, capacity_status: str, resource_max_shortfall_ratio: float,
        triggered_scenarios: list[TriggeredScenario], trust_score: float,
    ) -> list[Recommendation]:
        with StageTimer(logger, "recommendation_engine") as timer:
            recommendations: list[Recommendation] = []

            if capacity_status in ("stress", "critical"):
                recommendations.append(self._capacity_recommendation(capacity_status, risk_report))

            if resource_max_shortfall_ratio > 0.10:
                recommendations.append(self._staffing_recommendation(resource_max_shortfall_ratio, trust_score))

            scenario_names = {s.scenario_name for s in triggered_scenarios}
            if "unexpected_surge" in scenario_names:
                recommendations.append(self._surge_recommendation(triggered_scenarios, trust_score))
            if "reduced_capacity" in scenario_names:
                recommendations.append(self._overflow_recommendation(triggered_scenarios, trust_score))
            if "admissions_decrease" in scenario_names and capacity_status == "normal":
                recommendations.append(self._delay_expansion_recommendation(triggered_scenarios, trust_score))

            if risk_report.overall_level in (RiskLevel.HIGH, RiskLevel.CRITICAL):
                recommendations.append(self._review_model_recommendation(risk_report, trust_score))
            else:
                # Even when the overall composite is moderate/low, a single CRITICAL dimension
                # (e.g. significant drift) must not be averaged away and silently miss triggering a
                # review — this is exactly the situation the Policy Engine's drift_review_policy
                # flags independently, and the two must not disagree.
                critical_dims = [d for d in risk_report.dimensions if d.level == RiskLevel.CRITICAL]
                if critical_dims:
                    recommendations.append(self._critical_dimension_recommendation(critical_dims, risk_report, trust_score))

            if not recommendations:
                recommendations.append(self._maintain_recommendation(risk_report, trust_score))

            timer.rows_processed = len(recommendations)
            return recommendations

    def _capacity_recommendation(self, status: str, risk_report: RiskReport) -> Recommendation:
        action = ActionCategory.EXPAND_CAPACITY if status == "critical" else ActionCategory.INCREASE_STAFFING
        severity = RiskLevel.CRITICAL if status == "critical" else RiskLevel.HIGH
        return Recommendation(
            action=action, reason=f"Capacity status is {status}, indicating occupancy at or near operational limits.",
            evidence={"capacity_status": status, "overall_risk": risk_report.overall_level.value},
            confidence=0.85, expected_impact="Reduces near-term risk of exceeding safe operating capacity.", severity=severity,
        )

    def _staffing_recommendation(self, shortfall_ratio: float, trust_score: float) -> Recommendation:
        return Recommendation(
            action=ActionCategory.INCREASE_STAFFING,
            reason=f"Resource planning projects a {shortfall_ratio:.1%} shortfall against current staffing assumptions.",
            evidence={"max_shortfall_ratio": round(shortfall_ratio, 4)},
            confidence=min(0.9, trust_score / 100), expected_impact="Aligns staffing with projected patient load, reducing burnout and care-quality risk.",
            severity=RiskLevel.HIGH if shortfall_ratio > 0.20 else RiskLevel.MODERATE,
        )

    def _surge_recommendation(self, scenarios: list[TriggeredScenario], trust_score: float) -> Recommendation:
        evidence = next(s.evidence for s in scenarios if s.scenario_name == "unexpected_surge")
        return Recommendation(
            action=ActionCategory.PREPARE_OVERFLOW, reason="An unexpected admissions surge is forecast.",
            evidence=evidence, confidence=min(0.85, trust_score / 100),
            expected_impact="Prepares the facility to absorb a surge without exceeding safe capacity.", severity=RiskLevel.HIGH,
        )

    def _overflow_recommendation(self, scenarios: list[TriggeredScenario], trust_score: float) -> Recommendation:
        evidence = next(s.evidence for s in scenarios if s.scenario_name == "reduced_capacity")
        return Recommendation(
            action=ActionCategory.PREPARE_OVERFLOW, reason="Capacity buffer has fallen below a safe operating margin.",
            evidence=evidence, confidence=min(0.85, trust_score / 100),
            expected_impact="Provides a pre-planned response if buffer is exhausted.", severity=RiskLevel.MODERATE,
        )

    def _delay_expansion_recommendation(self, scenarios: list[TriggeredScenario], trust_score: float) -> Recommendation:
        evidence = next(s.evidence for s in scenarios if s.scenario_name == "admissions_decrease")
        return Recommendation(
            action=ActionCategory.DELAY_EXPANSION, reason="Admissions are trending down and capacity is currently normal.",
            evidence=evidence, confidence=min(0.75, trust_score / 100),
            expected_impact="Avoids unnecessary capital/staffing commitment while demand is soft.", severity=RiskLevel.LOW,
        )

    def _review_model_recommendation(self, risk_report: RiskReport, trust_score: float) -> Recommendation:
        return Recommendation(
            action=ActionCategory.REVIEW_MODEL, reason=f"Overall risk is {risk_report.overall_level.value}, driven by {risk_report.narrative}",
            evidence={"overall_score": round(risk_report.overall_score, 4)}, confidence=min(0.7, trust_score / 100),
            expected_impact="Ensures decisions are not made on a degraded or drifting model without review.", severity=risk_report.overall_level,
        )

    def _critical_dimension_recommendation(self, critical_dims, risk_report: RiskReport, trust_score: float) -> Recommendation:
        names = ", ".join(d.name for d in critical_dims)
        return Recommendation(
            action=ActionCategory.REVIEW_MODEL,
            reason=f"{names} rated CRITICAL even though overall composite risk is {risk_report.overall_level.value} — "
                   f"an individually critical dimension should not be averaged away by other low-risk dimensions.",
            evidence={d.name: d.evidence for d in critical_dims}, confidence=min(0.7, trust_score / 100),
            expected_impact="Ensures a critical individual risk factor (e.g. significant drift) is not silently masked by an otherwise-moderate overall score.",
            severity=RiskLevel.CRITICAL,
        )

    def _maintain_recommendation(self, risk_report: RiskReport, trust_score: float) -> Recommendation:
        return Recommendation(
            action=ActionCategory.MAINTAIN_OPERATIONS, reason="No elevated risk, capacity stress, or resource shortfall detected.",
            evidence={"overall_risk": risk_report.overall_level.value}, confidence=min(0.9, trust_score / 100),
            expected_impact="No operational change needed at this time; continue routine monitoring.", severity=RiskLevel.LOW,
        )
