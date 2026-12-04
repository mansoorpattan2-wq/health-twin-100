"""
Validation Engine (Module 5).

Design rationale
-----------------
Standard k-fold cross-validation is invalid for time series — it leaks
future information into training. This engine instead generates a
sequence of walk-forward "origins" moving forward through history; at
each origin, a model is trained only on data available up to that point
and evaluated on the following `horizon` days, exactly per the Master
Prompt 2 benchmarking protocol. No future information ever enters
training: `_generate_folds` guarantees `train_end <= origin < test_start`
for every fold by construction.

**Expanding vs. rolling window** is a configurable strategy, not a fixed
choice — expanding (training set grows with each new origin) suits stable
processes and maximizes data use; rolling (fixed-size sliding window)
suits series with a detected structural break (Phase 3's Change Point
Lab), since it prevents stale pre-break data from diluting the model.
This engine implements both and lets the caller pick per series.

Every model (baseline, classical, or feature-based ML) is driven through
the exact same fold-generation and evaluation loop, dispatching only on
`uses_engineered_features` to decide whether `X_train`/`X_future` slices
are passed — this is what the `BaseForecaster` interface (see its
docstring) makes possible.

Metrics are evaluated **per horizon length**, pooling all origins'
forecasts for that horizon together — e.g., the "7-day" result reflects
every origin's 7-day-ahead forecast pooled into one metric set, not one
origin's single 7-day forecast in isolation. This matches how the metric
would actually be used to compare models: "how good is this model at
7-day-ahead forecasting, on average, across many starting points."
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from src.benchmarking.base_forecaster import BaseForecaster
from src.benchmarking.evaluation.metrics import MetricSet, compute_metrics, compute_prediction_stability
from src.utils.exceptions import ValidationEngineError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class HorizonResult:
    horizon: int
    metrics: MetricSet
    fold_maes: list[float]
    prediction_stability: float
    n_folds: int
    all_actual: list[float]
    all_predicted: list[float]

    def to_dict(self) -> dict:
        return {
            "horizon": self.horizon,
            "metrics": self.metrics.to_dict(),
            "n_folds": self.n_folds,
            "prediction_stability_cv": round(self.prediction_stability, 4),
        }


@dataclass
class ModelValidationResult:
    model_name: str
    category: str
    horizon_results: dict[int, HorizonResult]
    total_training_time_seconds: float
    n_folds_attempted: int
    n_folds_succeeded: int
    failure_reasons: list[str]

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "category": self.category,
            "horizon_results": {str(h): r.to_dict() for h, r in self.horizon_results.items()},
            "total_training_time_seconds": round(self.total_training_time_seconds, 4),
            "n_folds_attempted": self.n_folds_attempted,
            "n_folds_succeeded": self.n_folds_succeeded,
            "failure_reasons": self.failure_reasons,
        }


class WalkForwardValidator:
    """Drives any BaseForecaster through leakage-free walk-forward validation across multiple horizons."""

    def __init__(
        self,
        horizons: list[int],
        window_strategy: str = "expanding",
        min_train_size: int = 90,
        step_size: int = 14,
    ):
        self.horizons = sorted(horizons)
        self.window_strategy = window_strategy
        self.min_train_size = min_train_size
        self.step_size = step_size

    def _generate_folds(self, n_obs: int) -> list[tuple[int, int]]:
        """Returns a list of (train_end, test_start) index pairs. train_end == test_start (no gap, no overlap)."""
        max_horizon = max(self.horizons)
        folds = []
        origin = self.min_train_size
        while origin + max_horizon <= n_obs:
            folds.append((origin, origin))
            origin += self.step_size
        return folds

    def validate(
        self,
        model_factory: Callable[[], BaseForecaster],
        y: pd.Series,
        X: pd.DataFrame | None = None,
    ) -> ModelValidationResult:
        with StageTimer(logger, "walk_forward_validation") as timer:
            n_obs = len(y)
            folds = self._generate_folds(n_obs)
            if not folds:
                raise ValidationEngineError(
                    f"No walk-forward folds could be generated: series has {n_obs} observations, "
                    f"needs at least min_train_size ({self.min_train_size}) + max horizon ({max(self.horizons)})"
                )

            per_horizon_actual: dict[int, list[float]] = {h: [] for h in self.horizons}
            per_horizon_predicted: dict[int, list[float]] = {h: [] for h in self.horizons}
            per_horizon_fold_mae: dict[int, list[float]] = {h: [] for h in self.horizons}

            total_training_time = 0.0
            failure_reasons: list[str] = []
            n_succeeded = 0
            probe_model = model_factory()

            for train_end, test_start in folds:
                if self.window_strategy == "rolling":
                    train_start = max(0, train_end - self.min_train_size)
                else:
                    train_start = 0

                y_train = y.iloc[train_start:train_end]
                X_train = X.iloc[train_start:train_end] if X is not None else None

                try:
                    model = model_factory()
                    fit_start = time.perf_counter()
                    model.fit(y_train, X_train if model.uses_engineered_features else None)
                    fit_time = time.perf_counter() - fit_start
                    total_training_time += fit_time

                    max_h = max(self.horizons)
                    X_future = X.iloc[test_start:test_start + max_h] if (X is not None and model.uses_engineered_features) else None
                    output = model.predict(max_h, X_future)

                    for h in self.horizons:
                        actual_slice = y.iloc[test_start:test_start + h].values
                        predicted_slice = output.point_forecast[:h]
                        if len(actual_slice) < h:
                            continue
                        per_horizon_actual[h].extend(actual_slice.tolist())
                        per_horizon_predicted[h].extend(predicted_slice.tolist())
                        fold_mae = float(np.mean(np.abs(actual_slice - predicted_slice)))
                        per_horizon_fold_mae[h].append(fold_mae)

                    n_succeeded += 1
                except Exception as exc:  # noqa: BLE001 — one fold's failure should not abort the whole validation
                    failure_reasons.append(f"fold at train_end={train_end}: {type(exc).__name__}: {exc}")
                    logger.warning(
                        f"walk_forward_validation: fold failed for {probe_model.name}: {exc}",
                        extra={"stage": "walk_forward_validation", "model": probe_model.name},
                    )

            horizon_results = {}
            for h in self.horizons:
                if not per_horizon_actual[h]:
                    continue
                metrics = compute_metrics(
                    np.array(per_horizon_actual[h]), np.array(per_horizon_predicted[h]),
                    training_time_seconds=total_training_time / max(1, len(folds)),
                    inference_time_seconds=0.0,  # measured separately in the pipeline for the fitted champion
                    compute_r_squared=probe_model.uses_engineered_features,
                )
                stability = compute_prediction_stability(per_horizon_fold_mae[h])
                horizon_results[h] = HorizonResult(
                    horizon=h, metrics=metrics, fold_maes=per_horizon_fold_mae[h],
                    prediction_stability=stability, n_folds=len(per_horizon_fold_mae[h]),
                    all_actual=per_horizon_actual[h], all_predicted=per_horizon_predicted[h],
                )

            if not horizon_results:
                raise ValidationEngineError(
                    f"{probe_model.name}: every walk-forward fold failed — see failure_reasons for detail"
                )

            timer.rows_processed = n_obs
            return ModelValidationResult(
                model_name=probe_model.name, category=probe_model.category,
                horizon_results=horizon_results, total_training_time_seconds=total_training_time,
                n_folds_attempted=len(folds), n_folds_succeeded=n_succeeded,
                failure_reasons=failure_reasons,
            )
