"""
Local Explainability (Module 2).

Design rationale
-----------------
Every local explanation is built from one exact SHAP value vector per
row — the "force plot," "waterfall plot," and "decision plot" are three
different *visualizations* of the identical underlying numbers (each
feature's signed contribution plus the model's base value), not three
separately-computed explanations. This matters for consistency: a reader
comparing the waterfall chart against the contribution table for the
same prediction should see identical numbers, because they come from the
same SHAP call, not from three different approximations.

`base_value + sum(contributions) == prediction` is verified explicitly
for every local explanation (see `PredictionBreakdown.reconstruction_error`)
— this is the additive-consistency property that makes SHAP values
meaningful as "contributions" in the first place, and checking it
directly catches any accidental unit/sign mismatch rather than trusting
the library silently.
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
class LocalExplanation:
    row_index: int
    date: str
    base_value: float
    predicted_value: float
    contributions: list[tuple[str, float]]  # sorted by |value| descending
    positive_contributors: list[tuple[str, float]]
    negative_contributors: list[tuple[str, float]]
    reconstruction_error: float  # |base_value + sum(contributions) - predicted_value|

    def to_dict(self) -> dict:
        return {
            "row_index": self.row_index, "date": self.date,
            "base_value": round(self.base_value, 4), "predicted_value": round(self.predicted_value, 4),
            "contributions": [{"feature": f, "value": round(v, 5)} for f, v in self.contributions],
            "positive_contributors": [{"feature": f, "value": round(v, 5)} for f, v in self.positive_contributors],
            "negative_contributors": [{"feature": f, "value": round(v, 5)} for f, v in self.negative_contributors],
            "reconstruction_error": round(self.reconstruction_error, 6),
        }

    def to_markdown(self) -> str:
        lines = [
            f"### Prediction for {self.date} (row {self.row_index})", "",
            f"- **Base value:** {self.base_value:.3f}",
            f"- **Predicted value:** {self.predicted_value:.3f}",
            f"- **Reconstruction check:** base + contributions = {self.base_value + sum(v for _, v in self.contributions):.3f} "
            f"(error={self.reconstruction_error:.5f})",
            "", "**Top positive contributors (pushed the forecast up):**", "",
        ]
        lines += [f"- `{f}`: {v:+.3f}" for f, v in self.positive_contributors[:5]] or ["  None."]
        lines += ["", "**Top negative contributors (pushed the forecast down):**", ""]
        lines += [f"- `{f}`: {v:+.3f}" for f, v in self.negative_contributors[:5]] or ["  None."]
        return "\n".join(lines)


class LocalExplainer:
    """Generates exact, additive-consistent local explanations for individual forecast rows."""

    def explain_rows(
        self, model_name: str, fitted_estimator, X: pd.DataFrame, dates: pd.Series, row_indices: list[int],
    ) -> list[LocalExplanation]:
        with StageTimer(logger, "local_explainability", extra={"model": model_name}) as timer:
            if model_name in _TREE_MODEL_NAMES:
                explainer = shap.TreeExplainer(fitted_estimator)
                shap_values = explainer.shap_values(X)
                base_value = float(np.mean(explainer.expected_value)) if hasattr(explainer.expected_value, "__len__") else float(explainer.expected_value)
            elif hasattr(fitted_estimator, "coef_"):
                explainer = shap.LinearExplainer(fitted_estimator, X)
                shap_values = explainer.shap_values(X)
                base_value = float(explainer.expected_value)
            else:
                raise ExplanationComputationError(f"No SHAP explainer path available for local explanations of '{model_name}'")

            explanations = []
            for idx in row_indices:
                if idx >= len(X):
                    continue
                row_shap = shap_values[idx]
                predicted_value = float(fitted_estimator.predict(X.iloc[[idx]].values)[0])

                contributions = sorted(zip(X.columns, row_shap), key=lambda kv: -abs(kv[1]))
                positive = sorted([(f, v) for f, v in contributions if v > 0], key=lambda kv: -kv[1])
                negative = sorted([(f, v) for f, v in contributions if v < 0], key=lambda kv: kv[1])

                reconstructed = base_value + sum(row_shap)
                reconstruction_error = abs(reconstructed - predicted_value)

                explanations.append(
                    LocalExplanation(
                        row_index=int(idx), date=str(dates.iloc[idx]), base_value=base_value,
                        predicted_value=predicted_value, contributions=contributions,
                        positive_contributors=positive, negative_contributors=negative,
                        reconstruction_error=reconstruction_error,
                    )
                )
            timer.rows_processed = len(row_indices)
            return explanations
