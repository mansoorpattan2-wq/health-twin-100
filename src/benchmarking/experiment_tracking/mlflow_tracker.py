"""
Experiment Tracking (Module 8).

Design rationale
-----------------
MLflow is used with a local filesystem tracking URI (`mlruns/` under the
configured path) rather than a remote tracking server, consistent with
the modular-monolith, no-premature-infrastructure decision made in
Master Prompt 1 — a future move to a remote MLflow server changes only
the tracking URI, not any calling code, since this module is the only
place that URI is configured.

Every run logs the full reproducibility chain established across all
four phases: Phase 1's processed-dataset version, Phase 2's feature-set
version, this phase's model name/version/hyperparameters, evaluation
metrics per horizon, runtime, and random seed — so any benchmark result
can be traced back to the exact data and code that produced it, the same
principle behind Phase 1/2's metadata sidecars, applied here to model
training runs specifically.
"""

from __future__ import annotations

from pathlib import Path

import mlflow

from src.utils.exceptions import ExperimentTrackingError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


class MLflowExperimentTracker:
    """Thin wrapper around MLflow for consistent experiment logging across every benchmarked model."""

    def __init__(self, tracking_dir: str | Path, experiment_name: str = "healthtwin_forecast_benchmark"):
        self.tracking_dir = Path(tracking_dir).resolve()
        self.tracking_dir.mkdir(parents=True, exist_ok=True)
        # MLflow 3.x puts the plain filesystem store ("file:...") into maintenance mode with no
        # further updates; a local SQLite backend is the recommended lightweight replacement and
        # still requires no external database service, consistent with the modular-monolith,
        # no-premature-infrastructure decision (Master Prompt 1) — just a single local .db file.
        db_path = self.tracking_dir / "mlflow.db"
        mlflow.set_tracking_uri(f"sqlite:///{db_path}")
        try:
            mlflow.set_experiment(experiment_name)
        except Exception as exc:  # noqa: BLE001
            raise ExperimentTrackingError(f"Failed to set MLflow experiment '{experiment_name}': {exc}") from exc

    def log_run(
        self,
        model_name: str,
        model_version: str,
        dataset_version: str,
        feature_version: str,
        params: dict,
        metrics: dict[str, float],
        runtime_seconds: float,
        random_seed: int,
        tags: dict | None = None,
    ) -> str:
        """Logs one model's benchmark run and returns the MLflow run ID."""
        try:
            with mlflow.start_run(run_name=f"{model_name}_{model_version}") as run:
                mlflow.set_tags({
                    "model_name": model_name,
                    "dataset_version": dataset_version,
                    "feature_version": feature_version,
                    **(tags or {}),
                })
                mlflow.log_param("model_version", model_version)
                mlflow.log_param("random_seed", random_seed)
                for k, v in params.items():
                    try:
                        mlflow.log_param(k, v)
                    except Exception:  # noqa: BLE001 — some param values (e.g. nested dicts) aren't loggable; skip rather than fail the run
                        logger.warning(f"mlflow: could not log param '{k}'", extra={"stage": "experiment_tracking"})
                for k, v in metrics.items():
                    if v is not None:
                        mlflow.log_metric(k, float(v))
                mlflow.log_metric("runtime_seconds", runtime_seconds)
                return run.info.run_id
        except Exception as exc:  # noqa: BLE001
            raise ExperimentTrackingError(f"Failed to log MLflow run for {model_name}: {exc}") from exc

    def get_tracking_uri(self) -> str:
        return mlflow.get_tracking_uri()
