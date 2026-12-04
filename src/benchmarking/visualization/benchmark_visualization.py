"""
Visualization Studio (Module 13).

Design rationale
-----------------
Mirrors Phase 3's Visualization Studio exactly: every chart method takes
already-computed results as input (leaderboard scores, validation
results, SHAP reports, optimization histories) and performs no new
analysis — presentation only. The non-interactive `Agg` backend and
save-then-close-figure discipline are identical to Phase 3 for the same
headless-pipeline reason.
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from src.benchmarking.champion_selection.champion_selector import ChampionSelectionReport
from src.benchmarking.evaluation.shap_explainer import ExplainabilityReport
from src.benchmarking.optimization.optuna_optimizer import OptimizationResult
from src.benchmarking.validation.walk_forward import ModelValidationResult
from src.utils.exceptions import VisualizationError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)

plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})


class BenchmarkVisualizationStudio:
    """Generates and saves publication-quality benchmark comparison charts."""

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

    def plot_leaderboard(self, selection_report: ChampionSelectionReport) -> str:
        all_scores = ([selection_report.champion] if selection_report.champion else []) + selection_report.challengers + [
            r for r in selection_report.rejected if r.reference_mae is not None
        ]
        all_scores = sorted(all_scores, key=lambda s: -s.composite_score)
        if not all_scores:
            raise VisualizationError("No scored models available for the leaderboard chart")

        names = [s.model_name for s in all_scores]
        scores = [s.composite_score for s in all_scores]
        colors = ["#16a34a" if s.status == "champion" else "#2563eb" if s.status == "challenger" else "#94a3b8" for s in all_scores]

        fig, ax = plt.subplots(figsize=(9, max(4, len(names) * 0.4)))
        ax.barh(names, scores, color=colors)
        ax.invert_yaxis()
        ax.set_xlabel("Composite Score")
        ax.set_title(f"Model Leaderboard (reference horizon: {selection_report.reference_horizon}d)")
        return self._save(fig, "model_leaderboard.png")

    def plot_metric_comparison(self, results: list[ModelValidationResult], horizon: int, metric: str = "mae") -> str:
        names, values = [], []
        for r in results:
            if horizon in r.horizon_results:
                m = r.horizon_results[horizon].metrics
                values.append(getattr(m, metric))
                names.append(r.model_name)
        if not values:
            raise VisualizationError(f"No results available for metric comparison at horizon {horizon}")

        order = np.argsort(values)
        names = [names[i] for i in order]
        values = [values[i] for i in order]

        fig, ax = plt.subplots(figsize=(9, max(4, len(names) * 0.4)))
        ax.barh(names, values, color="#2563eb")
        ax.invert_yaxis()
        ax.set_xlabel(metric.upper())
        ax.set_title(f"{metric.upper()} Comparison — {horizon}-day horizon")
        return self._save(fig, f"metric_comparison_{metric}_{horizon}d.png")

    def plot_residuals(self, model_name: str, actual: list[float], predicted: list[float]) -> str:
        actual, predicted = np.array(actual), np.array(predicted)
        residuals = actual - predicted
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        axes[0].scatter(predicted, residuals, alpha=0.5, s=15, color="#2563eb")
        axes[0].axhline(0, color="#dc2626", linestyle="--")
        axes[0].set_xlabel("Predicted"); axes[0].set_ylabel("Residual")
        axes[0].set_title(f"Residuals vs. Predicted — {model_name}")
        axes[1].hist(residuals, bins=25, color="#2563eb", alpha=0.8)
        axes[1].set_title("Residual Distribution")
        return self._save(fig, f"residuals_{model_name}.png")

    def plot_prediction_vs_actual(self, model_name: str, actual: list[float], predicted: list[float]) -> str:
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.scatter(actual, predicted, alpha=0.5, s=15, color="#2563eb")
        lims = [min(min(actual), min(predicted)), max(max(actual), max(predicted))]
        ax.plot(lims, lims, color="#dc2626", linestyle="--", label="perfect prediction")
        ax.set_xlabel("Actual"); ax.set_ylabel("Predicted")
        ax.set_title(f"Prediction vs. Actual — {model_name}")
        ax.legend(fontsize=8)
        return self._save(fig, f"prediction_vs_actual_{model_name}.png")

    def plot_horizon_comparison(self, result: ModelValidationResult) -> str:
        horizons = sorted(result.horizon_results.keys())
        maes = [result.horizon_results[h].metrics.mae for h in horizons]
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(horizons, maes, marker="o", color="#2563eb")
        ax.set_xlabel("Forecast Horizon (days)"); ax.set_ylabel("MAE")
        ax.set_title(f"Accuracy by Horizon — {result.model_name}")
        return self._save(fig, f"horizon_comparison_{result.model_name}.png")

    def plot_shap_summary(self, report: ExplainabilityReport, top_n: int = 15) -> str:
        top = report.global_importance[:top_n]
        names = [f for f, _ in top][::-1]
        values = [v for _, v in top][::-1]
        fig, ax = plt.subplots(figsize=(8, max(4, len(names) * 0.3)))
        ax.barh(names, values, color="#7c3aed")
        ax.set_xlabel("Mean |SHAP value|")
        ax.set_title(f"SHAP Global Feature Importance — {report.model_name}")
        return self._save(fig, f"shap_summary_{report.model_name}.png")

    def plot_optimization_history(self, result: OptimizationResult) -> str:
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(range(1, len(result.optimization_history) + 1), result.optimization_history, marker="o", markersize=3, color="#2563eb")
        ax.set_xlabel("Trial"); ax.set_ylabel("Best MAE so far")
        ax.set_title(f"Optuna Optimization History — {result.model_name}")
        return self._save(fig, f"optimization_history_{result.model_name}.png")
