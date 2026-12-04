"""
Risk Engine (Module 2).

Design rationale
-----------------
Six risk dimensions are computed independently, each from a concrete
already-available number (never a fresh subjective judgment), then
combined into a weighted composite — the same transparent-composite
pattern used throughout this project:

- **Capacity risk**: from Module 1's capacity health score (inverted).
- **Forecast risk**: from the forecast's confidence-interval width
  relative to its point value — a wide interval means more uncertainty
  about what will actually happen, which is itself a risk.
- **Operational risk**: from Phase 5's drift report (significant drift
  = the model's assumptions may no longer hold).
- **Prediction uncertainty**: distinct from forecast risk — this measures
  how much the point forecast itself has been swinging across recent
  walk-forward folds (Phase 4's prediction_stability_cv), i.e. historical
  volatility of accuracy, not this forecast's own interval width.
- **Staffing risk / resource risk**: from Module 3's resource planner
  output (projected shortfall against current assumed staffing ratios).

Every risk score is returned with its evidence dict intact — the
"every risk score must include evidence" requirement is enforced
structurally (the dataclass has no way to omit it), not left as a
documentation convention.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import numpy as np

from src.decision_engine.configuration.decision_config import RiskWeights
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class RiskDimension:
    name: str
    score: float  # 0-1
    level: RiskLevel
    evidence: dict

    def to_dict(self) -> dict:
        return {"name": self.name, "score": round(self.score, 4), "level": self.level.value, "evidence": self.evidence}


@dataclass
class RiskReport:
    overall_score: float
    overall_level: RiskLevel
    dimensions: list[RiskDimension]
    narrative: str

    def to_dict(self) -> dict:
        return {
            "overall_score": round(self.overall_score, 4), "overall_level": self.overall_level.value,
            "dimensions": [d.to_dict() for d in self.dimensions], "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = ["# Risk Assessment", "", f"**Overall Risk: {self.overall_level.value.upper()}** (score={self.overall_score:.2f})", "", self.narrative, "", "## Risk Dimensions", ""]
        for d in self.dimensions:
            lines.append(f"- **{d.name}**: {d.level.value} ({d.score:.2f}) — {d.evidence}")
        return "\n".join(lines)


class RiskEngine:
    """Computes six evidence-linked risk dimensions and a weighted composite risk level."""

    def __init__(self, weights: RiskWeights):
        self.weights = weights

    def assess(
        self, capacity_health_score: float, forecast_interval_width_ratio: float,
        drift_severity: str, prediction_stability_cv: float, staffing_shortfall_ratio: float,
        resource_shortfall_ratio: float,
    ) -> RiskReport:
        with StageTimer(logger, "risk_engine"):
            capacity_risk = self._dimension(
                "capacity_risk", 1.0 - capacity_health_score,
                {"capacity_health_score": round(capacity_health_score, 4)},
            )
            forecast_risk = self._dimension(
                "forecast_risk", min(1.0, forecast_interval_width_ratio),
                {"interval_width_ratio": round(forecast_interval_width_ratio, 4)},
            )
            operational_risk = self._dimension(
                "operational_risk", {"none": 0.1, "moderate": 0.5, "significant": 0.9}.get(drift_severity, 0.3),
                {"drift_severity": drift_severity},
            )
            staffing_risk = self._dimension(
                "staffing_risk", min(1.0, max(0.0, staffing_shortfall_ratio)),
                {"staffing_shortfall_ratio": round(staffing_shortfall_ratio, 4)},
            )
            resource_risk = self._dimension(
                "resource_risk", min(1.0, max(0.0, resource_shortfall_ratio)),
                {"resource_shortfall_ratio": round(resource_shortfall_ratio, 4)},
            )
            prediction_uncertainty = self._dimension(
                "prediction_uncertainty", min(1.0, prediction_stability_cv),
                {"prediction_stability_cv": round(prediction_stability_cv, 4)},
            )

            dims = [capacity_risk, forecast_risk, operational_risk, staffing_risk, resource_risk, prediction_uncertainty]
            weights = {
                "capacity_risk": self.weights.capacity_risk_weight, "forecast_risk": self.weights.forecast_risk_weight,
                "operational_risk": self.weights.operational_risk_weight, "staffing_risk": self.weights.staffing_risk_weight,
                "resource_risk": self.weights.resource_risk_weight, "prediction_uncertainty": 0.0,  # informational only, not double-counted in composite by default
            }
            total_weight = sum(weights.values()) or 1.0
            overall = sum(d.score * weights[d.name] for d in dims) / total_weight
            overall_level = self._level(overall)
            narrative = self._narrative(dims, overall_level)

            return RiskReport(overall_score=overall, overall_level=overall_level, dimensions=dims, narrative=narrative)

    def _dimension(self, name: str, score: float, evidence: dict) -> RiskDimension:
        score = float(max(0.0, min(1.0, score)))
        return RiskDimension(name=name, score=score, level=self._level(score), evidence=evidence)

    def _level(self, score: float) -> RiskLevel:
        if score >= self.weights.high_threshold:
            return RiskLevel.CRITICAL
        if score >= self.weights.moderate_threshold:
            return RiskLevel.HIGH
        if score >= self.weights.low_threshold:
            return RiskLevel.MODERATE
        return RiskLevel.LOW

    def _narrative(self, dims: list[RiskDimension], overall_level: RiskLevel) -> str:
        worst = max(dims, key=lambda d: d.score)
        return (
            f"Overall risk is {overall_level.value.upper()}, driven most by {worst.name} "
            f"({worst.level.value}, score={worst.score:.2f}). Evidence: {worst.evidence}."
        )
