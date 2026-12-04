"""
Feature Importance Calculators.

Design rationale
-----------------
Kept as a separate module from `global_explainability/` deliberately:
this module owns *computation* (how to derive an importance score),
while `global_explainability/` owns *orchestration and reporting* (which
computations to run, how to combine and present them). This separation
means a future consumer needing raw permutation importance numbers
(e.g., the Responsible AI checks in `trust_engine/`) can import the
calculator directly without pulling in the full global-explainer report
machinery.

Permutation importance answers "how much does shuffling this feature
hurt the model's actual predictive performance" — a model-agnostic,
ground-truth-anchored measure. Gain importance (native to tree models)
answers "how much did this feature reduce impurity/loss during training"
— a training-time measure that can diverge from permutation importance
when a feature was useful for fitting but is redundant at inference time
(e.g., highly correlated with another feature). Reporting both,
side-by-side, is what lets Module 1's "ranking stability" and "weak
predictor" findings be more than a single method's opinion.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error

from src.utils.logging_config import get_logger

logger = get_logger(__name__)


def compute_permutation_importance(
    estimator, X: pd.DataFrame, y: pd.Series, n_repeats: int = 10, random_state: int = 42,
) -> dict[str, float]:
    """
    Model-agnostic importance: for each feature, shuffles its values and
    measures the increase in MAE relative to the unshuffled baseline,
    averaged over `n_repeats` shuffles to reduce noise from any single
    random permutation.
    """
    rng = np.random.default_rng(random_state)
    baseline_predictions = estimator.predict(X.values)
    baseline_mae = mean_absolute_error(y.values, baseline_predictions)

    importances: dict[str, float] = {}
    for col_idx, col in enumerate(X.columns):
        increases = []
        for _ in range(n_repeats):
            X_permuted = X.values.copy()
            X_permuted[:, col_idx] = rng.permutation(X_permuted[:, col_idx])
            permuted_predictions = estimator.predict(X_permuted)
            permuted_mae = mean_absolute_error(y.values, permuted_predictions)
            increases.append(permuted_mae - baseline_mae)
        importances[col] = float(np.mean(increases))
    return importances


def compute_gain_importance(estimator, feature_names: list[str]) -> dict[str, float] | None:
    """
    Native training-time importance, where supported (tree ensembles
    expose `feature_importances_`; linear models do not — returns None
    rather than fabricating a substitute, since a linear model's true
    analog is its coefficients, not a gain-style importance).
    """
    if not hasattr(estimator, "feature_importances_"):
        return None
    values = estimator.feature_importances_
    return {name: float(v) for name, v in zip(feature_names, values)}


def compute_ranking_stability(rankings: list[list[str]]) -> float:
    """
    Measures how consistent feature rankings are across multiple bootstrap
    samples via pairwise Spearman rank correlation, averaged over all
    pairs. A score near 1.0 means the model's notion of "important
    features" is stable regardless of exactly which rows it was trained
    on; a low score means importance rankings are sensitive to sampling
    noise and should be trusted with more caution.
    """
    from scipy.stats import spearmanr

    if len(rankings) < 2:
        return 1.0

    common_features = set(rankings[0])
    for r in rankings[1:]:
        common_features &= set(r)
    common_features = sorted(common_features)
    if len(common_features) < 2:
        return 1.0

    rank_vectors = []
    for ranking in rankings:
        position = {f: i for i, f in enumerate(ranking)}
        rank_vectors.append([position[f] for f in common_features])

    correlations = []
    for i in range(len(rank_vectors)):
        for j in range(i + 1, len(rank_vectors)):
            corr, _ = spearmanr(rank_vectors[i], rank_vectors[j])
            if not np.isnan(corr):
                correlations.append(corr)

    return float(np.mean(correlations)) if correlations else 1.0
