"""
Correlation Lab / Feature Relationship Lab (Module 8).

Design rationale
-----------------
This lab studies relationships *among* Phase 2's engineered features
(not between features and the target — that's the Feature Quality Score
in Phase 2's `forecast_utility` dimension, kept separate to avoid
duplicating logic). Three distinct questions are answered:

1. Which feature pairs are highly correlated? (correlation matrix +
   threshold-based pair extraction)
2. Which features cluster together structurally? (hierarchical clustering
   on the correlation distance matrix — a compact way to describe "these
   12 rolling/EWMA variants of admissions are really one signal")
3. Which features are *individually* redundant given all the others?
   (Variance Inflation Factor — VIF answers a different question than
   pairwise correlation: a feature can have modest pairwise correlations
   with every other feature individually while still being almost fully
   predictable from the *combination* of the rest, which only VIF
   detects.)

VIF is O(n^2)-ish (one regression per feature against all others) so it
is explicitly capped at a configurable feature count for runtime safety
on wide feature sets — Phase 2 alone produced 183 features, and running
VIF against all of them unfiltered is both slow and numerically unstable
on features shaped by a shared window (e.g., 6 rolling stats over the
same window are close to collinear by construction).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class CorrelationLabReport:
    correlation_matrix: dict[str, dict[str, float]]
    high_correlation_pairs: list[tuple[str, str, float]]
    feature_clusters: dict[int, list[str]]
    vif_scores: dict[str, float]
    multicollinearity_flags: list[str]  # features with VIF above threshold
    redundancy_summary: str

    def to_dict(self) -> dict:
        return {
            "high_correlation_pairs": [
                {"feature_a": a, "feature_b": b, "correlation": round(c, 4)} for a, b, c in self.high_correlation_pairs
            ],
            "feature_clusters": {str(k): v for k, v in self.feature_clusters.items()},
            "vif_scores": {k: (round(v, 3) if not np.isinf(v) else None) for k, v in self.vif_scores.items()},
            "multicollinearity_flags": self.multicollinearity_flags,
            "redundancy_summary": self.redundancy_summary,
        }

    def to_markdown(self) -> str:
        lines = [
            "# Feature Relationship Report",
            "",
            f"- High-correlation pairs (>= threshold): {len(self.high_correlation_pairs)}",
            f"- Feature clusters found: {len(self.feature_clusters)}",
            f"- Features flagged for multicollinearity (VIF): {len(self.multicollinearity_flags)}",
            "",
            f"**Redundancy summary:** {self.redundancy_summary}",
            "",
            "## Top High-Correlation Pairs",
            "",
        ]
        for a, b, c in sorted(self.high_correlation_pairs, key=lambda x: -abs(x[2]))[:20]:
            lines.append(f"- `{a}` <-> `{b}`: {c:.3f}")
        lines += ["", "## Feature Clusters", ""]
        for cluster_id, members in self.feature_clusters.items():
            lines.append(f"- Cluster {cluster_id}: {', '.join(members[:8])}" + (" ..." if len(members) > 8 else ""))
        lines += ["", "## Multicollinearity Flags (VIF)", ""]
        if self.multicollinearity_flags:
            for f in self.multicollinearity_flags:
                vif = self.vif_scores.get(f)
                lines.append(f"- `{f}`: VIF={vif:.1f}" if vif is not None else f"- `{f}`: VIF=inf (perfectly collinear)")
        else:
            lines.append("None flagged.")
        return "\n".join(lines)


class CorrelationLab:
    """Studies inter-feature relationships: correlation, clustering, and multicollinearity (VIF)."""

    def __init__(
        self,
        high_correlation_threshold: float = 0.90,
        vif_threshold: float = 10.0,
        max_features_for_vif: int = 30,
    ):
        self.high_correlation_threshold = high_correlation_threshold
        self.vif_threshold = vif_threshold
        self.max_features_for_vif = max_features_for_vif

    def analyze(self, df: pd.DataFrame, feature_columns: list[str]) -> CorrelationLabReport:
        with StageTimer(logger, "correlation_lab") as timer:
            numeric_cols = [c for c in feature_columns if pd.api.types.is_numeric_dtype(df[c])]
            usable_df = df[numeric_cols].dropna(axis=1, how="all")
            usable_df = usable_df.loc[:, usable_df.nunique(dropna=True) > 1]  # drop constants before correlation
            numeric_cols = list(usable_df.columns)

            corr = usable_df.corr(numeric_only=True).fillna(0.0)
            corr_dict = {col: corr[col].to_dict() for col in corr.columns}

            high_corr_pairs = self._high_correlation_pairs(corr)
            clusters = self._cluster_features(corr)
            vif_scores = self._vif(usable_df)
            multicollinearity_flags = [f for f, v in vif_scores.items() if not np.isinf(v) and v > self.vif_threshold]
            multicollinearity_flags += [f for f, v in vif_scores.items() if np.isinf(v)]

            redundancy_summary = self._summarize(high_corr_pairs, clusters, multicollinearity_flags, len(numeric_cols))

            timer.rows_processed = len(df)
            return CorrelationLabReport(
                correlation_matrix=corr_dict,
                high_correlation_pairs=high_corr_pairs,
                feature_clusters=clusters,
                vif_scores=vif_scores,
                multicollinearity_flags=multicollinearity_flags,
                redundancy_summary=redundancy_summary,
            )

    def _high_correlation_pairs(self, corr: pd.DataFrame) -> list[tuple[str, str, float]]:
        pairs = []
        cols = corr.columns.tolist()
        for i, col_a in enumerate(cols):
            for col_b in cols[i + 1:]:
                value = corr.loc[col_a, col_b]
                if abs(value) >= self.high_correlation_threshold:
                    pairs.append((col_a, col_b, float(value)))
        return pairs

    def _cluster_features(self, corr: pd.DataFrame) -> dict[int, list[str]]:
        if corr.shape[0] < 2:
            return {}
        distance = (1 - corr.abs()).copy()
        distance_values = distance.values.copy()
        np.fill_diagonal(distance_values, 0.0)
        distance_values = (distance_values + distance_values.T) / 2  # enforce exact symmetry against floating-point noise
        condensed = squareform(distance_values, checks=False)
        try:
            Z = linkage(condensed, method="average")
            cluster_ids = fcluster(Z, t=1 - self.high_correlation_threshold, criterion="distance")
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"correlation_lab: clustering failed: {exc}", extra={"stage": "correlation_lab"})
            return {}
        clusters: dict[int, list[str]] = {}
        for col, cluster_id in zip(corr.columns, cluster_ids):
            clusters.setdefault(int(cluster_id), []).append(col)
        # only report clusters with more than one member — singleton clusters aren't "relationships"
        return {k: v for k, v in clusters.items() if len(v) > 1}

    def _vif(self, df: pd.DataFrame) -> dict[str, float]:
        cols = list(df.columns)[: self.max_features_for_vif]
        if len(cols) < 2:
            return {}
        usable = df[cols].dropna()
        if len(usable) < len(cols) + 5:
            logger.warning("correlation_lab: insufficient complete rows for stable VIF computation", extra={"stage": "correlation_lab"})
            return {}

        vif_scores = {}
        X = usable.values
        for i, col in enumerate(cols):
            y = X[:, i]
            others = np.delete(X, i, axis=1)
            others_with_intercept = np.column_stack([np.ones(len(others)), others])
            try:
                coeffs, residuals, rank, _ = np.linalg.lstsq(others_with_intercept, y, rcond=None)
                predictions = others_with_intercept @ coeffs
                ss_res = np.sum((y - predictions) ** 2)
                ss_tot = np.sum((y - y.mean()) ** 2)
                r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
                vif = 1 / (1 - r_squared) if r_squared < 0.9999 else float("inf")
                vif_scores[col] = float(vif)
            except np.linalg.LinAlgError:
                vif_scores[col] = float("inf")
        return vif_scores

    def _summarize(self, high_corr_pairs, clusters, multicollinearity_flags, n_features) -> str:
        if not high_corr_pairs and not multicollinearity_flags:
            return "No significant redundancy detected among engineered features at the configured thresholds."
        return (
            f"Of {n_features} numeric features, {len(high_corr_pairs)} pairs exceed the correlation threshold "
            f"and {len(multicollinearity_flags)} show high multicollinearity (VIF). This is expected given "
            f"Phase 2 generated multiple rolling/EWMA variants over shared windows; apply the Phase 2 "
            f"correlation_filter selector or drop flagged features before training linear models, which are "
            f"more sensitive to multicollinearity than tree-based models."
        )
