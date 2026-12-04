"""
Feature Quality Score (Engine 9).

Design rationale
-----------------
Mirrors the Phase 1 Data Quality Engine's design (a weighted composite of
named, individually-inspectable dimensions) applied to the *feature set*
rather than the raw dataset:

- Completeness: fraction of non-null values across engineered features
  (naturally lower than raw-data completeness near the start of the
  series, since lag/rolling windows need warm-up — this is expected, not
  a defect, and the report says so).
- Stability: inverse of how many features triggered a variance/near-
  constant warning in the Feature Validation Report — an unstable
  feature set is one where many engineered columns carry little signal.
- Redundancy: inverse of how many high-correlation pairs were flagged —
  a feature set with many near-duplicate columns scores lower here.
- Business interpretability: a rule-based estimate, not a learned score
  — features with a populated business_meaning and a bounded, named
  formula in the registry are considered interpretable; a bare/opaque
  definition would not be. This is intentionally conservative and
  documented as an estimate, not a certified metric.
- Forecast utility: a rule-based *proxy*, using each feature's absolute
  correlation with the configured target as a stand-in for likely
  usefulness — explicitly not a substitute for real model-based
  importance (which only Phase 4's trained models can provide).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from src.feature_engineering.base.base_generator import FeatureDefinition
from src.feature_engineering.fe_config import QualityScoreWeights
from src.feature_engineering.validators.feature_validator import FeatureValidationReport
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class FeatureQualityReport:
    overall_score: float
    subscores: dict[str, float]
    improvement_suggestions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "overall_score": round(self.overall_score, 4),
            "subscores": {k: round(v, 4) for k, v in self.subscores.items()},
            "improvement_suggestions": self.improvement_suggestions,
        }

    def to_markdown(self) -> str:
        lines = [
            "# Feature Quality Report",
            "",
            f"**Overall Feature Quality Score: {self.overall_score:.1%}**",
            "",
            "## Subscores",
            "",
        ]
        for dim, score in self.subscores.items():
            lines.append(f"- {dim.replace('_', ' ').capitalize()}: {score:.1%}")
        lines += ["", "## Improvement Suggestions", ""]
        lines += [f"- {s}" for s in self.improvement_suggestions] if self.improvement_suggestions else ["None."]
        return "\n".join(lines)


class FeatureQualityScorer:
    def __init__(self, weights: QualityScoreWeights):
        self.weights = weights

    def score(
        self,
        df: pd.DataFrame,
        feature_columns: list[str],
        definitions: list[FeatureDefinition],
        validation_report: FeatureValidationReport,
        target_column: str | None = None,
    ) -> FeatureQualityReport:
        with StageTimer(logger, "feature_quality_scoring") as timer:
            completeness = self._completeness(df, feature_columns)
            stability = self._stability(feature_columns, validation_report)
            redundancy = self._redundancy(feature_columns, validation_report)
            interpretability = self._interpretability(definitions)
            forecast_utility = self._forecast_utility(df, feature_columns, target_column)

            subscores = {
                "completeness": completeness,
                "stability": stability,
                "redundancy": redundancy,
                "interpretability": interpretability,
                "forecast_utility": forecast_utility,
            }
            weights = {
                "completeness": self.weights.completeness_weight,
                "stability": self.weights.stability_weight,
                "redundancy": self.weights.redundancy_weight,
                "interpretability": self.weights.interpretability_weight,
                "forecast_utility": self.weights.forecast_utility_weight,
            }
            total_weight = sum(weights.values()) or 1.0
            overall = sum(subscores[d] * weights[d] for d in subscores) / total_weight

            suggestions = self._suggestions(subscores)
            timer.rows_processed = len(df)

            if overall < self.weights.min_acceptable_score:
                logger.warning(
                    f"feature quality score {overall:.2%} below minimum {self.weights.min_acceptable_score:.2%}",
                    extra={"stage": "feature_quality_scoring"},
                )

            return FeatureQualityReport(overall_score=overall, subscores=subscores, improvement_suggestions=suggestions)

    def _completeness(self, df: pd.DataFrame, cols: list[str]) -> float:
        if not cols:
            return 0.0
        return float(1.0 - df[cols].isna().mean().mean())

    def _stability(self, cols: list[str], report: FeatureValidationReport) -> float:
        unstable_rules = {"constant_feature", "near_constant_feature", "variance_threshold"}
        n_flagged = len({i.feature for i in report.issues if i.rule in unstable_rules})
        if not cols:
            return 0.0
        return max(0.0, 1.0 - n_flagged / len(cols))

    def _redundancy(self, cols: list[str], report: FeatureValidationReport) -> float:
        redundancy_rules = {"duplicate_feature", "high_correlation"}
        n_flagged = len({i.feature for i in report.issues if i.rule in redundancy_rules})
        if not cols:
            return 0.0
        return max(0.0, 1.0 - n_flagged / len(cols))

    def _interpretability(self, definitions: list[FeatureDefinition]) -> float:
        if not definitions:
            return 0.0
        scored = sum(
            1 for d in definitions if d.business_meaning and d.formula and d.description
        )
        return scored / len(definitions)

    def _forecast_utility(
        self, df: pd.DataFrame, cols: list[str], target_column: str | None
    ) -> float:
        if not target_column or target_column not in df.columns or not cols:
            return 0.5  # neutral score when no target is available to estimate against
        numeric_cols = [c for c in cols if pd.api.types.is_numeric_dtype(df[c])]
        if not numeric_cols:
            return 0.0
        correlations = df[numeric_cols].corrwith(df[target_column]).abs()
        # A rule-based proxy: average absolute correlation with target, capped at 1.0.
        # This is NOT a substitute for model-based importance (see module docstring).
        return float(min(1.0, correlations.mean())) if not correlations.empty else 0.0

    def _suggestions(self, subscores: dict[str, float]) -> list[str]:
        suggestions = []
        if subscores["completeness"] < 0.85:
            suggestions.append(
                "Completeness is low — confirm this reflects expected lag/rolling warm-up periods "
                "rather than a generation bug; consider trimming warm-up rows before training"
            )
        if subscores["stability"] < 0.85:
            suggestions.append("Remove or revisit features flagged as constant/near-constant in the validation report")
        if subscores["redundancy"] < 0.85:
            suggestions.append("Apply the correlation_filter selection strategy to drop redundant features")
        if subscores["interpretability"] < 0.85:
            suggestions.append("Ensure every registered feature has a populated business_meaning and formula")
        if subscores["forecast_utility"] < 0.4:
            suggestions.append(
                "Forecast utility proxy is low — this is a rule-based estimate only; "
                "confirm with model-based importance once Phase 4 benchmarking is available"
            )
        return suggestions
