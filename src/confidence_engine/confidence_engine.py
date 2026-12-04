"""
Confidence Engine (Module 8).

Design rationale
-----------------
This is a different question from Phase 5's Trust Score, even though it
reuses several of the same inputs: Trust Score answers "should a human
trust this model in general," while Decision Confidence answers "how
confident should we be in *this specific decision cycle's* forecast and
recommendations right now" — it additionally folds in this run's own
forecast interval width (a per-forecast signal Trust Score doesn't see)
and is deliberately recomputed fresh each cycle rather than cached,
since interval width and drift can change run to run even when the
underlying model's general trustworthiness (Phase 5's Trust Score) has
not.

Six components, each sourced from a concrete already-available number,
combined via the same weighted-composite pattern used throughout this
project — never a fresh subjective judgment.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.decision_engine.configuration.decision_config import ConfidenceWeights
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class DecisionConfidenceReport:
    decision_confidence_score: float  # 0-100
    reliability_level: str
    component_scores: dict[str, float]
    narrative: str

    def to_dict(self) -> dict:
        return {
            "decision_confidence_score": round(self.decision_confidence_score, 2),
            "reliability_level": self.reliability_level,
            "component_scores": {k: round(v, 4) for k, v in self.component_scores.items()},
            "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = ["# Decision Confidence", "", f"**{self.decision_confidence_score:.1f} / 100** — {self.reliability_level}", "", "## Components", ""]
        lines += [f"- {k.replace('_', ' ').title()}: {v:.1%}" for k, v in self.component_scores.items()]
        lines += ["", self.narrative]
        return "\n".join(lines)


class ConfidenceEngine:
    """Computes a fresh, per-cycle Decision Confidence Score from forecast, trust, drift, and quality signals."""

    def __init__(self, weights: ConfidenceWeights):
        self.weights = weights

    def score(
        self, forecast_interval_width_ratio: float, trust_score: float, prediction_drift_severity: str,
        data_quality_score: float, explanation_ranking_stability: float,
    ) -> DecisionConfidenceReport:
        with StageTimer(logger, "confidence_engine"):
            forecast_confidence = max(0.0, 1.0 - min(1.0, forecast_interval_width_ratio))
            trust_component = trust_score / 100
            interval_width_component = max(0.0, 1.0 - min(1.0, forecast_interval_width_ratio))
            drift_component = {"none": 1.0, "moderate": 0.6, "significant": 0.2}.get(prediction_drift_severity, 0.5)
            data_quality_component = data_quality_score
            explainability_component = explanation_ranking_stability

            components = {
                "forecast_confidence": forecast_confidence, "trust_score": trust_component,
                "interval_width": interval_width_component, "drift": drift_component,
                "data_quality": data_quality_component, "explainability_stability": explainability_component,
            }
            weights = {
                "forecast_confidence": self.weights.forecast_confidence_weight, "trust_score": self.weights.trust_score_weight,
                "interval_width": self.weights.interval_width_weight, "drift": self.weights.drift_weight,
                "data_quality": self.weights.data_quality_weight, "explainability_stability": self.weights.explainability_stability_weight,
            }
            total_weight = sum(weights.values()) or 1.0
            composite = sum(components[k] * weights[k] for k in components) / total_weight
            score = composite * 100

            reliability = self._reliability_level(score)
            narrative = self._narrative(components, score, reliability)

            return DecisionConfidenceReport(decision_confidence_score=score, reliability_level=reliability, component_scores=components, narrative=narrative)

    def _reliability_level(self, score: float) -> str:
        if score >= 80:
            return "Highly reliable — recommendations can be acted on directly"
        if score >= self.weights.min_reliable_score:
            return "Reliable — recommendations are actionable with routine review"
        return "Low reliability — recommendations should be treated as advisory only, pending review"

    def _narrative(self, components: dict[str, float], score: float, reliability: str) -> str:
        weakest = min(components.items(), key=lambda kv: kv[1])
        return (
            f"Decision Confidence is {score:.1f}/100 ({reliability}). The weakest contributing factor is "
            f"{weakest[0].replace('_', ' ')} ({weakest[1]:.1%}) — improving this would raise confidence in "
            f"this decision cycle's recommendations the most."
        )
