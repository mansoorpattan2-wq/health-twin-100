"""
Trust Engine (Module 7).

Design rationale
-----------------
Mirrors the weighted, named-dimension composite pattern used for every
score in this project (Phase 1 Data Quality, Phase 2 Feature Quality,
Phase 3 Forecast Readiness, Phase 4 Champion Selection) — applied here to
the question "should a human trust this specific model's explanations
and forecasts?" Every dimension is sourced from a concrete, already-
computed number from an earlier phase or an earlier module in this
phase, never a fresh subjective judgment:

- **Model stability**: from Phase 4's `prediction_stability_cv` (lower
  variance across walk-forward folds = more stable).
- **Explanation consistency**: from this phase's Module 1 ranking
  stability (bootstrap SHAP ranking correlation).
- **Prediction confidence**: from Phase 4's Reliability Center residual
  spread (tighter residuals = higher confidence).
- **Data quality**: from Phase 1's Data Quality Score for the source dataset.
- **Forecast readiness**: from Phase 3's Forecast Readiness Score.

The 0-100 scale (rather than 0-1) is a deliberate presentation choice —
non-technical stakeholders reading a "Trust Score: 72/100" intuitively
understand it the way a credit score or a test grade is understood,
without needing to interpret a raw composite of five weighted 0-1 terms.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.explainability.configuration.explainability_config import TrustScoreWeights
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class TrustReport:
    trust_score: float  # 0-100
    confidence_level: str
    component_scores: dict[str, float]  # each 0-1, before weighting
    warnings: list[str]
    recommendations: list[str]

    def to_dict(self) -> dict:
        return {
            "trust_score": round(self.trust_score, 2),
            "confidence_level": self.confidence_level,
            "component_scores": {k: round(v, 4) for k, v in self.component_scores.items()},
            "warnings": self.warnings,
            "recommendations": self.recommendations,
        }

    def to_markdown(self) -> str:
        lines = [
            "# Trust Score", "",
            f"**{self.trust_score:.1f} / 100** — {self.confidence_level}", "",
            "## Component Scores", "",
        ]
        for k, v in self.component_scores.items():
            lines.append(f"- {k.replace('_', ' ').title()}: {v:.1%}")
        lines += ["", "## Warnings", ""]
        lines += [f"- {w}" for w in self.warnings] if self.warnings else ["None."]
        lines += ["", "## Recommendations", ""]
        lines += [f"- {r}" for r in self.recommendations] if self.recommendations else ["None."]
        return "\n".join(lines)


class TrustEngine:
    """Computes a transparent, traceable 0-100 Trust Score from five weighted, sourced dimensions."""

    def __init__(self, weights: TrustScoreWeights):
        self.weights = weights

    def score(
        self, model_stability_cv: float, explanation_consistency: float,
        prediction_confidence: float, data_quality_score: float, forecast_readiness_score: float,
    ) -> TrustReport:
        with StageTimer(logger, "trust_engine"):
            model_stability = max(0.0, 1.0 - min(1.0, model_stability_cv))  # lower CV = higher stability
            component_scores = {
                "model_stability": model_stability,
                "explanation_consistency": explanation_consistency,
                "prediction_confidence": prediction_confidence,
                "data_quality": data_quality_score,
                "forecast_readiness": forecast_readiness_score,
            }
            weights = {
                "model_stability": self.weights.model_stability_weight,
                "explanation_consistency": self.weights.explanation_consistency_weight,
                "prediction_confidence": self.weights.prediction_confidence_weight,
                "data_quality": self.weights.data_quality_weight,
                "forecast_readiness": self.weights.forecast_readiness_weight,
            }
            total_weight = sum(weights.values()) or 1.0
            composite = sum(component_scores[k] * weights[k] for k in component_scores) / total_weight
            trust_score = composite * 100

            confidence_level = self._confidence_level(trust_score)
            warnings, recommendations = self._warnings_and_recommendations(component_scores, trust_score)

            return TrustReport(
                trust_score=trust_score, confidence_level=confidence_level,
                component_scores=component_scores, warnings=warnings, recommendations=recommendations,
            )

    def _confidence_level(self, trust_score: float) -> str:
        if trust_score >= 80:
            return "High confidence"
        if trust_score >= self.weights.min_acceptable_score:
            return "Moderate confidence"
        return "Low confidence — review before relying on this model's forecasts"

    def _warnings_and_recommendations(self, component_scores: dict[str, float], trust_score: float) -> tuple[list[str], list[str]]:
        warnings, recommendations = [], []
        if component_scores["model_stability"] < 0.6:
            warnings.append("Model accuracy varies substantially across walk-forward folds.")
            recommendations.append("Investigate why accuracy is inconsistent across time periods before full deployment reliance.")
        if component_scores["explanation_consistency"] < 0.5:
            warnings.append("Feature importance rankings are not stable across bootstrap resamples.")
            recommendations.append("Treat the 'top drivers' narrative as provisional; gather more data before trusting it fully.")
        if component_scores["prediction_confidence"] < 0.5:
            warnings.append("Prediction residuals show wide or poorly calibrated spread.")
            recommendations.append("Widen operational safety margins around this model's point forecasts.")
        if component_scores["data_quality"] < 0.75:
            warnings.append("Underlying data quality score is below a comfortable threshold.")
            recommendations.append("Address Phase 1 data quality issues before increasing reliance on this model.")
        if component_scores["forecast_readiness"] < 0.65:
            warnings.append("Phase 3's Forecast Readiness Score flags dataset-level concerns (short history, weak seasonality, etc.).")
            recommendations.append("Revisit Phase 3's improvement recommendations.")
        if trust_score < self.weights.min_acceptable_score:
            recommendations.append(
                f"Overall Trust Score ({trust_score:.1f}) is below the configured minimum "
                f"({self.weights.min_acceptable_score:.1f}) — do not treat this model's output as decision-ready without human review."
            )
        return warnings, recommendations
