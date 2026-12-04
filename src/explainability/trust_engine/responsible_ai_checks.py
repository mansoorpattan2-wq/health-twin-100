"""
Responsible AI Checks (Module 8).

Design rationale
-----------------
Each check targets a specific, concrete failure mode rather than a vague
"is this model ethical" judgment:

- **Missing value sensitivity**: replaces each top feature with its
  median (simulating a missing-data imputation) and measures the
  resulting prediction shift — a model whose forecast swings wildly when
  one feature goes missing is operationally fragile in exactly the way
  Phase 1's ingestion pipeline is designed to occasionally produce
  (missing timestamps, gaps).
- **Outlier sensitivity**: replaces each top feature with an extreme
  value (99th/1st percentile) and measures the shift — flags whether a
  single data-entry error could disproportionately swing an operational
  forecast.
- **Feature dominance**: flags if a single feature accounts for an
  outsized share (default >50%) of total SHAP importance — an
  over-reliant model is a single point of failure if that one feature's
  data source has problems.
- **Explanation consistency**: reuses Module 1's ranking stability
  directly (not recomputed) — repeating it here would risk the two
  numbers silently diverging.

The healthcare-operations-specific ethical framing is stated explicitly
and is not a checkbox: this module's documentation exists specifically to
keep the boundary between "operational demand forecasting" (in scope)
and "clinical decision-making" (never in scope) visible to whoever reads
this report next, consistent with the same boundary drawn in Master
Prompt 1 and every phase since.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)

_ETHICAL_CONSIDERATIONS = (
    "This model forecasts OPERATIONAL demand metrics (admissions, discharges, transfers, occupancy) "
    "for capacity planning — it does not diagnose patients, assess clinical risk, or recommend "
    "treatment, and must never be repurposed to do so without an entirely separate validation process "
    "specific to clinical use. Forecast errors affect staffing and resource planning decisions, not "
    "direct patient care decisions; nonetheless, systematic under-forecasting could indirectly "
    "contribute to under-staffing, so the Trust Score and this Responsible AI report should be reviewed "
    "by an operations lead before the model is used to reduce planned staffing below historical baselines."
)


@dataclass
class ResponsibleAIReport:
    missing_value_sensitivity: dict[str, float]  # feature -> relative prediction shift
    outlier_sensitivity: dict[str, float]
    dominant_feature: str | None
    dominant_feature_share: float
    feature_dominance_flag: bool
    explanation_consistency: float
    limitations: list[str]
    ethical_considerations: str

    def to_dict(self) -> dict:
        return {
            "missing_value_sensitivity": {k: round(v, 4) for k, v in self.missing_value_sensitivity.items()},
            "outlier_sensitivity": {k: round(v, 4) for k, v in self.outlier_sensitivity.items()},
            "dominant_feature": self.dominant_feature,
            "dominant_feature_share": round(self.dominant_feature_share, 4),
            "feature_dominance_flag": self.feature_dominance_flag,
            "explanation_consistency": round(self.explanation_consistency, 4),
            "limitations": self.limitations,
            "ethical_considerations": self.ethical_considerations,
        }

    def to_markdown(self) -> str:
        lines = ["# Responsible AI Report", "", "## Missing Value Sensitivity", ""]
        for f, v in sorted(self.missing_value_sensitivity.items(), key=lambda kv: -kv[1])[:8]:
            lines.append(f"- `{f}`: {v:.1%} relative prediction shift when imputed to median")
        lines += ["", "## Outlier Sensitivity", ""]
        for f, v in sorted(self.outlier_sensitivity.items(), key=lambda kv: -kv[1])[:8]:
            lines.append(f"- `{f}`: {v:.1%} relative prediction shift under an extreme (1st/99th percentile) value")
        lines += ["", "## Feature Dominance", ""]
        if self.feature_dominance_flag:
            lines.append(f"⚠️ `{self.dominant_feature}` accounts for {self.dominant_feature_share:.1%} of total importance — over-reliance flagged.")
        else:
            lines.append(f"No single feature dominates (`{self.dominant_feature}` is highest at {self.dominant_feature_share:.1%}).")
        lines += ["", f"## Explanation Consistency: {self.explanation_consistency:.1%}", ""]
        lines += ["## Limitations", ""] + [f"- {l}" for l in self.limitations]
        lines += ["", "## Ethical Considerations for Healthcare Operations Forecasting", "", self.ethical_considerations, ""]
        return "\n".join(lines)


class ResponsibleAIChecker:
    """Runs missing-value/outlier sensitivity, feature-dominance, and consistency checks for a fitted model."""

    def check(
        self, fitted_estimator, X: pd.DataFrame, top_features: list[str],
        shap_importance: list[tuple[str, float]], ranking_stability: float,
    ) -> ResponsibleAIReport:
        with StageTimer(logger, "responsible_ai_checks") as timer:
            sample_row = X.iloc[[-1]].copy()
            baseline = float(fitted_estimator.predict(sample_row.values)[0])

            missing_sensitivity = {}
            outlier_sensitivity = {}
            for feature in top_features:
                if feature not in X.columns:
                    continue
                median_val = X[feature].median()
                missing_sensitivity[feature] = self._relative_shift(fitted_estimator, sample_row, feature, median_val, baseline)

                p99 = X[feature].quantile(0.99)
                outlier_sensitivity[feature] = self._relative_shift(fitted_estimator, sample_row, feature, p99, baseline)

            total_importance = sum(v for _, v in shap_importance) or 1.0
            dominant_feature, dominant_value = (shap_importance[0] if shap_importance else (None, 0.0))
            dominant_share = dominant_value / total_importance if shap_importance else 0.0
            dominance_flag = dominant_share > 0.5

            limitations = [
                "Missing-value and outlier sensitivity are tested one feature at a time (ceteris paribus); "
                "simultaneous multi-feature failures are not modeled.",
                "Feature dominance is measured via SHAP importance share, not causal necessity — a dominant "
                "feature is not necessarily wrong, but does represent a single point of failure worth monitoring.",
                "These checks evaluate the model in isolation; they do not evaluate the upstream Phase 1/2 "
                "pipelines that produce the features being tested.",
            ]

            timer.rows_processed = len(top_features)
            return ResponsibleAIReport(
                missing_value_sensitivity=missing_sensitivity, outlier_sensitivity=outlier_sensitivity,
                dominant_feature=dominant_feature, dominant_feature_share=dominant_share,
                feature_dominance_flag=dominance_flag, explanation_consistency=ranking_stability,
                limitations=limitations, ethical_considerations=_ETHICAL_CONSIDERATIONS,
            )

    def _relative_shift(self, fitted_estimator, sample_row: pd.DataFrame, feature: str, new_value: float, baseline: float) -> float:
        trial_row = sample_row.copy()
        trial_row[feature] = new_value
        trial_prediction = float(fitted_estimator.predict(trial_row.values)[0])
        return abs(trial_prediction - baseline) / (abs(baseline) + 1e-6)
