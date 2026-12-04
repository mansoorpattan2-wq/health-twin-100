"""
Counterfactual Engine (Module 5).

Design rationale
-----------------
Generates "what would need to change" explanations via a greedy,
bounded search rather than a formal optimization solver (e.g., DiCE-style
gradient methods) — a deliberate simplicity choice consistent with this
project's MVP-scope philosophy: the tree-based models in this suite are
non-differentiable in the way gradient-based counterfactual search
requires, and a greedy search over SHAP-ranked features is transparent
and auditable (every step is explainable: "we tried increasing the
top-ranked feature first").

**Realism is enforced structurally**: every candidate feature value is
clipped to the observed historical [min, max] range for that feature
(no counterfactual proposes a value the real world never produced), and
the search prefers changing the fewest features first
(`max_features_to_change`, checked in ranked order) — this is the
"minimal, realistic" requirement from the brief, operationalized as two
concrete constraints rather than a vague aspiration.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.utils.exceptions import CounterfactualGenerationError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class CounterfactualResult:
    row_index: int
    target_relative_change: float
    original_prediction: float
    target_prediction: float
    achieved_prediction: float | None
    feature_changes: list[tuple[str, float, float]]  # (feature, original_value, new_value)
    found: bool
    narrative: str

    def to_dict(self) -> dict:
        return {
            "row_index": self.row_index, "target_relative_change": self.target_relative_change,
            "original_prediction": round(self.original_prediction, 4),
            "target_prediction": round(self.target_prediction, 4),
            "achieved_prediction": round(self.achieved_prediction, 4) if self.achieved_prediction is not None else None,
            "feature_changes": [
                {"feature": f, "original_value": round(o, 4), "new_value": round(n, 4)} for f, o, n in self.feature_changes
            ],
            "found": self.found, "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = [
            f"### Counterfactual — row {self.row_index}, target change {self.target_relative_change:+.0%}", "",
            f"- Original prediction: {self.original_prediction:.3f}",
            f"- Target prediction: {self.target_prediction:.3f}",
            f"- Achieved prediction: {self.achieved_prediction:.3f}" if self.achieved_prediction is not None else "- Not found within search bounds",
            "", "**Changes required:**", "",
        ]
        lines += [f"- `{f}`: {o:.3f} → {n:.3f}" for f, o, n in self.feature_changes] or ["  None needed."]
        lines += ["", self.narrative, ""]
        return "\n".join(lines)


class CounterfactualEngine:
    """Greedy, realism-bounded search for minimal feature changes that shift a prediction by a target amount."""

    def __init__(self, max_features_to_change: int = 3, max_search_steps: int = 50):
        self.max_features_to_change = max_features_to_change
        self.max_search_steps = max_search_steps

    def generate(
        self, fitted_estimator, X: pd.DataFrame, row_index: int, ranked_features: list[str], target_relative_change: float,
    ) -> CounterfactualResult:
        with StageTimer(logger, "counterfactual_engine") as timer:
            if row_index >= len(X):
                raise CounterfactualGenerationError(f"Row index {row_index} out of range")

            original_row = X.iloc[[row_index]].copy()
            original_prediction = float(fitted_estimator.predict(original_row.values)[0])
            target_prediction = original_prediction * (1 + target_relative_change)

            feature_bounds = {f: (X[f].min(), X[f].max()) for f in ranked_features if f in X.columns}

            working_row = original_row.copy()
            feature_changes: list[tuple[str, float, float]] = []
            achieved_prediction = original_prediction
            steps_used = 0

            for feature in ranked_features[: self.max_features_to_change]:
                if feature not in feature_bounds:
                    continue
                lo, hi = feature_bounds[feature]
                original_value = working_row[feature].values[0]

                best_value, best_prediction = original_value, achieved_prediction
                for candidate in np.linspace(lo, hi, num=min(self.max_search_steps, 20)):
                    steps_used += 1
                    trial_row = working_row.copy()
                    trial_row[feature] = candidate
                    trial_prediction = float(fitted_estimator.predict(trial_row.values)[0])
                    if abs(trial_prediction - target_prediction) < abs(best_prediction - target_prediction):
                        best_value, best_prediction = candidate, trial_prediction

                if best_value != original_value:
                    working_row[feature] = best_value
                    feature_changes.append((feature, float(original_value), float(best_value)))
                    achieved_prediction = best_prediction

                if abs(achieved_prediction - target_prediction) / (abs(target_prediction) + 1e-6) < 0.05:
                    break  # close enough to the target — stop changing more features than necessary

            found = abs(achieved_prediction - target_prediction) / (abs(target_prediction) + 1e-6) < 0.15
            narrative = self._narrative(found, feature_changes, target_relative_change, achieved_prediction, target_prediction)

            timer.rows_processed = steps_used
            return CounterfactualResult(
                row_index=row_index, target_relative_change=target_relative_change,
                original_prediction=original_prediction, target_prediction=target_prediction,
                achieved_prediction=achieved_prediction, feature_changes=feature_changes,
                found=found, narrative=narrative,
            )

    def _narrative(self, found: bool, feature_changes, target_relative_change, achieved_prediction, target_prediction) -> str:
        if not feature_changes:
            return "No feature change within the searched, historically-observed range moved the prediction meaningfully."
        direction = "decrease" if target_relative_change < 0 else "increase"
        change_desc = "; ".join(f"`{f}` from {o:.2f} to {n:.2f}" for f, o, n in feature_changes)
        outcome = (
            f"achieving a prediction of {achieved_prediction:.2f}, close to the {target_prediction:.2f} target"
            if found else
            f"only reaching {achieved_prediction:.2f} against a {target_prediction:.2f} target — the requested "
            f"{direction} may not be achievable via these features alone within their historically observed range"
        )
        return f"Changing {change_desc} moves the forecast toward a {abs(target_relative_change):.0%} {direction}, {outcome}."
