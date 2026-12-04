"""
Priority Engine (Module 6).

Design rationale
-----------------
Prioritization is a weighted composite of five named dimensions — risk,
urgency, confidence, business impact, operational cost — the same
transparent-composite pattern used everywhere in this project, applied
here to rank multiple simultaneous recommendations against each other.
Operational cost is deliberately *subtracted* rather than added: an
expensive action competing against a cheap action of similar risk/impact
should rank lower, all else equal, which is what "cost-aware" prioritization
concretely means here rather than an abstract principle.

Urgency is derived from how soon the triggering evidence's date falls
(if the recommendation's evidence includes a date) — a stress day 2 days
out is more urgent than an identical stress day 25 days out, even at the
same severity, which the raw severity level alone cannot express.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum

from src.decision_engine.configuration.decision_config import PriorityWeights
from src.recommendation_engine.recommendation_engine import Recommendation
from src.risk_engine.risk_engine import RiskLevel
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)

_SEVERITY_SCORE = {RiskLevel.LOW: 0.2, RiskLevel.MODERATE: 0.45, RiskLevel.HIGH: 0.7, RiskLevel.CRITICAL: 0.95}
_ACTION_COST = {  # relative operational cost, 0=cheap (e.g. "monitor"), 1=expensive (e.g. "expand capacity")
    "monitor_closely": 0.05, "maintain_current_operations": 0.0, "delay_expansion": 0.0,
    "review_model": 0.1, "increase_staffing": 0.5, "prepare_overflow_plan": 0.4, "expand_capacity": 0.9,
}


class CriticalityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


@dataclass
class PrioritizedRecommendation:
    recommendation: Recommendation
    priority_score: float  # 0-100
    criticality: CriticalityLevel
    execution_timeline: str

    def to_dict(self) -> dict:
        return {
            "recommendation": self.recommendation.to_dict(), "priority_score": round(self.priority_score, 2),
            "criticality": self.criticality.value, "execution_timeline": self.execution_timeline,
        }


class PriorityEngine:
    """Scores and ranks recommendations by a weighted composite of risk, urgency, confidence, impact, and cost."""

    def __init__(self, weights: PriorityWeights):
        self.weights = weights

    def prioritize(self, recommendations: list[Recommendation], reference_date: str) -> list[PrioritizedRecommendation]:
        with StageTimer(logger, "priority_engine") as timer:
            prioritized = [self._score(rec, reference_date) for rec in recommendations]
            prioritized.sort(key=lambda p: -p.priority_score)
            timer.rows_processed = len(prioritized)
            return prioritized

    def _score(self, rec: Recommendation, reference_date: str) -> PrioritizedRecommendation:
        risk_score = _SEVERITY_SCORE[rec.severity]
        urgency_score = self._urgency(rec, reference_date)
        confidence_score = rec.confidence
        impact_score = self._impact_score(rec)
        cost_score = _ACTION_COST.get(rec.action.value, 0.3)

        weights = {
            "risk": self.weights.risk_weight, "urgency": self.weights.urgency_weight,
            "confidence": self.weights.confidence_weight, "impact": self.weights.business_impact_weight,
            "cost": self.weights.operational_cost_weight,
        }
        total_weight = sum(weights.values()) or 1.0
        # cost subtracts from the composite (higher cost -> lower priority), everything else adds
        composite = (
            risk_score * weights["risk"] + urgency_score * weights["urgency"] +
            confidence_score * weights["confidence"] + impact_score * weights["impact"] -
            cost_score * weights["cost"]
        ) / total_weight
        priority_score = max(0.0, min(1.0, composite)) * 100

        criticality = self._criticality(priority_score, rec.severity)
        timeline = self._timeline(criticality)

        return PrioritizedRecommendation(recommendation=rec, priority_score=priority_score, criticality=criticality, execution_timeline=timeline)

    def _urgency(self, rec: Recommendation, reference_date: str) -> float:
        evidence_dates = [v for v in rec.evidence.values() if isinstance(v, str) and self._looks_like_date(v)]
        if not evidence_dates:
            return _SEVERITY_SCORE[rec.severity]  # fall back to severity-implied urgency when no date evidence exists
        try:
            ref = datetime.strptime(reference_date, "%Y-%m-%d").date()
            nearest = min(datetime.strptime(d, "%Y-%m-%d").date() for d in evidence_dates)
            days_out = max(0, (nearest - ref).days)
        except ValueError:
            return _SEVERITY_SCORE[rec.severity]
        return max(0.0, min(1.0, 1.0 - days_out / 30))  # linearly decays to 0 urgency by 30 days out

    def _looks_like_date(self, value: str) -> bool:
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def _impact_score(self, rec: Recommendation) -> float:
        high_impact_actions = {"expand_capacity", "increase_staffing", "prepare_overflow_plan", "review_model"}
        return 0.8 if rec.action.value in high_impact_actions else 0.3

    def _criticality(self, priority_score: float, severity: RiskLevel) -> CriticalityLevel:
        if priority_score >= 80 or severity == RiskLevel.CRITICAL:
            return CriticalityLevel.URGENT
        if priority_score >= 60:
            return CriticalityLevel.HIGH
        if priority_score >= 35:
            return CriticalityLevel.MEDIUM
        return CriticalityLevel.LOW

    def _timeline(self, criticality: CriticalityLevel) -> str:
        return {
            CriticalityLevel.URGENT: "Immediate (within 24-48 hours)",
            CriticalityLevel.HIGH: "This week",
            CriticalityLevel.MEDIUM: "Within 2 weeks",
            CriticalityLevel.LOW: "Routine planning cycle",
        }[criticality]
