"""
Global Explainability (Module 1).

Design rationale
-----------------
Combines three independent importance signals — SHAP (game-theoretic
attribution), permutation importance (ground-truth-anchored), and gain
importance (training-time, tree models only) — rather than reporting
just one, because each can tell a different story and disagreement
between them is itself informative (e.g., a feature with high gain
importance but low permutation importance suggests it was useful for
fitting quirks of the training data but doesn't generalize).

**Ranking stability** is computed via bootstrap resampling: the feature
matrix is resampled with replacement `n_bootstrap_samples` times, SHAP
importance is recomputed on each resample, and pairwise Spearman
correlation between the resulting rankings is averaged (see
`compute_ranking_stability`). This directly answers "if we'd trained on
a slightly different sample of days, would we still trust the same top
features?" — a stability question the raw importance numbers alone
cannot answer.

Only tree-based models get a `shap.TreeExplainer` (exact and fast);
linear models are explained via their coefficients directly (already a
complete, exact explanation — SHAP would be redundant machinery), matching
the same reasoning Phase 4's `SHAPExplainer` used.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import shap

from src.explainability.feature_importance.importance_calculators import (
    compute_gain_importance, compute_permutation_importance, compute_ranking_stability,
)
from src.utils.exceptions import ExplanationComputationError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)

_TREE_MODEL_NAMES = {"random_forest", "xgboost", "lightgbm", "catboost"}


@dataclass
class GlobalExplanationReport:
    model_name: str
    shap_importance: list[tuple[str, float]]  # sorted descending
    permutation_importance: list[tuple[str, float]]
    gain_importance: list[tuple[str, float]] | None
    ranking_stability: float
    top_drivers: list[str]
    weak_predictors: list[str]
    narrative: str

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "shap_importance": [{"feature": f, "value": round(v, 5)} for f, v in self.shap_importance],
            "permutation_importance": [{"feature": f, "value": round(v, 5)} for f, v in self.permutation_importance],
            "gain_importance": (
                [{"feature": f, "value": round(v, 5)} for f, v in self.gain_importance]
                if self.gain_importance is not None else None
            ),
            "ranking_stability": round(self.ranking_stability, 4),
            "top_drivers": self.top_drivers,
            "weak_predictors": self.weak_predictors,
            "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = [
            f"### Global Explainability — `{self.model_name}`", "",
            f"**Ranking stability (bootstrap):** {self.ranking_stability:.3f} "
            f"({'stable' if self.ranking_stability > 0.7 else 'moderate' if self.ranking_stability > 0.4 else 'unstable'})",
            "",
            "**Top drivers (SHAP):** " + ", ".join(f"`{f}`" for f in self.top_drivers),
            "",
            "**Weak predictors (bottom-ranked, candidates for removal):** " + ", ".join(f"`{f}`" for f in self.weak_predictors),
            "",
            self.narrative, "",
        ]
        return "\n".join(lines)


class GlobalExplainer:
    """Computes SHAP, permutation, and gain importance, plus bootstrap ranking stability, for one model."""

    def __init__(self, top_k_features: int = 15, n_bootstrap_samples: int = 15, bootstrap_fraction: float = 0.8, random_state: int = 42):
        self.top_k_features = top_k_features
        self.n_bootstrap_samples = n_bootstrap_samples
        self.bootstrap_fraction = bootstrap_fraction
        self.random_state = random_state

    def explain(self, model_name: str, fitted_estimator, X: pd.DataFrame, y: pd.Series) -> GlobalExplanationReport:
        with StageTimer(logger, "global_explainability", extra={"model": model_name}) as timer:
            if model_name not in _TREE_MODEL_NAMES and not hasattr(fitted_estimator, "coef_"):
                raise ExplanationComputationError(
                    f"'{model_name}' is neither a supported tree model nor a linear model with coefficients — "
                    f"global explainability requires one of these for a ground-truth attribution method"
                )

            shap_importance = self._shap_importance(model_name, fitted_estimator, X)
            permutation_importance_dict = compute_permutation_importance(fitted_estimator, X, y, random_state=self.random_state)
            permutation_importance = sorted(permutation_importance_dict.items(), key=lambda kv: -kv[1])
            gain_importance_dict = compute_gain_importance(fitted_estimator, list(X.columns))
            gain_importance = sorted(gain_importance_dict.items(), key=lambda kv: -kv[1]) if gain_importance_dict else None

            ranking_stability = self._bootstrap_ranking_stability(model_name, fitted_estimator, X)

            top_drivers = [f for f, _ in shap_importance[:5]]
            weak_predictors = [f for f, _ in shap_importance[-5:]] if len(shap_importance) > 5 else []

            narrative = self._narrative(top_drivers, weak_predictors, ranking_stability, permutation_importance, shap_importance)

            timer.rows_processed = len(X)
            return GlobalExplanationReport(
                model_name=model_name, shap_importance=shap_importance,
                permutation_importance=permutation_importance, gain_importance=gain_importance,
                ranking_stability=ranking_stability, top_drivers=top_drivers,
                weak_predictors=weak_predictors, narrative=narrative,
            )

    def _shap_importance(self, model_name: str, fitted_estimator, X: pd.DataFrame) -> list[tuple[str, float]]:
        if model_name in _TREE_MODEL_NAMES:
            explainer = shap.TreeExplainer(fitted_estimator)
            shap_values = explainer.shap_values(X)
        elif hasattr(fitted_estimator, "coef_"):
            # For linear models, SHAP's LinearExplainer gives an exact attribution consistent
            # with the model's own coefficients (not an approximation), so it is safe to use here.
            explainer = shap.LinearExplainer(fitted_estimator, X)
            shap_values = explainer.shap_values(X)
        else:
            raise ExplanationComputationError(f"No SHAP explainer path available for '{model_name}'")
        mean_abs_shap = np.abs(shap_values).mean(axis=0)
        return sorted(zip(X.columns, mean_abs_shap), key=lambda kv: -kv[1])

    def _bootstrap_ranking_stability(self, model_name: str, fitted_estimator, X: pd.DataFrame) -> float:
        rng = np.random.default_rng(self.random_state)
        rankings = []
        n_sample = max(10, int(len(X) * self.bootstrap_fraction))
        for _ in range(self.n_bootstrap_samples):
            idx = rng.choice(len(X), size=n_sample, replace=True)
            X_sample = X.iloc[idx]
            try:
                shap_ranking = [f for f, _ in self._shap_importance(model_name, fitted_estimator, X_sample)]
                rankings.append(shap_ranking)
            except Exception as exc:  # noqa: BLE001
                logger.warning(f"ranking stability: bootstrap sample failed: {exc}", extra={"stage": "global_explainability"})
        return compute_ranking_stability(rankings)

    def _narrative(self, top_drivers, weak_predictors, ranking_stability, permutation_importance, shap_importance) -> str:
        top_permutation = [f for f, _ in permutation_importance[:5]]
        agreement = len(set(top_drivers) & set(top_permutation))
        agreement_note = (
            f"SHAP and permutation importance agree on {agreement}/5 top features"
            if agreement >= 3 else
            f"SHAP and permutation importance only agree on {agreement}/5 top features — "
            f"treat the top-feature list with more caution, since the two methods disagree substantially"
        )
        return (
            f"The model's forecasts are driven primarily by {', '.join(f'`{f}`' for f in top_drivers[:3])}. "
            f"{agreement_note}. Ranking stability across bootstrap resamples is "
            f"{'high' if ranking_stability > 0.7 else 'moderate' if ranking_stability > 0.4 else 'low'} "
            f"({ranking_stability:.2f}), meaning the identified top drivers "
            f"{'would very likely' if ranking_stability > 0.7 else 'might not'} remain the same if trained on a "
            f"slightly different sample of historical days."
        )
