"""
Feature Selection Engine (Engine 6).

Design rationale
-----------------
Multiple independent selection strategies are exposed rather than one
"winning" method, because they answer different questions and a
production feature set should be filtered by consensus, not by a single
metric an engineer happened to run first:

- Variance threshold: removes features with essentially no information,
  regardless of relationship to the target.
- Correlation filtering: removes redundant features that duplicate signal
  already present in another feature, which matters for model families
  sensitive to multicollinearity and for keeping the feature set lean.
- Mutual information: captures nonlinear relationships between a feature
  and the target that a linear correlation could miss entirely.
- Recursive Feature Elimination (RFE): requires a fitted estimator, so it
  is implemented as an optional method that accepts an external sklearn-
  compatible estimator — this module does not train a forecasting model
  itself (out of Phase 2 scope), it only wraps RFE mechanically for when
  Phase 4 (Model Benchmark Suite) supplies one.
- Tree-based importance: documented, not implemented, for the same reason
  — it requires a trained tree model, which belongs to the modeling phase.
  A placeholder method raises `NotImplementedError` with a clear pointer
  to where it will be wired in, rather than silently returning nothing.

Each method returns a `SelectionResult` with a *ranking*, not just a
pass/fail cut, so a modeler can choose their own cutoff rather than
inherit this module's default.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.feature_selection import RFE, mutual_info_regression

from src.feature_engineering.fe_config import SelectionConfig
from src.utils.exceptions import FeatureSelectionError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class SelectionResult:
    method: str
    ranking: list[tuple[str, float]]  # (feature_name, score) sorted descending by score
    selected_features: list[str]
    notes: str = ""

    def to_dict(self) -> dict:
        return {
            "method": self.method,
            "ranking": [{"feature": f, "score": round(float(s), 6)} for f, s in self.ranking],
            "selected_features": self.selected_features,
            "notes": self.notes,
        }


class FeatureSelector:
    """Implements multiple feature selection strategies against a feature-engineered DataFrame."""

    def __init__(self, config: SelectionConfig):
        self.config = config

    def variance_threshold(self, df: pd.DataFrame, feature_columns: list[str]) -> SelectionResult:
        with StageTimer(logger, "selection_variance_threshold"):
            numeric_cols = [c for c in feature_columns if pd.api.types.is_numeric_dtype(df[c])]
            variances = df[numeric_cols].var(numeric_only=True)
            ranking = sorted(variances.items(), key=lambda kv: kv[1], reverse=True)
            selected = [f for f, v in ranking if pd.notna(v) and v >= self.config.variance_threshold]
            return SelectionResult(
                method="variance_threshold",
                ranking=[(f, float(v)) for f, v in ranking],
                selected_features=selected,
                notes=f"Threshold={self.config.variance_threshold:.2e}; removes near-zero-information features",
            )

    def correlation_filter(self, df: pd.DataFrame, feature_columns: list[str]) -> SelectionResult:
        with StageTimer(logger, "selection_correlation_filter"):
            numeric_cols = [c for c in feature_columns if pd.api.types.is_numeric_dtype(df[c])]
            if len(numeric_cols) < 2:
                return SelectionResult("correlation_filter", [], numeric_cols, "Fewer than 2 numeric features; nothing to filter")

            corr = df[numeric_cols].corr(numeric_only=True).abs()
            to_drop: set[str] = set()
            avg_corr = corr.mean().sort_values(ascending=False)

            for col_a in numeric_cols:
                if col_a in to_drop:
                    continue
                for col_b in numeric_cols:
                    if col_b == col_a or col_b in to_drop:
                        continue
                    if corr.loc[col_a, col_b] >= self.config.correlation_threshold:
                        # drop whichever of the pair has higher average correlation with everything else
                        # (i.e., the more redundant one), keeping the more "independent" feature
                        drop_candidate = col_a if avg_corr[col_a] >= avg_corr[col_b] else col_b
                        to_drop.add(drop_candidate)

            selected = [c for c in numeric_cols if c not in to_drop]
            ranking = [(f, float(1 - avg_corr[f])) for f in numeric_cols]  # higher score = more independent
            ranking.sort(key=lambda kv: kv[1], reverse=True)
            return SelectionResult(
                method="correlation_filter",
                ranking=ranking,
                selected_features=selected,
                notes=f"Threshold={self.config.correlation_threshold:.2f}; dropped {len(to_drop)} redundant feature(s)",
            )

    def mutual_information(
        self, df: pd.DataFrame, feature_columns: list[str], target_column: str
    ) -> SelectionResult:
        with StageTimer(logger, "selection_mutual_information"):
            if target_column not in df.columns:
                raise FeatureSelectionError(f"Target column '{target_column}' not present for mutual information")

            numeric_cols = [c for c in feature_columns if pd.api.types.is_numeric_dtype(df[c])]
            usable = df[numeric_cols + [target_column]].dropna()
            if len(usable) < 10 or not numeric_cols:
                return SelectionResult(
                    "mutual_information", [], [],
                    "Insufficient complete rows (or no numeric features) to compute mutual information reliably",
                )

            X = usable[numeric_cols].values
            y = usable[target_column].values
            scores = mutual_info_regression(X, y, random_state=42)
            ranking = sorted(zip(numeric_cols, scores), key=lambda kv: kv[1], reverse=True)
            top_k = self.config.mutual_info_top_k
            selected = [f for f, _ in ranking[:top_k]]
            return SelectionResult(
                method="mutual_information",
                ranking=[(f, float(s)) for f, s in ranking],
                selected_features=selected,
                notes=f"Top {top_k} features by mutual information with '{target_column}'",
            )

    def recursive_feature_elimination(
        self, df: pd.DataFrame, feature_columns: list[str], target_column: str, estimator
    ) -> SelectionResult:
        """
        Requires an already-instantiated sklearn-compatible estimator (e.g.
        LinearRegression, a shallow DecisionTreeRegressor) supplied by the
        caller — this module deliberately does not train a forecasting
        model itself (out of Phase 2 scope; see module docstring).
        """
        with StageTimer(logger, "selection_rfe"):
            numeric_cols = [c for c in feature_columns if pd.api.types.is_numeric_dtype(df[c])]
            usable = df[numeric_cols + [target_column]].dropna()
            if len(usable) < 10 or not numeric_cols:
                return SelectionResult(
                    "recursive_feature_elimination", [], [],
                    "Insufficient complete rows (or no numeric features) to run RFE reliably",
                )

            n_features = min(self.config.rfe_n_features, len(numeric_cols))
            selector = RFE(estimator, n_features_to_select=n_features)
            selector.fit(usable[numeric_cols].values, usable[target_column].values)

            ranking = sorted(zip(numeric_cols, selector.ranking_), key=lambda kv: kv[1])
            selected = [f for f, rank in zip(numeric_cols, selector.support_) if rank]
            return SelectionResult(
                method="recursive_feature_elimination",
                ranking=[(f, float(1.0 / r)) for f, r in ranking],  # invert so higher score = more important
                selected_features=selected,
                notes=f"RFE with {type(estimator).__name__}, selecting {n_features} feature(s)",
            )

    def tree_based_importance(self, *args, **kwargs) -> SelectionResult:
        """
        NOT IMPLEMENTED IN THIS PHASE.

        Tree-based importance (e.g., XGBoost/LightGBM `feature_importances_`)
        requires a trained forecasting model, which is explicitly out of
        scope for the Feature Intelligence Platform (Phase 2). This method
        is declared so the Phase 4 Model Benchmark Suite has a documented
        integration point: once a tree model is trained there, its
        `feature_importances_` should be wrapped into a `SelectionResult`
        with `method="tree_based_importance"` for consistency with the
        other strategies in this class.
        """
        raise NotImplementedError(
            "tree_based_importance requires a trained model and is deferred to the "
            "Phase 4 Model Benchmark Suite; see this method's docstring for the integration point."
        )
