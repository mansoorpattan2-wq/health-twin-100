"""Visualization Studio (Module 13) - same Agg-backend, save-and-close pattern as every prior phase's studio."""
from __future__ import annotations
import matplotlib
matplotlib.use("Agg")
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from src.utils.exceptions import VisualizationError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)
plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "axes.grid": True, "grid.alpha": 0.3, "font.size": 10})


class DigitalTwinVisualizationStudio:
    def __init__(self, output_dir: str | Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _save(self, fig, filename: str) -> str:
        path = self.output_dir / filename
        try:
            fig.savefig(path, dpi=150, bbox_inches="tight")
        except OSError as exc:
            raise VisualizationError(f"Failed to save {path}: {exc}") from exc
        finally:
            plt.close(fig)
        return str(path)

    def plot_scenario_comparison_dashboard(self, comparison_table) -> str:
        rows = comparison_table.rows
        names = [r.scenario_name for r in rows]
        fig, axes = plt.subplots(2, 2, figsize=(11, 7))
        axes[0, 0].bar(names, [r.risk_score for r in rows], color="#dc2626"); axes[0, 0].set_title("Risk Score"); plt.setp(axes[0, 0].get_xticklabels(), rotation=30, ha="right", fontsize=7)
        axes[0, 1].bar(names, [r.total_cost for r in rows], color="#2563eb"); axes[0, 1].set_title("Cost/day"); plt.setp(axes[0, 1].get_xticklabels(), rotation=30, ha="right", fontsize=7)
        axes[1, 0].bar(names, [r.confidence_score for r in rows], color="#16a34a"); axes[1, 0].set_title("Confidence"); plt.setp(axes[1, 0].get_xticklabels(), rotation=30, ha="right", fontsize=7)
        axes[1, 1].bar(names, [r.capacity_health_score for r in rows], color="#f59e0b"); axes[1, 1].set_title("Capacity Health"); plt.setp(axes[1, 1].get_xticklabels(), rotation=30, ha="right", fontsize=7)
        fig.suptitle("Scenario Comparison Dashboard")
        fig.tight_layout()
        return self._save(fig, "scenario_comparison_dashboard.png")

    def plot_risk_heatmap(self, comparison_table) -> str:
        rows = comparison_table.rows
        matrix = np.array([[r.risk_score, r.max_resource_shortfall_ratio, 1 - r.capacity_health_score] for r in rows])
        fig, ax = plt.subplots(figsize=(6, max(3, len(rows) * 0.4)))
        im = ax.imshow(matrix, cmap="Reds", aspect="auto")
        ax.set_yticks(range(len(rows))); ax.set_yticklabels([r.scenario_name for r in rows], fontsize=8)
        ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["risk", "shortfall", "capacity risk"], fontsize=8)
        fig.colorbar(im, ax=ax, shrink=0.7)
        ax.set_title("Risk Heatmap")
        return self._save(fig, "risk_heatmap.png")

    def plot_forecast_timeline(self, timeline) -> str:
        fig, ax = plt.subplots(figsize=(9, 4))
        for name, values in timeline.admissions_by_scenario.items():
            ax.plot(timeline.dates, values, marker="o", markersize=3, label=name)
        ax.set_title("Admissions Forecast Timeline"); ax.legend(fontsize=7); fig.autofmt_xdate()
        return self._save(fig, "forecast_timeline.png")

    def plot_capacity_timeline(self, timeline) -> str:
        fig, ax = plt.subplots(figsize=(9, 4))
        for name, values in timeline.occupancy_by_scenario.items():
            ax.plot(timeline.dates, values, marker="o", markersize=3, label=name)
        ax.set_title("Occupancy Timeline"); ax.legend(fontsize=7); fig.autofmt_xdate()
        return self._save(fig, "capacity_timeline.png")

    def plot_confidence_timeline(self, timeline) -> str:
        fig, ax = plt.subplots(figsize=(7, 4))
        names = list(timeline.confidence_by_scenario.keys())
        values = list(timeline.confidence_by_scenario.values())
        ax.bar(names, values, color="#2563eb")
        ax.set_title("Decision Confidence by Scenario"); plt.setp(ax.get_xticklabels(), rotation=30, ha="right", fontsize=8)
        return self._save(fig, "confidence_comparison.png")

    def plot_cost_comparison(self, comparison_table) -> str:
        rows = sorted(comparison_table.rows, key=lambda r: r.total_cost)
        fig, ax = plt.subplots(figsize=(8, max(4, len(rows) * 0.4)))
        ax.barh([r.scenario_name for r in rows], [r.total_cost for r in rows], color="#2563eb")
        ax.set_xlabel("Cost/day ($)"); ax.set_title("Cost Comparison")
        return self._save(fig, "cost_comparison.png")

    def plot_radar(self, comparison_table) -> str:
        rows = comparison_table.rows
        categories = ["confidence", "capacity_health", "low_risk", "low_cost"]
        max_cost = max((r.total_cost for r in rows), default=1) or 1
        fig, ax = plt.subplots(figsize=(7, 6), subplot_kw={"projection": "polar"})
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        angles += angles[:1]
        for r in rows:
            values = [r.confidence_score / 100, r.capacity_health_score, 1 - r.risk_score, 1 - r.total_cost / max_cost]
            values += values[:1]
            ax.plot(angles, values, linewidth=1.5, label=r.scenario_name)
            ax.fill(angles, values, alpha=0.08)
        ax.set_xticks(angles[:-1]); ax.set_xticklabels(categories, fontsize=8)
        ax.set_ylim(0, 1); ax.legend(fontsize=6, loc="upper right", bbox_to_anchor=(1.3, 1.1))
        ax.set_title("Scenario Radar Comparison")
        return self._save(fig, "scenario_radar.png")

    def plot_scenario_ranking(self, optimization_report) -> str:
        all_scores = ([optimization_report.best] if optimization_report.best else []) + optimization_report.runners_up + optimization_report.rejected
        names = [s.scenario_name for s in all_scores]
        values = [s.composite_score for s in all_scores]
        colors = ["#16a34a" if s.status == "best" else "#2563eb" if s.status == "runner_up" else "#94a3b8" for s in all_scores]
        fig, ax = plt.subplots(figsize=(8, max(4, len(names) * 0.4)))
        ax.barh(names, values, color=colors); ax.invert_yaxis()
        ax.set_xlabel("Composite score"); ax.set_title("Scenario Ranking")
        return self._save(fig, "scenario_ranking.png")

    def plot_decision_flow(self) -> str:
        steps = ["Scenario\nBuilder", "Simulation\nEngine", "Impact\nAnalysis", "Comparison\nLab", "Cost\nEngine", "Optimizer", "Executive\nReport"]
        fig, ax = plt.subplots(figsize=(12, 2.2))
        for i, step in enumerate(steps):
            ax.add_patch(plt.Rectangle((i * 2, 0), 1.6, 1, facecolor="#2563eb", alpha=0.15, edgecolor="#2563eb"))
            ax.text(i * 2 + 0.8, 0.5, step, ha="center", va="center", fontsize=8)
            if i < len(steps) - 1:
                ax.annotate("", xy=(i * 2 + 2, 0.5), xytext=(i * 2 + 1.6, 0.5), arrowprops=dict(arrowstyle="->", color="gray"))
        ax.set_xlim(-0.5, len(steps) * 2); ax.set_ylim(-0.5, 1.5); ax.axis("off")
        ax.set_title("Digital Twin Decision Flow")
        return self._save(fig, "decision_flow.png")

    def plot_resource_allocation(self, comparison_table, results) -> str:
        fig, ax = plt.subplots(figsize=(9, 4))
        names = [r.scenario.name for r in results]
        nurse_util = []
        for r in results:
            proj = next(p for p in r.resource_plan.projections if p.resource_type == "medical_staff_nurses")
            nurse_util.append(proj.peak_projected_need / max(1e-6, proj.current_assumed_count))
        ax.bar(names, nurse_util, color="#7c3aed")
        ax.axhline(1.0, color="#dc2626", linestyle="--", label="100% utilization")
        ax.set_title("Nurse Utilization by Scenario"); ax.legend(fontsize=8)
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right", fontsize=8)
        return self._save(fig, "resource_allocation.png")
