"""
Visualization Studio (Module 12).

Design rationale
-----------------
Every chart method takes already-computed diagnostics as input (not raw
data it recomputes) — the Visualization Studio's job is presentation, not
analysis, keeping the labs as the single source of truth for every number
that ends up on a chart. Matplotlib's non-interactive `Agg` backend is
forced at import time since this runs in a headless pipeline context
(no display available); every figure is saved to disk and closed
immediately after, to avoid accumulating open figure handles across a
run that generates dozens of charts.
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.utils.exceptions import VisualizationError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "font.size": 10,
})


class VisualizationStudio:
    """Generates and saves publication-quality diagnostic charts."""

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

    def plot_trend(self, df: pd.DataFrame, date_col: str, column: str) -> str:
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(pd.to_datetime(df[date_col]), df[column], linewidth=1, color="#2563eb")
        ax.set_title(f"Trend — {column}")
        ax.set_xlabel("Date")
        ax.set_ylabel(column)
        fig.autofmt_xdate()
        return self._save(fig, f"trend_{column}.png")

    def plot_rolling_statistics(self, df: pd.DataFrame, date_col: str, column: str, window: int = 7) -> str:
        fig, ax = plt.subplots(figsize=(10, 4))
        dates = pd.to_datetime(df[date_col])
        rolling_mean = df[column].rolling(window).mean()
        rolling_std = df[column].rolling(window).std()
        ax.plot(dates, df[column], linewidth=0.7, alpha=0.4, label="raw", color="gray")
        ax.plot(dates, rolling_mean, linewidth=1.5, label=f"{window}-day rolling mean", color="#2563eb")
        ax.fill_between(dates, rolling_mean - rolling_std, rolling_mean + rolling_std, alpha=0.2, color="#2563eb", label="±1 std")
        ax.set_title(f"Rolling Statistics — {column}")
        ax.legend(loc="upper left", fontsize=8)
        fig.autofmt_xdate()
        return self._save(fig, f"rolling_stats_{column}.png")

    def plot_seasonality(self, df: pd.DataFrame, date_col: str, column: str, period: int = 7) -> str:
        from statsmodels.tsa.seasonal import STL
        series = df[column].dropna().reset_index(drop=True)
        if len(series) < period * 3:
            raise VisualizationError(f"Insufficient data to plot seasonality for {column}")
        stl = STL(series, period=period, robust=True).fit()
        fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True)
        axes[0].plot(stl.trend, color="#2563eb")
        axes[0].set_ylabel("Trend")
        axes[1].plot(stl.seasonal, color="#16a34a")
        axes[1].set_ylabel("Seasonal")
        axes[2].plot(stl.resid, color="#dc2626")
        axes[2].set_ylabel("Residual")
        fig.suptitle(f"STL Decomposition (period={period}) — {column}")
        return self._save(fig, f"seasonality_{column}_p{period}.png")

    def plot_acf_pacf(self, acf_values: list[float], pacf_values: list[float], column: str) -> str:
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        axes[0].stem(range(len(acf_values)), acf_values)
        axes[0].set_title(f"ACF — {column}")
        axes[0].axhline(0, color="black", linewidth=0.5)
        axes[1].stem(range(len(pacf_values)), pacf_values)
        axes[1].set_title(f"PACF — {column}")
        axes[1].axhline(0, color="black", linewidth=0.5)
        return self._save(fig, f"acf_pacf_{column}.png")

    def plot_correlation_heatmap(self, correlation_matrix: dict[str, dict[str, float]], top_n: int = 25) -> str:
        corr_df = pd.DataFrame(correlation_matrix)
        if corr_df.shape[0] > top_n:
            # keep the top_n features with the highest average absolute correlation, for a readable heatmap
            avg_abs_corr = corr_df.abs().mean().sort_values(ascending=False)
            keep = avg_abs_corr.index[:top_n]
            corr_df = corr_df.loc[keep, keep]

        fig, ax = plt.subplots(figsize=(max(8, len(corr_df) * 0.35), max(6, len(corr_df) * 0.35)))
        im = ax.imshow(corr_df.values, cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set_xticks(range(len(corr_df.columns)))
        ax.set_xticklabels(corr_df.columns, rotation=90, fontsize=6)
        ax.set_yticks(range(len(corr_df.index)))
        ax.set_yticklabels(corr_df.index, fontsize=6)
        fig.colorbar(im, ax=ax, shrink=0.8)
        ax.set_title(f"Feature Correlation Heatmap (top {len(corr_df)} by avg |corr|)")
        return self._save(fig, "correlation_heatmap.png")

    def plot_anomaly_timeline(self, df: pd.DataFrame, date_col: str, column: str, anomaly_indices: list[int]) -> str:
        fig, ax = plt.subplots(figsize=(10, 4))
        dates = pd.to_datetime(df[date_col])
        ax.plot(dates, df[column], linewidth=1, color="#2563eb", label=column)
        if anomaly_indices:
            valid_indices = [i for i in anomaly_indices if i < len(df)]
            ax.scatter(dates.iloc[valid_indices], df[column].iloc[valid_indices], color="#dc2626", s=30, zorder=5, label="anomaly")
        ax.set_title(f"Anomaly Timeline — {column}")
        ax.legend(loc="upper left", fontsize=8)
        fig.autofmt_xdate()
        return self._save(fig, f"anomaly_timeline_{column}.png")

    def plot_change_points(self, df: pd.DataFrame, date_col: str, column: str, change_point_indices: list[int]) -> str:
        fig, ax = plt.subplots(figsize=(10, 4))
        dates = pd.to_datetime(df[date_col])
        ax.plot(dates, df[column], linewidth=1, color="#2563eb")
        for idx in change_point_indices:
            if idx < len(dates):
                ax.axvline(dates.iloc[idx], color="#dc2626", linestyle="--", linewidth=1)
        ax.set_title(f"Change Points — {column}")
        fig.autofmt_xdate()
        return self._save(fig, f"change_points_{column}.png")

    def plot_distribution(self, df: pd.DataFrame, column: str) -> str:
        fig, axes = plt.subplots(1, 2, figsize=(10, 4))
        axes[0].hist(df[column].dropna(), bins=30, color="#2563eb", alpha=0.8)
        axes[0].set_title(f"Distribution — {column}")
        axes[1].boxplot(df[column].dropna(), vert=True)
        axes[1].set_title(f"Boxplot — {column}")
        return self._save(fig, f"distribution_{column}.png")

    def plot_readiness_dashboard(self, dimension_scores: dict[str, float], overall_score: float) -> str:
        fig, ax = plt.subplots(figsize=(8, 6), subplot_kw={"projection": "polar"})
        categories = list(dimension_scores.keys())
        values = list(dimension_scores.values())
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        values += values[:1]
        angles += angles[:1]

        ax.plot(angles, values, linewidth=2, color="#2563eb")
        ax.fill(angles, values, alpha=0.25, color="#2563eb")
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels([c.replace("_", " ").title() for c in categories], fontsize=8)
        ax.set_ylim(0, 1)
        ax.set_title(f"Forecast Readiness Dashboard (Overall: {overall_score:.1%})", pad=20)
        return self._save(fig, "readiness_dashboard.png")
