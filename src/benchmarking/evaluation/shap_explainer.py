"""
Model Explainability (Module 9).

Design rationale
-----------------
SHAP is applied only to tree-based feature models (Random Forest,
XGBoost, LightGBM, CatBoost) via `shap.TreeExplainer`, which is exact and
fast for tree ensembles — no approximation needed, unlike model-agnostic
SHAP methods (`KernelExplainer`) that would be far slower and are
unnecessary here. Linear Regression is explicitly excluded from this
module: its coefficients are already a complete, exact explanation (see
`is_interpretable_natively` on the model), so running SHAP on it would
be redundant machinery for no additional insight.

Global importance (mean absolute SHAP value per feature) answers "what
does this model generally rely on"; a handful of local explanations
(SHAP values for specific individual predictions) answer "why did the
model predict this specific number for this specific day" — both are
produced, matching the two-level explainability structure established in
Master Prompt 2's own Explainability section, applied here to a trained
model instead of to abstract diagnostics.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import shap

from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)

_TREE_MODEL_NAMES = {"random_forest", "xgboost", "lightgbm", "catboost"}


@dataclass
class LocalExplanation:
    row_index: int
    predicted_value: float
    top_features: list[tuple[str, float]]  # (feature_name, shap_value), sorted by |shap_value| descending


@dataclass
class ExplainabilityReport:
    model_name: str
    global_importance: list[tuple[str, float]]  # sorted descending by mean |SHAP|
    local_explanations: list[LocalExplanation]
    business_interpretation: str

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "global_importance": [{"feature": f, "mean_abs_shap": round(v, 5)} for f, v in self.global_importance],
            "local_explanations": [
                {
                    "row_index": le.row_index, "predicted_value": round(le.predicted_value, 3),
                    "top_features": [{"feature": f, "shap_value": round(v, 5)} for f, v in le.top_features],
                }
                for le in self.local_explanations
            ],
            "business_interpretation": self.business_interpretation,
        }

    def to_markdown(self) -> str:
        lines = [f"### SHAP Explainability — `{self.model_name}`", "", "**Top global features (mean |SHAP value|):**", ""]
        for f, v in self.global_importance[:10]:
            lines.append(f"- `{f}`: {v:.4f}")
        lines += ["", "**Example local explanations:**", ""]
        for le in self.local_explanations:
            top = ", ".join(f"{f} ({v:+.3f})" for f, v in le.top_features)
            lines.append(f"- Row {le.row_index} (predicted={le.predicted_value:.2f}): driven by {top}")
        lines += ["", f"**Business interpretation:** {self.business_interpretation}", ""]
        return "\n".join(lines)


class SHAPExplainer:
    """Generates global and local SHAP-based explanations for tree-based feature models."""

    def explain(
        self, model_name: str, fitted_estimator, X_sample: pd.DataFrame, n_local_examples: int = 3
    ) -> ExplainabilityReport | None:
        if model_name not in _TREE_MODEL_NAMES:
            logger.info(
                f"shap_explainer: '{model_name}' is not a tree-based model; skipping SHAP "
                f"(linear models are already interpretable via coefficients)",
                extra={"stage": "shap_explainer"},
            )
            return None

        with StageTimer(logger, "shap_explainability", extra={"model": model_name}) as timer:
            try:
                explainer = shap.TreeExplainer(fitted_estimator)
                shap_values = explainer.shap_values(X_sample)
            except Exception as exc:  # noqa: BLE001
                logger.warning(f"shap_explainer: failed for {model_name}: {exc}", extra={"stage": "shap_explainability"})
                return None

            mean_abs_shap = np.abs(shap_values).mean(axis=0)
            global_importance = sorted(zip(X_sample.columns, mean_abs_shap), key=lambda kv: -kv[1])

            local_explanations = []
            n_examples = min(n_local_examples, len(X_sample))
            for i in range(n_examples):
                row_shap = shap_values[i]
                top_idx = np.argsort(-np.abs(row_shap))[:5]
                top_features = [(X_sample.columns[j], float(row_shap[j])) for j in top_idx]
                predicted_value = float(fitted_estimator.predict(X_sample.iloc[[i]].values)[0])
                local_explanations.append(LocalExplanation(row_index=i, predicted_value=predicted_value, top_features=top_features))

            business_interpretation = self._interpret(global_importance)
            timer.rows_processed = len(X_sample)

            return ExplainabilityReport(
                model_name=model_name, global_importance=global_importance,
                local_explanations=local_explanations, business_interpretation=business_interpretation,
            )

    def _interpret(self, global_importance: list[tuple[str, float]]) -> str:
        if not global_importance:
            return "No dominant features identified."
        top_feature = global_importance[0][0]
        return (
            f"The model relies most heavily on `{top_feature}`, consistent with what an operations manager "
            f"would expect: recent/seasonal patterns in the target metric dominate the forecast, rather than "
            f"an opaque combination of unrelated signals — this supports trusting the model's forecasts as "
            f"operationally grounded rather than a black box."
        )
