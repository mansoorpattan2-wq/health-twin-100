"""
Visualization Studio (Module 12).

Design rationale
-----------------
Mirrors the pattern used in every prior phase's Visualization Studio:
every chart consumes already-computed report objects, performs no new
analysis, uses the non-interactive `Agg` backend, and saves-then-closes
each figure. The Decision Flow Diagram is the one genuinely new chart
type in this project — a simple annotated flow rendered with matplotlib
patches rather than a graphviz dependency, consistent with the
lightweight-tooling stance used throughout (Phase 2's lineage used
Mermaid text for the same reason: avoid a new heavy dependency for a
static diagram).
"""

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

_CRITICALITY_COLORS = {"urgent": "#dc2626", "high": "#f59e0b", "medium": "#2563eb", "low": "#16a34a"}


class DecisionVisualizationStudio:
    """Generates and saves publication-quality decision-intelligence charts."""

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

    def plot_capacity_trend(self, occupancy_forecast, stress_threshold: float, critical_threshold: float) -> str:
        fig, ax = plt.subplots(figsize=(9, 4))
        ax.plot(occupancy_forecast.dates, occupancy_forecast.point_forecast, marker="o", color="#2563eb", label="forecast")
        ax.fill_between(occupancy_forecast.dates, occupancy_forecast.lower_bound, occupancy_forecast.upper_bound, alpha=0.2, color="#2563eb", label="approx. interval")
        ax.axhline(stress_threshold, color="#f59e0b", linestyle="--", label="stress threshold")
        ax.axhline(critical_threshold, color="#dc2626", linestyle="--", label="critical threshold")
        ax.set_ylabel("Occupancy"); ax.set_title("Capacity Trend Forecast")
        ax.legend(fontsize=7); fig.autofmt_xdate()
        return self._save(fig, "capacity_trend.png")

    def plot_risk_timeline(self, risk_report) -> str:
        names = [d.name for d in risk_report.dimensions]
        values = [d.score for d in risk_report.dimensions]
        colors = ["#dc2626" if v >= 0.75 else "#f59e0b" if v >= 0.5 else "#eab308" if v >= 0.25 else "#16a34a" for v in values]
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(names, values, color=colors)
        ax.set_ylim(0, 1); ax.set_ylabel("Risk score"); ax.set_title("Risk by Dimension")
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right", fontsize=8)
        return self._save(fig, "risk_timeline.png")

    def plot_recommendation_timeline(self, prioritized_recommendations) -> str:
        fig, ax = plt.subplots(figsize=(9, max(3, len(prioritized_recommendations) * 0.5)))
        names = [p.recommendation.action.value for p in prioritized_recommendations][::-1]
        scores = [p.priority_score for p in prioritized_recommendations][::-1]
        colors = [_CRITICALITY_COLORS[p.criticality.value] for p in prioritized_recommendations][::-1]
        ax.barh(names, scores, color=colors)
        ax.set_xlabel("Priority score"); ax.set_title("Recommendation Priority")
        return self._save(fig, "recommendation_timeline.png")

    def plot_priority_matrix(self, prioritized_recommendations) -> str:
        fig, ax = plt.subplots(figsize=(7, 6))
        for p in prioritized_recommendations:
            urgency_proxy = p.priority_score / 100
            risk_proxy = {"low": 0.2, "moderate": 0.45, "high": 0.7, "critical": 0.95}[p.recommendation.severity.value]
            ax.scatter(urgency_proxy, risk_proxy, s=150, color=_CRITICALITY_COLORS[p.criticality.value])
            ax.annotate(p.recommendation.action.value, (urgency_proxy, risk_proxy), fontsize=7, xytext=(5, 5), textcoords="offset points")
        ax.set_xlabel("Priority score (normalized)"); ax.set_ylabel("Severity")
        ax.set_title("Priority Matrix"); ax.set_xlim(0, 1.1); ax.set_ylim(0, 1.1)
        return self._save(fig, "priority_matrix.png")

    def plot_resource_forecast(self, resource_plan) -> str:
        names = [p.resource_type for p in resource_plan.projections]
        current = [p.current_assumed_count for p in resource_plan.projections]
        needed = [p.peak_projected_need for p in resource_plan.projections]
        x = np.arange(len(names))
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.bar(x - 0.2, current, width=0.4, label="current", color="#94a3b8")
        ax.bar(x + 0.2, needed, width=0.4, label="peak projected need", color="#2563eb")
        ax.set_xticks(x); ax.set_xticklabels(names, rotation=20, ha="right", fontsize=8)
        ax.legend(fontsize=8); ax.set_title("Resource Forecast: Current vs. Peak Need")
        return self._save(fig, "resource_forecast.png")

    def plot_alert_dashboard(self, alerts) -> str:
        counts = {"critical": 0, "warning": 0, "info": 0}
        for a in alerts:
            counts[a.severity.value] += 1
        fig, ax = plt.subplots(figsize=(6, 4))
        colors = {"critical": "#dc2626", "warning": "#f59e0b", "info": "#2563eb"}
        ax.bar(list(counts.keys()), list(counts.values()), color=[colors[k] for k in counts])
        ax.set_ylabel("Alert count"); ax.set_title("Alert Dashboard")
        return self._save(fig, "alert_dashboard.png")

    def plot_confidence_gauge(self, confidence_report) -> str:
        score = confidence_report.decision_confidence_score
        fig, ax = plt.subplots(figsize=(6, 3.5), subplot_kw={"projection": "polar"})
        theta = np.linspace(np.pi, 0, 100)
        ax.plot(theta, [1] * 100, color="lightgray", linewidth=20, solid_capstyle="round")
        needle_theta = np.pi * (1 - score / 100)
        ax.plot([needle_theta, needle_theta], [0, 1], color="#2563eb", linewidth=3)
        ax.set_theta_zero_location("W"); ax.set_theta_direction(-1)
        ax.set_thetamin(0); ax.set_thetamax(180)
        ax.set_yticks([]); ax.set_xticks([])
        ax.set_title(f"Decision Confidence: {score:.0f}/100")
        return self._save(fig, "confidence_gauge.png")

    def plot_decision_flow(self) -> str:
        steps = ["Forecast", "Capacity/Risk\nAssessment", "Scenario\nEvaluation", "Recommendation\nGeneration", "Priority\nRanking", "Policy\nCheck", "Decision\nOutput"]
        fig, ax = plt.subplots(figsize=(12, 2.5))
        for i, step in enumerate(steps):
            ax.add_patch(plt.Rectangle((i * 2, 0), 1.6, 1, facecolor="#2563eb", alpha=0.15, edgecolor="#2563eb"))
            ax.text(i * 2 + 0.8, 0.5, step, ha="center", va="center", fontsize=8)
            if i < len(steps) - 1:
                ax.annotate("", xy=(i * 2 + 2, 0.5), xytext=(i * 2 + 1.6, 0.5), arrowprops=dict(arrowstyle="->", color="gray"))
        ax.set_xlim(-0.5, len(steps) * 2); ax.set_ylim(-0.5, 1.5)
        ax.axis("off"); ax.set_title("Decision Intelligence Flow")
        return self._save(fig, "decision_flow.png")

    def plot_operational_heatmap(self, occupancy_forecast, admissions_forecast) -> str:
        matrix = np.array([occupancy_forecast.point_forecast, admissions_forecast.point_forecast])
        row_min = matrix.min(axis=1, keepdims=True)
        row_range = matrix.max(axis=1, keepdims=True) - row_min
        normalized = (matrix - row_min) / (row_range + 1e-9)
        fig, ax = plt.subplots(figsize=(10, 3))
        im = ax.imshow(normalized, cmap="YlOrRd", aspect="auto")
        ax.set_yticks([0, 1]); ax.set_yticklabels(["occupancy", "admissions"])
        ax.set_xticks(range(len(occupancy_forecast.dates))); ax.set_xticklabels(occupancy_forecast.dates, rotation=90, fontsize=6)
        fig.colorbar(im, ax=ax, shrink=0.6, label="relative level")
        ax.set_title("Operational Heatmap")
        return self._save(fig, "operational_heatmap.png")
