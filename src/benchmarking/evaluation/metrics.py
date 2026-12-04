"""
Model Evaluation Metrics (Module 7).

Design rationale
-----------------
Follows the exact metric-selection reasoning from Master Prompt 2's
benchmarking protocol: MAE and RMSE are always computed (robust,
interpretable in-unit); MAPE is computed but flagged unreliable whenever
the actual values include points near zero (a real risk for low-count
metrics like transfers on a quiet day) rather than silently reporting a
misleading huge number; sMAPE is the preferred percentage metric for
low-count series since it is bounded and more symmetric. R² is reported
only for feature-based models where a linear-fit-style interpretation is
meaningful. Prediction stability is a Benchmark-Suite-specific addition:
the coefficient of variation of the model's forecast errors *across
walk-forward origins*, which answers "does this model's accuracy hold up
consistently over time, or does it swing wildly fold to fold" — a
distinct question from average accuracy that the Champion Selection
Engine weighs separately.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class MetricSet:
    mae: float
    rmse: float
    mape: float | None  # None if unreliable (near-zero actuals present)
    mape_unreliable_reason: str | None
    smape: float
    r_squared: float | None  # None if not applicable to this model family
    training_time_seconds: float
    inference_time_seconds: float

    def to_dict(self) -> dict:
        return {
            "mae": round(self.mae, 4),
            "rmse": round(self.rmse, 4),
            "mape": round(self.mape, 4) if self.mape is not None else None,
            "mape_unreliable_reason": self.mape_unreliable_reason,
            "smape": round(self.smape, 4),
            "r_squared": round(self.r_squared, 4) if self.r_squared is not None else None,
            "training_time_seconds": round(self.training_time_seconds, 5),
            "inference_time_seconds": round(self.inference_time_seconds, 5),
        }


def compute_metrics(
    actual: np.ndarray,
    predicted: np.ndarray,
    training_time_seconds: float,
    inference_time_seconds: float,
    compute_r_squared: bool = True,
    near_zero_threshold: float = 1.0,
) -> MetricSet:
    """Computes the full evaluation metric set for one model's predictions against actuals."""
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    errors = actual - predicted

    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors ** 2)))

    near_zero_mask = np.abs(actual) < near_zero_threshold
    if near_zero_mask.any():
        mape = None
        mape_unreliable_reason = (
            f"{int(near_zero_mask.sum())} of {len(actual)} actual value(s) are within "
            f"{near_zero_threshold} of zero, which would make MAPE misleadingly large or undefined"
        )
    else:
        mape = float(np.mean(np.abs(errors / actual)) * 100)
        mape_unreliable_reason = None

    smape = float(
        np.mean(2 * np.abs(errors) / (np.abs(actual) + np.abs(predicted) + 1e-8)) * 100
    )

    r_squared = None
    if compute_r_squared:
        ss_res = float(np.sum(errors ** 2))
        ss_tot = float(np.sum((actual - actual.mean()) ** 2))
        r_squared = 1 - ss_res / ss_tot if ss_tot > 0 else None

    return MetricSet(
        mae=mae, rmse=rmse, mape=mape, mape_unreliable_reason=mape_unreliable_reason,
        smape=smape, r_squared=r_squared,
        training_time_seconds=training_time_seconds, inference_time_seconds=inference_time_seconds,
    )


def compute_prediction_stability(fold_maes: list[float]) -> float:
    """
    Coefficient of variation (std/mean) of MAE across walk-forward folds —
    lower means the model's accuracy is more consistent over time, which
    matters operationally even when average accuracy is similar to a
    less-stable competitor.
    """
    if len(fold_maes) < 2:
        return 0.0
    mean_mae = np.mean(fold_maes)
    if mean_mae == 0:
        return 0.0
    return float(np.std(fold_maes) / mean_mae)
