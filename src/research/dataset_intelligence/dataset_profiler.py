"""
Dataset Intelligence (Module 1).

Design rationale
-----------------
This is the entry point of ForecastLab AI: before any statistical lab
runs, we need to know whether the series is even well-formed enough to
support the diagnostics that follow (e.g., STL decomposition needs a
minimum number of full seasonal cycles; ADF/KPSS need a minimum sample
size to be reliable). Dataset Intelligence answers "can this data even be
analyzed reliably?" — a distinct question from Phase 1's raw-data
validation (is the *source* trustworthy?) and Phase 2's feature validation
(are the *engineered columns* usable?). Here the lens is specifically
time-series adequacy: coverage, sampling regularity, and completeness
from a forecasting standpoint.

The Dataset Health Score is deliberately a *different* composite from
Phase 1's Data Quality Score — it is scoped to what forecasting research
specifically needs (frequency regularity, historical depth, timestamp
completeness), not general data cleanliness, even though the two overlap.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.utils.exceptions import InsufficientDataError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class DatasetIntelligenceReport:
    observation_count: int
    historical_coverage_days: int
    sampling_interval_days: float
    detected_frequency: str
    missing_timestamp_count: int
    duplicate_timestamp_count: int
    completeness_ratio: float
    coverage_score: float
    target_distribution_summary: dict[str, dict[str, float]]
    missing_value_summary: dict[str, float]
    null_heatmap: dict[str, list[int]]  # column -> list of 0/1 per row (1 = missing)
    dataset_health_score: float
    health_subscores: dict[str, float]

    def to_dict(self) -> dict:
        return {
            "observation_count": self.observation_count,
            "historical_coverage_days": self.historical_coverage_days,
            "sampling_interval_days": self.sampling_interval_days,
            "detected_frequency": self.detected_frequency,
            "missing_timestamp_count": self.missing_timestamp_count,
            "duplicate_timestamp_count": self.duplicate_timestamp_count,
            "completeness_ratio": round(self.completeness_ratio, 4),
            "coverage_score": round(self.coverage_score, 4),
            "target_distribution_summary": self.target_distribution_summary,
            "missing_value_summary": {k: round(v, 4) for k, v in self.missing_value_summary.items()},
            "dataset_health_score": round(self.dataset_health_score, 4),
            "health_subscores": {k: round(v, 4) for k, v in self.health_subscores.items()},
        }

    def to_markdown(self) -> str:
        lines = [
            "# Dataset Intelligence Report",
            "",
            f"**Dataset Health Score: {self.dataset_health_score:.1%}**",
            "",
            "## Coverage",
            "",
            f"- Observations: {self.observation_count}",
            f"- Historical coverage: {self.historical_coverage_days} days",
            f"- Sampling interval: {self.sampling_interval_days:.2f} days",
            f"- Detected frequency: {self.detected_frequency}",
            f"- Missing timestamps: {self.missing_timestamp_count}",
            f"- Duplicate timestamps: {self.duplicate_timestamp_count}",
            f"- Completeness ratio: {self.completeness_ratio:.1%}",
            f"- Coverage score: {self.coverage_score:.1%}",
            "",
            "## Health Subscores",
            "",
        ]
        for dim, score in self.health_subscores.items():
            lines.append(f"- {dim.replace('_', ' ').capitalize()}: {score:.1%}")
        lines += ["", "## Target Distribution Summary", ""]
        for col, stats in self.target_distribution_summary.items():
            stat_str = ", ".join(f"{k}={v:.3f}" for k, v in stats.items())
            lines.append(f"- **{col}**: {stat_str}")
        lines += ["", "## Missing Value Summary", ""]
        for col, pct in self.missing_value_summary.items():
            lines.append(f"- {col}: {pct:.1%} missing")
        return "\n".join(lines)


class DatasetIntelligenceEngine:
    """Profiles a time-indexed DataFrame for forecast-research adequacy."""

    def __init__(self, date_column: str, target_columns: list[str]):
        self.date_column = date_column
        self.target_columns = target_columns

    def profile(self, df: pd.DataFrame) -> DatasetIntelligenceReport:
        with StageTimer(logger, "dataset_intelligence") as timer:
            if df.empty:
                raise InsufficientDataError("Cannot profile an empty DataFrame")
            if self.date_column not in df.columns:
                raise InsufficientDataError(f"Date column '{self.date_column}' not present")

            dt = pd.to_datetime(df[self.date_column], errors="coerce")
            valid_dates = dt.dropna().sort_values()

            observation_count = len(df)
            historical_coverage_days = (
                int((valid_dates.max() - valid_dates.min()).days) if len(valid_dates) >= 2 else 0
            )
            sampling_interval = float(valid_dates.diff().dt.days.dropna().median()) if len(valid_dates) >= 2 else float("nan")
            detected_frequency = self._detect_frequency(sampling_interval)

            missing_timestamps = int(dt.isna().sum())
            duplicate_timestamps = int(dt.duplicated().sum())

            expected_days = historical_coverage_days + 1 if historical_coverage_days > 0 else observation_count
            completeness_ratio = min(1.0, len(valid_dates.unique()) / expected_days) if expected_days > 0 else 0.0
            coverage_score = completeness_ratio  # coverage IS completeness from a calendar standpoint here

            target_distribution_summary = self._distribution_summary(df)
            missing_value_summary = {col: float(df[col].isna().mean()) for col in df.columns}
            null_heatmap = {col: df[col].isna().astype(int).tolist() for col in df.columns}

            health_subscores = self._health_subscores(
                completeness_ratio, missing_timestamps, duplicate_timestamps,
                missing_value_summary, observation_count,
            )
            overall_health = float(np.mean(list(health_subscores.values()))) if health_subscores else 0.0

            report = DatasetIntelligenceReport(
                observation_count=observation_count,
                historical_coverage_days=historical_coverage_days,
                sampling_interval_days=sampling_interval,
                detected_frequency=detected_frequency,
                missing_timestamp_count=missing_timestamps,
                duplicate_timestamp_count=duplicate_timestamps,
                completeness_ratio=completeness_ratio,
                coverage_score=coverage_score,
                target_distribution_summary=target_distribution_summary,
                missing_value_summary=missing_value_summary,
                null_heatmap=null_heatmap,
                dataset_health_score=overall_health,
                health_subscores=health_subscores,
            )
            timer.rows_processed = observation_count
            return report

    def _detect_frequency(self, sampling_interval: float) -> str:
        if np.isnan(sampling_interval):
            return "unknown"
        if sampling_interval == 1:
            return "daily"
        if sampling_interval == 7:
            return "weekly"
        return f"irregular (~{sampling_interval:.1f}-day median interval)"

    def _distribution_summary(self, df: pd.DataFrame) -> dict[str, dict[str, float]]:
        summary = {}
        for col in self.target_columns:
            if col not in df.columns:
                continue
            series = df[col].dropna()
            if series.empty:
                continue
            summary[col] = {
                "mean": float(series.mean()),
                "std": float(series.std()),
                "min": float(series.min()),
                "max": float(series.max()),
                "median": float(series.median()),
            }
        return summary

    def _health_subscores(
        self,
        completeness_ratio: float,
        missing_timestamps: int,
        duplicate_timestamps: int,
        missing_value_summary: dict[str, float],
        observation_count: int,
    ) -> dict[str, float]:
        timestamp_integrity = 1.0 - min(1.0, (missing_timestamps + duplicate_timestamps) / max(1, observation_count))
        value_completeness = 1.0 - float(np.mean(list(missing_value_summary.values()))) if missing_value_summary else 0.0
        depth_score = min(1.0, observation_count / 365)  # a full year is treated as "adequate" depth
        return {
            "timestamp_integrity": timestamp_integrity,
            "value_completeness": value_completeness,
            "calendar_completeness": completeness_ratio,
            "historical_depth": depth_score,
        }
