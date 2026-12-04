"""
Visualization Studio (Module 9).

Design rationale
-----------------
Mirrors the pattern used in Phase 3/4's Visualization Studios exactly:
every chart method consumes already-computed report objects and performs
no new analysis. The non-interactive `Agg` backend and save-then-close
discipline are identical for the same headless-pipeline reason.
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from src.explainability.drift.drift_lab import DriftReport
from src.explainability.global_explainability.global_explainer import GlobalExplanationReport
from src.explainability.global_explainability.interaction_lab import InteractionReport
from src.explainability.local.local_explainer import LocalExplanation
from src.explainability.sensitivity.sensitivity_lab import SensitivityReport
from src.explainability.trust_engine.trust_engine import TrustReport
from src.utils.exceptions import VisualizationError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)

plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})


class ExplainabilityVisualizationStudio:
    """Generates and saves publication-quality explainability charts."""

    def __init__(self, output_dir: str | Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _save(self, fig, filename: str) -> str:
        path = self.output_dir / filename
        try:
            fig.savefig(path, dpi=150, bbox_inches="tight")
        except OSError as exc:
            raise VisualizationError(f"Failed to save figure to {path}: {exc}") from exc
        finally:
            plt.close(fig)
        return str(path)

    def plot_shap_summary(self, report: GlobalExplanationReport, top_n: int = 15) -> str:
        top = report.shap_importance[:top_n][::-1]
        names, values = [f for f, _ in top], [v for _, v in top]
        fig, ax = plt.subplots(figsize=(8, max(4, len(names) * 0.3)))
        ax.barh(names, values, color="#7c3aed")
        ax.set_xlabel("Mean |SHAP value|")
        ax.set_title(f"Global Feature Importance (SHAP) — {report.model_name}")
        return self._save(fig, f"shap_summary_{report.model_name}.png")

    def plot_waterfall(self, explanation: LocalExplanation, top_n: int = 10) -> str:
        contributions = explanation.contributions[:top_n]
        names = [f for f, _ in contributions][::-1]
        values = [v for _, v in contributions][::-1]
        colors = ["#16a34a" if v > 0 else "#dc2626" for v in values]

        fig, ax = plt.subplots(figsize=(8, max(4, len(names) * 0.35)))
        ax.barh(names, values, color=colors)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel("SHAP contribution")
        ax.set_title(f"Waterfall — {explanation.date} (predicted={explanation.predicted_value:.2f})")
        return self._save(fig, f"waterfall_{explanation.row_index}.png")

    def plot_force(self, explanation: LocalExplanation, top_n: int = 8) -> str:
        contributions = sorted(explanation.contributions[:top_n], key=lambda kv: kv[1])
        names = [f for f, _ in contributions]
        values = [v for _, v in contributions]
        colors = ["#16a34a" if v > 0 else "#dc2626" for v in values]

        fig, ax = plt.subplots(figsize=(9, 3))
        left = explanation.base_value
        for name, value, color in zip(names, values, colors):
            ax.barh(0, value, left=left, color=color, height=0.5)
            left += value
        ax.axvline(explanation.base_value, color="gray", linestyle="--", label="base value")
        ax.axvline(explanation.predicted_value, color="black", linestyle="-", label="prediction")
        ax.set_yticks([])
        ax.legend(fontsize=8, loc="upper left")
        ax.set_title(f"Force Plot — {explanation.date}")
        return self._save(fig, f"force_{explanation.row_index}.png")

    def plot_decision(self, explanation: LocalExplanation, top_n: int = 10) -> str:
        contributions = explanation.contributions[:top_n][::-1]
        cumulative = [explanation.base_value]
        for _, v in contributions:
            cumulative.append(cumulative[-1] + v)

        fig, ax = plt.subplots(figsize=(7, 5))
        ax.plot(cumulative, range(len(cumulative)), marker="o", color="#2563eb")
        labels = ["base value"] + [f for f, _ in contributions]
        ax.set_yticks(range(len(cumulative)))
        ax.set_yticklabels(labels, fontsize=8)
        ax.axvline(explanation.predicted_value, color="#dc2626", linestyle="--", label="final prediction")
        ax.set_xlabel("Cumulative prediction value")
        ax.set_title(f"Decision Plot — {explanation.date}")
        ax.legend(fontsize=8)
        return self._save(fig, f"decision_{explanation.row_index}.png")

    def plot_dependence(self, feature: str, feature_values: np.ndarray, shap_values: np.ndarray) -> str:
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.scatter(feature_values, shap_values, alpha=0.5, s=15, color="#2563eb")
        ax.axhline(0, color="black", linewidth=0.5)
        ax.set_xlabel(feature)
        ax.set_ylabel("SHAP value")
        ax.set_title(f"Dependence Plot — {feature}")
        return self._save(fig, f"dependence_{feature}.png")

    def plot_interaction_heatmap(self, report: InteractionReport) -> str:
        features = report.features_analyzed
        matrix = np.array([[report.interaction_matrix[a][b] for b in features] for a in features])
        fig, ax = plt.subplots(figsize=(max(6, len(features) * 0.6), max(5, len(features) * 0.6)))
        im = ax.imshow(matrix, cmap="viridis")
        ax.set_xticks(range(len(features))); ax.set_xticklabels(features, rotation=90, fontsize=7)
        ax.set_yticks(range(len(features))); ax.set_yticklabels(features, fontsize=7)
        fig.colorbar(im, ax=ax, shrink=0.8)
        ax.set_title(f"SHAP Interaction Heatmap — {report.model_name}")
        return self._save(fig, "interaction_heatmap.png")

    def plot_trust_dashboard(self, report: TrustReport) -> str:
        categories = list(report.component_scores.keys())
        values = list(report.component_scores.values())
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        values += values[:1]; angles += angles[:1]

        fig, ax = plt.subplots(figsize=(7, 6), subplot_kw={"projection": "polar"})
        ax.plot(angles, values, linewidth=2, color="#2563eb")
        ax.fill(angles, values, alpha=0.25, color="#2563eb")
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels([c.replace("_", " ").title() for c in categories], fontsize=8)
        ax.set_ylim(0, 1)
        ax.set_title(f"Trust Dashboard (Score: {report.trust_score:.0f}/100)", pad=20)
        return self._save(fig, "trust_dashboard.png")

    def plot_sensitivity_curves(self, report: SensitivityReport) -> str:
        fig, ax = plt.subplots(figsize=(8, 5))
        for curve in report.curves:
            ax.plot(curve.perturbation_fractions, curve.predictions, marker="o", label=curve.feature)
        ax.axhline(report.curves[0].baseline_prediction, color="gray", linestyle="--", label="baseline")
        ax.set_xlabel("Perturbation fraction"); ax.set_ylabel("Predicted value")
        ax.set_title(f"Sensitivity Curves — {report.model_name} (row {report.row_index})")
        ax.legend(fontsize=7, loc="best")
        return self._save(fig, f"sensitivity_curves_{report.row_index}.png")

    def plot_drift_timeline(self, report: DriftReport) -> str:
        worst = sorted(report.feature_drift, key=lambda f: -f.psi)[:12]
        names = [f.feature for f in worst][::-1]
        values = [f.psi for f in worst][::-1]
        colors = ["#dc2626" if v >= 0.25 else "#f59e0b" if v >= 0.10 else "#16a34a" for v in values]

        fig, ax = plt.subplots(figsize=(8, max(4, len(names) * 0.3)))
        ax.barh(names, values, color=colors)
        ax.axvline(0.10, color="gray", linestyle="--", linewidth=0.8)
        ax.axvline(0.25, color="gray", linestyle="--", linewidth=0.8)
        ax.set_xlabel("PSI (Population Stability Index)")
        ax.set_title(f"Feature Drift — {report.model_name}")
        return self._save(fig, "drift_timeline.png")
