"""Unit tests for Recommendation, Priority, Confidence, and Policy Engines."""

from __future__ import annotations

from src.confidence_engine.confidence_engine import ConfidenceEngine
from src.decision_engine.configuration.decision_config import ConfidenceWeights, PriorityWeights
from src.policy_engine.policy_engine import PolicyContext, PolicyEngine, PolicyThresholds
from src.priority_engine.priority_engine import CriticalityLevel, PriorityEngine
from src.recommendation_engine.recommendation_engine import ActionCategory, RecommendationEngine
from src.risk_engine.risk_engine import RiskDimension, RiskLevel, RiskReport


def _make_risk_report(overall_level: RiskLevel, overall_score: float = 0.5, critical_dims: list[str] | None = None) -> RiskReport:
    critical_dims = critical_dims or []
    dims = [
        RiskDimension(name=n, score=0.9 if n in critical_dims else 0.2, level=RiskLevel.CRITICAL if n in critical_dims else RiskLevel.LOW, evidence={"x": 1})
        for n in ["capacity_risk", "forecast_risk", "operational_risk", "staffing_risk", "resource_risk", "prediction_uncertainty"]
    ]
    return RiskReport(overall_score=overall_score, overall_level=overall_level, dimensions=dims, narrative="test narrative")


def test_recommendation_engine_maintains_operations_when_all_clear():
    engine = RecommendationEngine()
    risk_report = _make_risk_report(RiskLevel.LOW, 0.1)
    recs = engine.generate(risk_report, "normal", 0.0, [], 90.0)
    assert len(recs) == 1
    assert recs[0].action == ActionCategory.MAINTAIN_OPERATIONS


def test_recommendation_engine_critical_dimension_not_masked_by_moderate_overall():
    """Regression test for the real bug found during Phase 6 validation: a single CRITICAL
    dimension (e.g. drift) was being averaged away by other low-risk dimensions, producing a
    'maintain operations' recommendation that contradicted the Policy Engine's own drift trigger."""
    engine = RecommendationEngine()
    risk_report = _make_risk_report(RiskLevel.MODERATE, 0.27, critical_dims=["operational_risk"])
    recs = engine.generate(risk_report, "normal", 0.0, [], 80.0)
    actions = {r.action for r in recs}
    assert ActionCategory.REVIEW_MODEL in actions


def test_recommendation_engine_capacity_stress_triggers_recommendation():
    engine = RecommendationEngine()
    risk_report = _make_risk_report(RiskLevel.MODERATE, 0.4)
    recs = engine.generate(risk_report, "critical", 0.0, [], 80.0)
    actions = {r.action for r in recs}
    assert ActionCategory.EXPAND_CAPACITY in actions


def test_priority_engine_ranks_urgent_above_low():
    engine = PriorityEngine(PriorityWeights())
    from src.recommendation_engine.recommendation_engine import Recommendation
    high = Recommendation(ActionCategory.EXPAND_CAPACITY, "urgent reason", {}, 0.9, "high impact", RiskLevel.CRITICAL)
    low = Recommendation(ActionCategory.MAINTAIN_OPERATIONS, "routine", {}, 0.9, "low impact", RiskLevel.LOW)
    prioritized = engine.prioritize([low, high], reference_date="2026-01-01")
    assert prioritized[0].recommendation.severity == RiskLevel.CRITICAL
    assert prioritized[0].criticality == CriticalityLevel.URGENT


def test_priority_engine_urgency_decays_with_distant_date():
    engine = PriorityEngine(PriorityWeights())
    from src.recommendation_engine.recommendation_engine import Recommendation
    near = Recommendation(ActionCategory.INCREASE_STAFFING, "r", {"date": "2026-01-03"}, 0.8, "impact", RiskLevel.HIGH)
    far = Recommendation(ActionCategory.INCREASE_STAFFING, "r", {"date": "2026-02-15"}, 0.8, "impact", RiskLevel.HIGH)
    near_urgency = engine._urgency(near, "2026-01-01")
    far_urgency = engine._urgency(far, "2026-01-01")
    assert near_urgency > far_urgency


def test_confidence_engine_high_inputs_yield_high_confidence():
    engine = ConfidenceEngine(ConfidenceWeights())
    report = engine.score(0.05, 90.0, "none", 0.95, 0.9)
    assert report.decision_confidence_score > 80


def test_confidence_engine_low_inputs_yield_low_confidence():
    engine = ConfidenceEngine(ConfidenceWeights())
    report = engine.score(0.9, 30.0, "significant", 0.4, 0.2)
    assert report.decision_confidence_score < 60


def test_policy_engine_drift_policy_triggers_on_significant_drift():
    engine = PolicyEngine(PolicyThresholds())
    context = PolicyContext(capacity_utilization=0.5, decision_confidence_score=80.0, prediction_drift_severity="significant", staffing_shortfall_ratio=0.0)
    evaluations = engine.evaluate(context)
    drift_eval = next(e for e in evaluations if e.policy_name == "drift_review_policy")
    assert drift_eval.triggered


def test_policy_engine_no_triggers_when_all_normal():
    engine = PolicyEngine(PolicyThresholds())
    context = PolicyContext(capacity_utilization=0.5, decision_confidence_score=90.0, prediction_drift_severity="none", staffing_shortfall_ratio=0.0)
    evaluations = engine.evaluate(context)
    assert all(not e.triggered for e in evaluations)
