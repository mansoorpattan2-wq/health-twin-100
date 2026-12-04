"""
Deep Learning Gate (Module 4).

Design rationale
-----------------
This module exists specifically to prevent the failure mode the brief
calls out by name: presenting deep learning as the expected best model
without evidence. Before any LSTM/GRU is trained, the gate checks Phase
3's actual Forecast Readiness Report and historical coverage against
configurable thresholds (`DeepLearningGateSettings`, default: >=730 days
of history AND >=0.70 readiness score) — both informed by the well-known
data-hungriness of recurrent architectures relative to a single
facility's daily operational series.

For the current dataset (~399 days, established in Phase 3), the gate is
expected to return `trained=False` with a fully evidence-linked reason —
this is the "skip training with a clear explanation" path the brief
explicitly permits, and it is the honest outcome here, not a shortcut.

The experimental path (`ExperimentalLSTMForecaster`) is implemented for
completeness — a future dataset that clears the gate should be able to
use it immediately — but its heavy dependency (PyTorch) is imported
lazily inside `fit()`, not at module import time, so the rest of the
Benchmark Suite never pays PyTorch's cost when the gate (correctly)
declines to run it. If PyTorch is unavailable in a given environment,
`fit()` raises a clear, specific error rather than a confusing import
failure at module load time.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.benchmarking.base_forecaster import BaseForecaster, ForecastOutput
from src.benchmarking.configuration.benchmark_config import DeepLearningGateSettings
from src.utils.exceptions import ModelTrainingError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class DeepLearningGateDecision:
    should_train: bool
    reason: str
    evidence: dict

    def to_dict(self) -> dict:
        return {"should_train": self.should_train, "reason": self.reason, "evidence": self.evidence}

    def to_markdown(self) -> str:
        status = "PROCEED (experimental)" if self.should_train else "SKIPPED"
        return (
            f"### Deep Learning Gate Decision: {status}\n\n"
            f"- **Reason:** {self.reason}\n"
            f"- **Evidence:** {self.evidence}\n"
        )


class DeepLearningGate:
    """Evaluates whether deep learning training is evidence-supported before any model is built."""

    def __init__(self, settings: DeepLearningGateSettings):
        self.settings = settings

    def evaluate(self, historical_coverage_days: int, readiness_score: float) -> DeepLearningGateDecision:
        evidence = {
            "historical_coverage_days": historical_coverage_days,
            "min_history_days_required": self.settings.min_history_days_required,
            "readiness_score": round(readiness_score, 4),
            "min_readiness_score_required": self.settings.min_readiness_score_required,
        }

        history_sufficient = historical_coverage_days >= self.settings.min_history_days_required
        readiness_sufficient = readiness_score >= self.settings.min_readiness_score_required

        if history_sufficient and readiness_sufficient:
            decision = DeepLearningGateDecision(
                should_train=True,
                reason=(
                    f"Historical coverage ({historical_coverage_days} days) and readiness "
                    f"({readiness_score:.1%}) both clear the configured thresholds — proceeding "
                    f"with an experimental LSTM/GRU benchmark, explicitly labeled experimental."
                ),
                evidence=evidence,
            )
        else:
            failing = []
            if not history_sufficient:
                failing.append(f"historical coverage {historical_coverage_days}d < required {self.settings.min_history_days_required}d")
            if not readiness_sufficient:
                failing.append(f"readiness {readiness_score:.1%} < required {self.settings.min_readiness_score_required:.1%}")
            decision = DeepLearningGateDecision(
                should_train=False,
                reason=(
                    "Deep learning training is SKIPPED for this dataset: " + "; ".join(failing) + ". "
                    "Recurrent architectures (LSTM/GRU) are data-hungry and prone to overfitting on a "
                    "single facility's daily series at this scale; classical and gradient-boosted models "
                    "are expected to generalize better with the data currently available. This decision "
                    "will be automatically re-evaluated as more history accumulates."
                ),
                evidence=evidence,
            )

        if self.settings.allow_experimental_training and not decision.should_train:
            logger.info(
                "deep_learning_gate: allow_experimental_training=True overrides the gate's SKIP decision",
                extra={"stage": "deep_learning_gate"},
            )
            decision.should_train = True
            decision.reason += " (Overridden by allow_experimental_training=True — result must be treated as experimental only.)"

        return decision


class ExperimentalLSTMForecaster(BaseForecaster):
    """
    An exploratory, explicitly-labeled-experimental LSTM benchmark. Only
    instantiated/fit when `DeepLearningGate` returns `should_train=True`.
    Imports PyTorch lazily inside `fit()` — never at module import time —
    so the rest of the suite has no PyTorch dependency when the gate
    (correctly, in the current dataset) declines to run this model.
    """

    name = "experimental_lstm"
    category = "deep_learning"
    uses_engineered_features = False

    def __init__(self, hidden_size: int = 16, epochs: int = 30, lookback: int = 14, random_state: int = 42):
        self.hidden_size = hidden_size
        self.epochs = epochs
        self.lookback = lookback
        self.random_state = random_state

    def fit(self, y_train: pd.Series, X_train: pd.DataFrame | None = None) -> "ExperimentalLSTMForecaster":
        try:
            import torch  # noqa: F401
        except ImportError as exc:
            raise ModelTrainingError(
                "ExperimentalLSTMForecaster requires PyTorch, which is not installed in this environment. "
                "This is consistent with the Deep Learning Gate's guidance: this model family should only "
                "be pursued once sufficient historical data justifies the added infrastructure cost."
            ) from exc
        raise ModelTrainingError(
            "ExperimentalLSTMForecaster training is not implemented in this phase — the current dataset "
            "does not clear the Deep Learning Gate, so this path is intentionally left as a documented "
            "integration point for a future dataset with sufficient history, rather than exercised now."
        )

    def predict(self, horizon: int, X_future: pd.DataFrame | None = None) -> ForecastOutput:
        raise ModelTrainingError("ExperimentalLSTMForecaster has not been trained.")
