"""
Feature Interaction Lab (Module 3).

Design rationale
-----------------
Placed alongside `global_explainer.py` rather than in its own top-level
package: interaction values are a global, dataset-wide structural
property of the model (like SHAP importance), computed once and reused,
not a per-prediction artifact like Module 2's local explanations.

SHAP interaction values are O(n_features^2) per row, which is
computationally prohibitive for Phase 2's full ~180-feature set —
`InteractionSettings.top_k_for_interactions` caps the analysis to the
top-K globally important features (from Module 1's output) and
`max_samples_for_interactions` caps the row count, a documented,
deliberate scope reduction rather than a silent slowdown. Only
tree-based models are supported: `shap.TreeExplainer.shap_interaction_values`
is exact for trees; no equivalent exists for linear models (whose
"interactions" would need to be explicitly engineered as product terms,
which is a feature-engineering decision, not an explainability one).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import shap

from src.utils.exceptions import ExplanationComputationError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)

_TREE_MODEL_NAMES = {"random_forest", "xgboost", "lightgbm", "catboost"}


@dataclass
class InteractionReport:
    model_name: str
    features_analyzed: list[str]
    interaction_matrix: dict[str, dict[str, float]]  # mean |interaction value| per feature pair
    top_interactions: list[tuple[str, str, float]]
    narrative: str

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "features_analyzed": self.features_analyzed,
            "interaction_matrix": self.interaction_matrix,
            "top_interactions": [{"feature_a": a, "feature_b": b, "strength": round(v, 5)} for a, b, v in self.top_interactions],
            "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = [f"### Feature Interactions — `{self.model_name}`", "", f"Analyzed top {len(self.features_analyzed)} features.", "", "**Top interaction pairs:**", ""]
        for a, b, v in self.top_interactions[:10]:
            lines.append(f"- `{a}` × `{b}`: {v:.4f}")
        lines += ["", self.narrative, ""]
        return "\n".join(lines)


class InteractionLab:
    """Computes SHAP interaction values among the top-K globally important features, for tree models only."""

    def __init__(self, top_k_for_interactions: int = 8, max_samples_for_interactions: int = 60):
        self.top_k = top_k_for_interactions
        self.max_samples = max_samples_for_interactions

    def analyze(self, model_name: str, fitted_estimator, X: pd.DataFrame, top_features: list[str]) -> InteractionReport:
        with StageTimer(logger, "interaction_lab", extra={"model": model_name}) as timer:
            if model_name not in _TREE_MODEL_NAMES:
                raise ExplanationComputationError(
                    f"'{model_name}' is not a tree-based model — SHAP interaction values require an exact "
                    f"tree explainer, which has no equivalent for linear models"
                )

            features = [f for f in top_features[: self.top_k] if f in X.columns]
            if not features:
                raise ExplanationComputationError("No valid features available for interaction analysis")

            # IMPORTANT: shap_interaction_values must be computed against the FULL feature set the
            # model was trained on — the fitted booster's internal shape expectations are fixed at
            # training time, so passing a pre-sliced subset of columns causes a native shape-check
            # failure (or, worse, an unguarded segfault) rather than a clean Python exception. The
            # top-K restriction is applied AFTER computing the full interaction tensor, by indexing
            # into it for the columns we actually want to report on.
            X_full_sample = X.iloc[: self.max_samples]
            explainer = shap.TreeExplainer(fitted_estimator)
            try:
                full_interaction_values = explainer.shap_interaction_values(X_full_sample)
            except Exception as exc:  # noqa: BLE001
                raise ExplanationComputationError(f"SHAP interaction values failed for '{model_name}': {exc}") from exc

            all_columns = list(X_full_sample.columns)
            feature_positions = [all_columns.index(f) for f in features]
            mean_abs_full = np.abs(full_interaction_values).mean(axis=0)
            mean_abs_interaction = mean_abs_full[np.ix_(feature_positions, feature_positions)]

            interaction_matrix = {
                features[i]: {features[j]: float(mean_abs_interaction[i, j]) for j in range(len(features))}
                for i in range(len(features))
            }

            pairs = []
            for i in range(len(features)):
                for j in range(i + 1, len(features)):
                    pairs.append((features[i], features[j], float(mean_abs_interaction[i, j])))
            pairs.sort(key=lambda x: -x[2])

            narrative = self._narrative(pairs)
            timer.rows_processed = len(X_full_sample)

            return InteractionReport(
                model_name=model_name, features_analyzed=features,
                interaction_matrix=interaction_matrix, top_interactions=pairs, narrative=narrative,
            )

    def _narrative(self, pairs: list[tuple[str, str, float]]) -> str:
        if not pairs:
            return "No interaction pairs could be computed."
        top_a, top_b, top_strength = pairs[0]
        return (
            f"The strongest interaction is between `{top_a}` and `{top_b}` (strength={top_strength:.4f}), "
            f"meaning the model's use of one of these features depends on the value of the other — e.g., "
            f"a calendar feature's effect may differ depending on the recent trend level, rather than "
            f"contributing independently. Interactions below this magnitude are comparatively minor and "
            f"the model's behavior is reasonably approximated as additive across those feature pairs."
        )
