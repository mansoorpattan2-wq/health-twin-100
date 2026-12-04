"""
Drift & Stability Lab (Module 6).

Design rationale
-----------------
Four distinct drift questions are answered separately, since each has a
different operational implication:

- **Feature drift**: has the distribution of an input feature shifted
  between the early and late halves of history? Measured via Population
  Stability Index (PSI), the standard industry metric for this exact
  question (used by, e.g., credit-risk monitoring) — PSI < 0.10 is
  conventionally "no significant shift," 0.10-0.25 "moderate," > 0.25
  "significant," which this module uses directly as its thresholds.
- **Prediction drift**: has the *output* distribution shifted, independent
  of whether any single input feature moved much — a model can shift its
  predictions through the combination of many small feature drifts.
- **Importance drift**: has *which* features matter changed between the
  early and late halves — computed by comparing Module 1's SHAP ranking
  on each half via Spearman correlation, reusing `compute_ranking_stability`
  rather than re-deriving a separate comparison method.
- **Concept drift indicator**: is the relationship between inputs and the
  *true* target changing, approximated here via the trend in residual
  magnitude over time (reusing Phase 4's Reliability Center pattern) —
  rising residuals over time despite stable feature distributions is the
  classic concept-drift signature (the mapping itself has changed, not
  just the inputs).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.explainability.feature_importance.importance_calculators import compute_ranking_stability
from src.utils.exceptions import DriftAnalysisError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class FeatureDriftResult:
    feature: str
    psi: float
    severity: str  # none | moderate | significant


@dataclass
class DriftReport:
    model_name: str
    feature_drift: list[FeatureDriftResult]
    prediction_drift_psi: float
    prediction_drift_severity: str
    importance_drift_correlation: float  # Spearman correlation of importance rankings, early vs late
    concept_drift_indicator: str
    narrative: str

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "feature_drift": [{"feature": f.feature, "psi": round(f.psi, 4), "severity": f.severity} for f in self.feature_drift],
            "prediction_drift_psi": round(self.prediction_drift_psi, 4),
            "prediction_drift_severity": self.prediction_drift_severity,
            "importance_drift_correlation": round(self.importance_drift_correlation, 4),
            "concept_drift_indicator": self.concept_drift_indicator,
            "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = [
            f"### Drift & Stability — `{self.model_name}`", "",
            f"- **Prediction drift:** PSI={self.prediction_drift_psi:.4f} ({self.prediction_drift_severity})",
            f"- **Importance ranking drift:** correlation={self.importance_drift_correlation:.3f} "
            f"(1.0=no drift, 0=fully reshuffled)",
            f"- **Concept drift indicator:** {self.concept_drift_indicator}", "",
            "**Features with the most distributional drift:**", "",
        ]
        worst = sorted(self.feature_drift, key=lambda f: -f.psi)[:8]
        lines += [f"- `{f.feature}`: PSI={f.psi:.4f} ({f.severity})" for f in worst]
        lines += ["", self.narrative, ""]
        return "\n".join(lines)


class DriftLab:
    """Computes feature, prediction, importance, and concept drift indicators between early and late history."""

    def __init__(self, early_window_fraction: float = 0.5, psi_warning_threshold: float = 0.10, psi_critical_threshold: float = 0.25):
        self.early_window_fraction = early_window_fraction
        self.psi_warning = psi_warning_threshold
        self.psi_critical = psi_critical_threshold

    def analyze(
        self, model_name: str, fitted_estimator, X: pd.DataFrame,
        shap_ranking_early: list[str] | None, shap_ranking_late: list[str] | None,
        fold_maes: list[float] | None = None,
    ) -> DriftReport:
        with StageTimer(logger, "drift_lab", extra={"model": model_name}) as timer:
            if len(X) < 20:
                raise DriftAnalysisError(f"Insufficient rows ({len(X)}) for reliable drift analysis")

            split = int(len(X) * self.early_window_fraction)
            early, late = X.iloc[:split], X.iloc[split:]

            feature_drift = [self._psi_for_feature(col, early[col], late[col]) for col in X.columns]

            predictions_early = fitted_estimator.predict(early.values)
            predictions_late = fitted_estimator.predict(late.values)
            prediction_psi = self._psi(predictions_early, predictions_late)
            prediction_severity = self._severity(prediction_psi)

            importance_drift_corr = (
                compute_ranking_stability([shap_ranking_early, shap_ranking_late])
                if shap_ranking_early and shap_ranking_late else 1.0
            )

            concept_drift_indicator = self._concept_drift(fold_maes)

            narrative = self._narrative(feature_drift, prediction_severity, importance_drift_corr, concept_drift_indicator)
            timer.rows_processed = len(X)

            return DriftReport(
                model_name=model_name, feature_drift=feature_drift,
                prediction_drift_psi=prediction_psi, prediction_drift_severity=prediction_severity,
                importance_drift_correlation=importance_drift_corr, concept_drift_indicator=concept_drift_indicator,
                narrative=narrative,
            )

    def _psi(self, early: np.ndarray, late: np.ndarray, n_bins: int = 10) -> float:
        combined = np.concatenate([early, late])
        if np.all(combined == combined[0]):
            return 0.0
        bin_edges = np.quantile(combined, np.linspace(0, 1, n_bins + 1))
        bin_edges = np.unique(bin_edges)
        if len(bin_edges) < 2:
            return 0.0

        early_counts, _ = np.histogram(early, bins=bin_edges)
        late_counts, _ = np.histogram(late, bins=bin_edges)
        early_pct = np.where(early_counts == 0, 1e-4, early_counts / max(1, early_counts.sum()))
        late_pct = np.where(late_counts == 0, 1e-4, late_counts / max(1, late_counts.sum()))

        psi = np.sum((late_pct - early_pct) * np.log(late_pct / early_pct))
        return float(psi)

    def _psi_for_feature(self, feature: str, early: pd.Series, late: pd.Series) -> FeatureDriftResult:
        psi = self._psi(early.dropna().values, late.dropna().values)
        return FeatureDriftResult(feature=feature, psi=psi, severity=self._severity(psi))

    def _severity(self, psi: float) -> str:
        if psi >= self.psi_critical:
            return "significant"
        if psi >= self.psi_warning:
            return "moderate"
        return "none"

    def _concept_drift(self, fold_maes: list[float] | None) -> str:
        if not fold_maes or len(fold_maes) < 3:
            return "insufficient fold history to assess concept drift"
        x = np.arange(len(fold_maes))
        slope = float(np.polyfit(x, fold_maes, deg=1)[0])
        relative_slope = slope / (np.mean(fold_maes) + 1e-9)
        if relative_slope > 0.05:
            return "possible concept drift — error has been trending upward across recent validation folds"
        if relative_slope < -0.05:
            return "no concept drift indicated — error has been trending downward (improving) across folds"
        return "no concept drift indicated — error has been stable across folds"

    def _narrative(self, feature_drift, prediction_severity, importance_drift_corr, concept_drift_indicator) -> str:
        n_significant = sum(1 for f in feature_drift if f.severity == "significant")
        n_moderate = sum(1 for f in feature_drift if f.severity == "moderate")
        return (
            f"{n_significant} feature(s) show significant distributional drift and {n_moderate} show moderate drift "
            f"between early and late history. Prediction output drift is {prediction_severity}. "
            f"Feature importance rankings are "
            f"{'stable' if importance_drift_corr > 0.7 else 'moderately stable' if importance_drift_corr > 0.4 else 'unstable'} "
            f"over time (correlation={importance_drift_corr:.2f}). {concept_drift_indicator.capitalize()}."
        )
