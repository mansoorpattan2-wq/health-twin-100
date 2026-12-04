"""
Out-of-Sample Prediction Interval Calibration & Uncertainty Quantification (Phase 0.3).

Strictly distinguishes parameter confidence intervals from future-observation prediction intervals
and evaluates intervals solely on out-of-sample walk-forward residuals using:
- Native statistical intervals (where supported, e.g. ARIMA/SARIMA)
- Expanding/rolling out-of-sample split-conformal symmetric quantiles
- Empirical signed residual quantile intervals
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

import numpy as np


@dataclass
class IntervalCalibrationMetrics:
    method: str
    nominal_coverage: float
    empirical_coverage: float
    coverage_gap: float
    average_width: float
    interval_score: float  # Winkler score (lower is better)
    calibration_sample_size: int
    evaluated_sample_size: int
    reliable: bool
    caveat: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def winkler_interval_score(
    actual: np.ndarray,
    lower: np.ndarray,
    upper: np.ndarray,
    alpha: float,
) -> float:
    """Proper scoring rule combining interval width and out-of-bounds miscoverage penalty."""
    width = upper - lower
    under = np.maximum(0.0, lower - actual)
    over = np.maximum(0.0, actual - upper)
    scores = width + (2.0 / alpha) * (under + over)
    return float(np.mean(scores))


def evaluate_rolling_conformal_intervals(
    actual: np.ndarray,
    predicted: np.ndarray,
    nominal_coverage: float = 0.80,
    min_calib: int = 6,
) -> tuple[np.ndarray, np.ndarray, IntervalCalibrationMetrics]:
    """
    Build strictly sequential out-of-sample split-conformal intervals at each point i >= min_calib
    using ONLY past out-of-sample residuals |actual[0..i-1] - predicted[0..i-1]|.
    """
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    abs_err = np.abs(actual - predicted)
    alpha = 1.0 - nominal_coverage

    eval_actual: list[float] = []
    eval_pred: list[float] = []
    lowers: list[float] = []
    uppers: list[float] = []

    for i in range(min_calib, len(actual)):
        calib_pool = abs_err[:i]
        # Finite-sample conformal quantile level: ceil((n + 1)(1 - alpha)) / n
        n = len(calib_pool)
        q_level = min(1.0, float(np.ceil((n + 1) * (1.0 - alpha)) / n))
        radius = float(np.quantile(calib_pool, q_level, method="higher" if q_level < 1.0 else "linear"))
        eval_actual.append(float(actual[i]))
        eval_pred.append(float(predicted[i]))
        lowers.append(float(predicted[i] - radius))
        uppers.append(float(predicted[i] + radius))

    if len(eval_actual) < 3:
        metrics = IntervalCalibrationMetrics(
            method="rolling_oos_conformal",
            nominal_coverage=nominal_coverage,
            empirical_coverage=0.0,
            coverage_gap=-nominal_coverage,
            average_width=0.0,
            interval_score=float("inf"),
            calibration_sample_size=min_calib,
            evaluated_sample_size=len(eval_actual),
            reliable=False,
            caveat="Insufficient out-of-sample origins after warmup calibration pool.",
        )
        return np.array([]), np.array([]), metrics

    y_arr = np.asarray(eval_actual)
    l_arr = np.asarray(lowers)
    u_arr = np.asarray(uppers)
    covered = (y_arr >= l_arr) & (y_arr <= u_arr)
    emp_cov = float(np.mean(covered))
    avg_w = float(np.mean(u_arr - l_arr))
    w_score = winkler_interval_score(y_arr, l_arr, u_arr, alpha=alpha)

    metrics = IntervalCalibrationMetrics(
        method="rolling_oos_conformal",
        nominal_coverage=round(nominal_coverage, 4),
        empirical_coverage=round(emp_cov, 4),
        coverage_gap=round(emp_cov - nominal_coverage, 4),
        average_width=round(avg_w, 4),
        interval_score=round(w_score, 4),
        calibration_sample_size=len(actual) - 1,
        evaluated_sample_size=len(y_arr),
        reliable=len(y_arr) >= 8 and abs(emp_cov - nominal_coverage) <= 0.15,
        caveat=(
            "Sequential split-conformal prediction interval calibrated strictly on prior out-of-sample "
            "walk-forward errors; empirical coverage may under-shoot during structural regime shifts."
        ),
    )
    return l_arr, u_arr, metrics


def evaluate_empirical_quantile_intervals(
    actual: np.ndarray,
    predicted: np.ndarray,
    nominal_coverage: float = 0.80,
    min_calib: int = 6,
) -> IntervalCalibrationMetrics:
    """Evaluate asymmetric signed empirical error quantiles from prior out-of-sample residuals."""
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    signed_err = actual - predicted  # actual = predicted + signed_err
    alpha = 1.0 - nominal_coverage

    eval_y, lows, highs = [], [], []
    for i in range(min_calib, len(actual)):
        pool = signed_err[:i]
        q_lo = float(np.quantile(pool, alpha / 2.0))
        q_hi = float(np.quantile(pool, 1.0 - alpha / 2.0))
        eval_y.append(actual[i])
        lows.append(predicted[i] + q_lo)
        highs.append(predicted[i] + q_hi)

    if len(eval_y) < 3:
        return IntervalCalibrationMetrics(
            method="rolling_empirical_quantile",
            nominal_coverage=nominal_coverage,
            empirical_coverage=0.0,
            coverage_gap=-nominal_coverage,
            average_width=0.0,
            interval_score=float("inf"),
            calibration_sample_size=min_calib,
            evaluated_sample_size=len(eval_y),
            reliable=False,
            caveat="Insufficient out-of-sample residuals for quantile calibration.",
        )

    y_arr = np.asarray(eval_y)
    l_arr = np.asarray(lows)
    u_arr = np.asarray(highs)
    emp_cov = float(np.mean((y_arr >= l_arr) & (y_arr <= u_arr)))
    return IntervalCalibrationMetrics(
        method="rolling_empirical_quantile",
        nominal_coverage=round(nominal_coverage, 4),
        empirical_coverage=round(emp_cov, 4),
        coverage_gap=round(emp_cov - nominal_coverage, 4),
        average_width=round(float(np.mean(u_arr - l_arr)), 4),
        interval_score=round(winkler_interval_score(y_arr, l_arr, u_arr, alpha=alpha), 4),
        calibration_sample_size=len(actual) - 1,
        evaluated_sample_size=len(y_arr),
        reliable=len(y_arr) >= 8 and abs(emp_cov - nominal_coverage) <= 0.15,
        caveat="Rolling asymmetric signed-residual quantiles (accounts for forecast bias).",
    )


def evaluate_native_intervals(
    actual: np.ndarray,
    lower: np.ndarray | None,
    upper: np.ndarray | None,
    nominal_coverage: float = 0.80,
) -> IntervalCalibrationMetrics | None:
    """Evaluate statistical model parametric intervals on out-of-sample observations."""
    if lower is None or upper is None or len(lower) != len(actual) or len(actual) < 3:
        return None
    actual = np.asarray(actual, dtype=float)
    lower = np.asarray(lower, dtype=float)
    upper = np.asarray(upper, dtype=float)
    valid = np.isfinite(lower) & np.isfinite(upper) & np.isfinite(actual)
    if valid.sum() < 3:
        return None
    actual, lower, upper = actual[valid], lower[valid], upper[valid]
    alpha = 1.0 - nominal_coverage
    emp_cov = float(np.mean((actual >= lower) & (actual <= upper)))
    return IntervalCalibrationMetrics(
        method="statistical_native_parametric",
        nominal_coverage=round(nominal_coverage, 4),
        empirical_coverage=round(emp_cov, 4),
        coverage_gap=round(emp_cov - nominal_coverage, 4),
        average_width=round(float(np.mean(upper - lower)), 4),
        interval_score=round(winkler_interval_score(actual, lower, upper, alpha=alpha), 4),
        calibration_sample_size=0,
        evaluated_sample_size=int(len(actual)),
        reliable=abs(emp_cov - nominal_coverage) <= 0.15,
        caveat="Parametric Gaussian prediction interval from statistical state-space/ARIMA covariance (uncalibrated for regime shocks).",
    )
