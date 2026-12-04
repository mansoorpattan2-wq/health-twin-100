"""
Sensitivity Lab (Module 4).

Design rationale
-----------------
Perturbation experiments answer a different question than SHAP: SHAP
explains "why did the model produce this specific output given these
specific inputs," while sensitivity analysis asks "how much would the
output change if an input were different" — the latter is what tells an
operations manager whether the forecast is robust to small data errors
or measurement noise (a data-quality question) versus fragile and
threshold-driven (an operational-risk question).

For each top feature, this module perturbs its value by configured
percentage fractions (holding all other features fixed at their observed
row values) and records the resulting prediction change — a **local**
sensitivity curve around the actual data, not a global one over the
feature's full historical range, since the latter would include
combinations of feature values the model never saw in training and could
produce misleading extrapolation-driven "sensitivity."

**Threshold behavior** is detected by scanning the sensitivity curve for
a discontinuity — a sudden jump in prediction change between two
adjacent perturbation levels — which flags a feature where small changes
can trigger disproportionate forecast swings (relevant to Module 7's
Trust Engine and Module 8's Responsible AI checks).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.utils.exceptions import SensitivityAnalysisError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class SensitivityCurve:
    feature: str
    perturbation_fractions: list[float]
    predictions: list[float]
    baseline_prediction: float
    max_absolute_change: float
    threshold_detected: bool

    def to_dict(self) -> dict:
        return {
            "feature": self.feature,
            "perturbation_fractions": self.perturbation_fractions,
            "predictions": [round(p, 4) for p in self.predictions],
            "baseline_prediction": round(self.baseline_prediction, 4),
            "max_absolute_change": round(self.max_absolute_change, 4),
            "threshold_detected": self.threshold_detected,
        }


@dataclass
class SensitivityReport:
    model_name: str
    row_index: int
    curves: list[SensitivityCurve]
    most_sensitive_feature: str | None
    robustness_score: float  # 0-1, higher = more robust (less sensitive) overall
    narrative: str

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name, "row_index": self.row_index,
            "curves": [c.to_dict() for c in self.curves],
            "most_sensitive_feature": self.most_sensitive_feature,
            "robustness_score": round(self.robustness_score, 4),
            "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = [
            f"### Sensitivity Analysis — `{self.model_name}` (row {self.row_index})", "",
            f"- **Most sensitive feature:** `{self.most_sensitive_feature}`",
            f"- **Robustness score:** {self.robustness_score:.3f} (0=fragile, 1=robust)", "",
            self.narrative, "",
        ]
        return "\n".join(lines)


class SensitivityLab:
    """Runs controlled perturbation experiments on a single fitted model at a single row."""

    def __init__(self, perturbation_fractions: list[float], n_curve_points: int = 15):
        self.perturbation_fractions = perturbation_fractions
        self.n_curve_points = n_curve_points

    def analyze(
        self, model_name: str, fitted_estimator, X: pd.DataFrame, row_index: int, top_features: list[str],
    ) -> SensitivityReport:
        with StageTimer(logger, "sensitivity_lab", extra={"model": model_name}) as timer:
            if row_index >= len(X):
                raise SensitivityAnalysisError(f"Row index {row_index} out of range for feature matrix of length {len(X)}")

            base_row = X.iloc[[row_index]].copy()
            baseline_prediction = float(fitted_estimator.predict(base_row.values)[0])

            curves = []
            for feature in top_features:
                if feature not in X.columns:
                    continue
                curve = self._perturb_feature(fitted_estimator, base_row, feature, baseline_prediction)
                curves.append(curve)

            if not curves:
                raise SensitivityAnalysisError("No sensitivity curves could be computed — no valid features provided")

            most_sensitive = max(curves, key=lambda c: c.max_absolute_change).feature
            avg_relative_change = np.mean([
                c.max_absolute_change / (abs(baseline_prediction) + 1e-6) for c in curves
            ])
            robustness_score = float(max(0.0, 1.0 - avg_relative_change))
            narrative = self._narrative(curves, most_sensitive, robustness_score)

            timer.rows_processed = len(curves)
            return SensitivityReport(
                model_name=model_name, row_index=row_index, curves=curves,
                most_sensitive_feature=most_sensitive, robustness_score=robustness_score, narrative=narrative,
            )

    def _perturb_feature(self, fitted_estimator, base_row: pd.DataFrame, feature: str, baseline_prediction: float) -> SensitivityCurve:
        original_value = base_row[feature].values[0]
        predictions = []
        for fraction in self.perturbation_fractions:
            perturbed_row = base_row.copy()
            perturbed_value = original_value * (1 + fraction) if original_value != 0 else fraction
            perturbed_row[feature] = perturbed_value
            prediction = float(fitted_estimator.predict(perturbed_row.values)[0])
            predictions.append(prediction)

        max_change = float(max(abs(p - baseline_prediction) for p in predictions)) if predictions else 0.0
        threshold_detected = self._detect_threshold(self.perturbation_fractions, predictions)

        return SensitivityCurve(
            feature=feature, perturbation_fractions=self.perturbation_fractions, predictions=predictions,
            baseline_prediction=baseline_prediction, max_absolute_change=max_change, threshold_detected=threshold_detected,
        )

    def _detect_threshold(self, fractions: list[float], predictions: list[float]) -> bool:
        if len(predictions) < 3:
            return False
        diffs = np.abs(np.diff(predictions))
        if diffs.mean() == 0:
            return False
        # a discontinuity: one step-to-step change is much larger than the typical step size
        return bool(diffs.max() > 3 * (diffs.mean() + 1e-9))

    def _narrative(self, curves: list[SensitivityCurve], most_sensitive: str, robustness_score: float) -> str:
        threshold_features = [c.feature for c in curves if c.threshold_detected]
        threshold_note = (
            f" Threshold-like behavior was detected for {', '.join(f'`{f}`' for f in threshold_features)} — "
            f"small changes near a specific value produce a disproportionate forecast swing, worth flagging "
            f"operationally." if threshold_features else " No threshold-like discontinuities were detected."
        )
        robustness_desc = "robust" if robustness_score > 0.7 else "moderately sensitive" if robustness_score > 0.4 else "fragile"
        return (
            f"This forecast is most sensitive to `{most_sensitive}` among the features tested. "
            f"Overall the forecast is {robustness_desc} to the perturbation magnitudes tested "
            f"(robustness={robustness_score:.2f}).{threshold_note}"
        )
