"""
Forecast Reliability Center (Module 12).

Design rationale
-----------------
Operates directly on the pooled actual/predicted arrays and per-fold MAE
list already produced by the Validation Engine (Module 5) — it computes
no new forecasts itself, only analyzes the reliability of forecasts
already made, consistent with the "reporting layers analyze, not
recompute" principle used throughout this project (Phase 2's lineage,
Phase 3's readiness/strategy engines).

**Calibration** is only assessed for models that natively support
confidence intervals (`supports_confidence_intervals`); rather than
requiring per-fold interval bounds to be threaded through the Validation
Engine (a real scoping simplification, documented here rather than
silently), calibration is approximated using a normal-distribution
assumption on the pooled residuals — this is an approximation, and the
report says so explicitly, rather than presenting it as an exact
empirical calibration curve.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import stats

from src.benchmarking.validation.walk_forward import HorizonResult
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ReliabilityReport:
    model_name: str
    horizon: int
    residual_mean: float
    residual_std: float
    residual_skewness: float
    residual_kurtosis: float
    rolling_error_trend: list[float]  # fold-by-fold MAE, in chronological order
    error_trend_direction: str
    calibration_summary: str
    prediction_stability_cv: float

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name, "horizon": self.horizon,
            "residual_mean": round(self.residual_mean, 4), "residual_std": round(self.residual_std, 4),
            "residual_skewness": round(self.residual_skewness, 4), "residual_kurtosis": round(self.residual_kurtosis, 4),
            "rolling_error_trend": [round(v, 4) for v in self.rolling_error_trend],
            "error_trend_direction": self.error_trend_direction,
            "calibration_summary": self.calibration_summary,
            "prediction_stability_cv": round(self.prediction_stability_cv, 4),
        }

    def to_markdown(self) -> str:
        return "\n".join([
            f"### `{self.model_name}` — {self.horizon}-day horizon",
            "",
            f"- **Residuals:** mean={self.residual_mean:.3f}, std={self.residual_std:.3f}, "
            f"skew={self.residual_skewness:.3f}, kurtosis={self.residual_kurtosis:.3f}",
            f"- **Error trend across folds:** {self.error_trend_direction}",
            f"- **Calibration:** {self.calibration_summary}",
            f"- **Prediction stability (CV):** {self.prediction_stability_cv:.3f}",
            "",
        ])


class ForecastReliabilityCenter:
    """Analyzes residuals, error trends, and (approximate) calibration for a validated model's forecasts."""

    def analyze(
        self, model_name: str, horizon_result: HorizonResult, supports_confidence_intervals: bool,
        nominal_confidence: float = 0.80,
    ) -> ReliabilityReport:
        with StageTimer(logger, "forecast_reliability_center", extra={"model": model_name}) as timer:
            actual = np.array(horizon_result.all_actual)
            predicted = np.array(horizon_result.all_predicted)
            residuals = actual - predicted

            residual_mean = float(residuals.mean())
            residual_std = float(residuals.std())
            residual_skew = float(stats.skew(residuals)) if len(residuals) > 2 else 0.0
            residual_kurtosis = float(stats.kurtosis(residuals)) if len(residuals) > 2 else 0.0

            trend_direction = self._trend_direction(horizon_result.fold_maes)
            calibration_summary = self._calibration(residuals, supports_confidence_intervals, nominal_confidence)

            timer.rows_processed = len(actual)
            return ReliabilityReport(
                model_name=model_name, horizon=horizon_result.horizon,
                residual_mean=residual_mean, residual_std=residual_std,
                residual_skewness=residual_skew, residual_kurtosis=residual_kurtosis,
                rolling_error_trend=horizon_result.fold_maes, error_trend_direction=trend_direction,
                calibration_summary=calibration_summary, prediction_stability_cv=horizon_result.prediction_stability,
            )

    def _trend_direction(self, fold_maes: list[float]) -> str:
        if len(fold_maes) < 3:
            return "insufficient folds to assess a trend"
        x = np.arange(len(fold_maes))
        slope = float(np.polyfit(x, fold_maes, deg=1)[0])
        if abs(slope) < 0.01 * (np.mean(fold_maes) or 1):
            return "stable — no meaningful drift in error across folds"
        return "worsening over time — investigate potential drift" if slope > 0 else "improving over time — later folds show lower error"

    def _calibration(self, residuals: np.ndarray, supports_intervals: bool, nominal_confidence: float) -> str:
        if not supports_intervals:
            return "Not applicable — this model family does not natively produce confidence intervals."
        z = stats.norm.ppf(0.5 + nominal_confidence / 2)
        std = residuals.std()
        empirical_coverage = float(np.mean(np.abs(residuals) <= z * std))
        gap = empirical_coverage - nominal_confidence
        quality = "well-calibrated" if abs(gap) < 0.05 else ("under-confident (intervals too wide)" if gap > 0 else "over-confident (intervals too narrow)")
        return (
            f"Approximate normal-assumption check: a {nominal_confidence:.0%} interval would have captured "
            f"~{empirical_coverage:.1%} of observed residuals ({quality}). This is an approximation based on "
            f"pooled residual spread, not an exact empirical calibration curve from per-fold interval bounds."
        )
