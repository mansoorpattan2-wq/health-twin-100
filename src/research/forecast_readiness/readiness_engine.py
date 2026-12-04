"""
Forecast Readiness Engine (Module 10).

Design rationale
-----------------
This is the synthesis layer: every other lab produces a *diagnostic*;
this engine converts those diagnostics into a *decision-relevant score*
across eight named dimensions, each independently inspectable — the same
"weighted, named, transparent composite" pattern used for Phase 1's Data
Quality Score and Phase 2's Feature Quality Score, applied here to the
specific question "should we proceed to modeling, and with what
confidence?"

Every dimension score is computed from a concrete, already-computed
diagnostic (not a fresh independent calculation), so the readiness score
can never say something the underlying labs didn't already establish —
this keeps the score auditable back to its source diagnostics rather than
being a black box on top of them.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from src.research.configuration.research_config import ReadinessWeights
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ForecastReadinessReport:
    overall_score: float
    confidence: str
    dimension_scores: dict[str, float]
    improvement_recommendations: list[str]

    def to_dict(self) -> dict:
        return {
            "overall_score": round(self.overall_score, 4),
            "confidence": self.confidence,
            "dimension_scores": {k: round(v, 4) for k, v in self.dimension_scores.items()},
            "improvement_recommendations": self.improvement_recommendations,
        }

    def to_markdown(self) -> str:
        lines = [
            "# Forecast Readiness Report",
            "",
            f"**Overall Readiness Score: {self.overall_score:.1%}**",
            f"**Confidence:** {self.confidence}",
            "",
            "## Dimension Scores",
            "",
        ]
        for dim, score in self.dimension_scores.items():
            lines.append(f"- {dim.replace('_', ' ').title()}: {score:.1%}")
        lines += ["", "## Improvement Recommendations", ""]
        lines += [f"- {r}" for r in self.improvement_recommendations] if self.improvement_recommendations else ["None — dataset is forecast-ready as-is."]
        return "\n".join(lines)


class ForecastReadinessEngine:
    """Synthesizes every lab's output into a transparent, weighted forecast-readiness score."""

    def __init__(self, weights: ReadinessWeights):
        self.weights = weights

    def score(
        self,
        dataset_health_score: float,
        historical_coverage_days: int,
        trend_strengths: list[float],
        seasonality_strengths: list[float],
        stationarity_flags: list[bool],
        missing_value_summary: dict[str, float],
        feature_count: int,
        anomaly_rate: float,
    ) -> ForecastReadinessReport:
        with StageTimer(logger, "forecast_readiness_engine"):
            dimension_scores = {
                "data_quality": dataset_health_score,
                "historical_depth": min(1.0, historical_coverage_days / 365),
                "trend_clarity": float(np.mean(trend_strengths)) if trend_strengths else 0.5,
                "seasonality_strength": float(np.mean(seasonality_strengths)) if seasonality_strengths else 0.5,
                "stationarity": float(np.mean(stationarity_flags)) if stationarity_flags else 0.5,
                "missingness": 1.0 - (float(np.mean(list(missing_value_summary.values()))) if missing_value_summary else 0.0),
                "feature_richness": min(1.0, feature_count / 100),
                "operational_stability": max(0.0, 1.0 - anomaly_rate * 5),  # 20% anomaly rate floors this at 0
            }

            weights = {
                "data_quality": self.weights.data_quality_weight,
                "historical_depth": self.weights.historical_depth_weight,
                "trend_clarity": self.weights.trend_clarity_weight,
                "seasonality_strength": self.weights.seasonality_strength_weight,
                "stationarity": self.weights.stationarity_weight,
                "missingness": self.weights.missingness_weight,
                "feature_richness": self.weights.feature_richness_weight,
                "operational_stability": self.weights.operational_stability_weight,
            }
            total_weight = sum(weights.values()) or 1.0
            overall = sum(dimension_scores[d] * weights[d] for d in dimension_scores) / total_weight

            confidence = self._confidence(dimension_scores, historical_coverage_days)
            recommendations = self._recommendations(dimension_scores, overall)

            return ForecastReadinessReport(
                overall_score=overall, confidence=confidence,
                dimension_scores=dimension_scores, improvement_recommendations=recommendations,
            )

    def _confidence(self, dimension_scores: dict[str, float], historical_coverage_days: int) -> str:
        if historical_coverage_days < 90:
            return "low — under 90 days of history limits how much any dimension score can be trusted"
        variance = float(np.var(list(dimension_scores.values())))
        if variance > 0.08:
            return "moderate — dimension scores disagree substantially, indicating uneven readiness"
        return "high — dimension scores are broadly consistent with adequate historical depth"

    def _recommendations(self, dimension_scores: dict[str, float], overall: float) -> list[str]:
        recs = []
        if dimension_scores["data_quality"] < 0.8:
            recs.append("Address data quality issues flagged in Phase 1 before trusting downstream diagnostics.")
        if dimension_scores["historical_depth"] < 0.5:
            recs.append("Accumulate more historical data — under a year of history limits confidence in seasonality/trend estimates.")
        if dimension_scores["stationarity"] < 0.5:
            recs.append("Apply the transformation recommended by the Stationarity Lab before using models that assume stationarity.")
        if dimension_scores["missingness"] < 0.85:
            recs.append("Investigate the source of missing values; confirm the Phase 1 imputation strategy is appropriate.")
        if dimension_scores["feature_richness"] < 0.3:
            recs.append("Consider generating additional Phase 2 features if forecast accuracy proves insufficient with the current set.")
        if dimension_scores["operational_stability"] < 0.7:
            recs.append("Review anomalies flagged by the Anomaly Lab — high anomaly rates reduce trust in trend/seasonality estimates.")
        if overall < self.weights.min_acceptable_score:
            recs.append(
                f"Overall readiness {overall:.1%} is below the configured minimum "
                f"({self.weights.min_acceptable_score:.1%}) — address the above before proceeding to Phase 4 model benchmarking."
            )
        return recs
