"""
Benchmark Model Registry.

Design rationale
-----------------
Persists every model's `ModelValidationResult` (Module 5) plus its
hyperparameters and MLflow run ID to a versioned JSON record on disk —
the same filesystem-backed, swap-in-place-for-a-database pattern used by
Phase 2's Feature Store. This is what lets the Champion Selection Engine
(Module 11) and Research Benchmark Report (Module 14) operate on a
*persisted* benchmark run rather than requiring everything to happen in
one Python process — a future scheduled retraining job can write here,
and a separate reporting job can read from here.
"""

from __future__ import annotations

import inspect
import json
import math
from dataclasses import dataclass
from pathlib import Path

import joblib

from src.benchmarking.base_forecaster import BaseForecaster
from src.benchmarking.baselines.baseline_models import (
    DriftForecaster,
    LastValueForecaster,
    MovingAverageForecaster,
    SeasonalNaiveForecaster,
)
from src.benchmarking.classical.classical_models import (
    ARIMAForecaster,
    ETSForecaster,
    SARIMAForecaster,
)
from src.benchmarking.machine_learning.ml_models import (
    CatBoostForecaster,
    GradientBoostingForecaster,
    LightGBMForecaster,
    LinearRegressionForecaster,
    RandomForestForecaster,
    XGBoostForecaster,
)
from src.utils.exceptions import ModelRegistryError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)

_FORECASTER_CLASSES: dict[str, type[BaseForecaster]] = {
    "last_value": LastValueForecaster,
    "seasonal_naive": SeasonalNaiveForecaster,
    "moving_average": MovingAverageForecaster,
    "drift": DriftForecaster,
    "arima": ARIMAForecaster,
    "sarima": SARIMAForecaster,
    "ets": ETSForecaster,
    "linear_regression": LinearRegressionForecaster,
    "random_forest": RandomForestForecaster,
    "gradient_boosting": GradientBoostingForecaster,
    "xgboost": XGBoostForecaster,
    "lightgbm": LightGBMForecaster,
    "catboost": CatBoostForecaster,
}


def supported_forecaster_names() -> list[str]:
    return sorted(_FORECASTER_CLASSES.keys())


def build_forecaster(
    model_name: str,
    params: dict | None = None,
    seasonal_period: int = 7,
) -> BaseForecaster:
    """Reconstructs any supported baseline, classical, or ML forecaster from its name and logged params."""
    if model_name not in _FORECASTER_CLASSES:
        raise ModelRegistryError(
            f"Unsupported forecaster '{model_name}'. Supported models: {supported_forecaster_names()}"
        )
    cls = _FORECASTER_CLASSES[model_name]
    raw_params = dict(params or {})

    if model_name == "sarima" and "order" in raw_params:
        p, d, q = raw_params.pop("order")
        raw_params.setdefault("p", p)
        raw_params.setdefault("d", d)
        raw_params.setdefault("q", q)
    if model_name == "sarima" and "seasonal_order" in raw_params:
        P, D, Q, s = raw_params.pop("seasonal_order")
        raw_params.setdefault("P", P)
        raw_params.setdefault("D", D)
        raw_params.setdefault("Q", Q)
        raw_params.setdefault("seasonal_period", s)

    accepted = set(inspect.signature(cls.__init__).parameters) - {"self"}
    if "seasonal_period" in accepted and "seasonal_period" not in raw_params:
        raw_params["seasonal_period"] = seasonal_period

    filtered: dict = {}
    for k, v in raw_params.items():
        if k not in accepted:
            continue
        if isinstance(v, float) and math.isnan(v):
            continue
        if v is None and k != "max_depth":
            continue
        filtered[k] = v
    return cls(**filtered)


@dataclass
class BenchmarkRunRecord:
    run_id: str
    model_name: str
    category: str
    params: dict
    validation_result: dict  # ModelValidationResult.to_dict()
    mlflow_run_id: str | None
    dataset_version: str
    feature_version: str
    created_at: str
    target_column: str = "admissions"
    feature_columns: list[str] | None = None
    artifact_path: str | None = None

    def to_dict(self) -> dict:
        return self.__dict__.copy()


class BenchmarkModelRegistry:
    """Filesystem-backed registry of every model's benchmark run and serialized artifacts."""

    def __init__(self, registry_dir: str | Path):
        self.registry_dir = Path(registry_dir)
        self.registry_dir.mkdir(parents=True, exist_ok=True)
        self.artifacts_dir = self.registry_dir / "artifacts"

    def save(self, record: BenchmarkRunRecord) -> Path:
        path = self.registry_dir / f"{record.run_id}_{record.model_name}.json"
        try:
            path.write_text(json.dumps(record.to_dict(), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise ModelRegistryError(f"Failed to persist benchmark run for {record.model_name}: {exc}") from exc
        return path

    def save_model(
        self,
        run_id: str,
        model_name: str,
        model: BaseForecaster,
        target_column: str = "admissions",
    ) -> Path:
        """Persists a fitted BaseForecaster and its feature/parameter metadata via joblib."""
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
        artifact_path = self.artifacts_dir / f"{run_id}_{model_name}_{target_column}.joblib"
        bundle = {
            "run_id": run_id,
            "model_name": model_name,
            "category": model.category,
            "target_column": target_column,
            "params": model.get_params(),
            "feature_columns": getattr(model, "feature_columns", None),
            "model": model,
        }
        try:
            joblib.dump(bundle, artifact_path)
        except Exception as exc:  # noqa: BLE001
            raise ModelRegistryError(f"Failed to serialize model '{model_name}': {exc}") from exc
        return artifact_path

    def load_model(self, artifact_path: str | Path) -> dict:
        path = Path(artifact_path)
        if not path.is_absolute() and not path.exists():
            candidate = self.registry_dir / path
            if candidate.exists():
                path = candidate
        if not path.exists():
            raise ModelRegistryError(f"Model artifact not found at {path}")
        try:
            bundle = joblib.load(path)
        except Exception as exc:  # noqa: BLE001
            raise ModelRegistryError(f"Failed to load model artifact '{path}': {exc}") from exc
        if not isinstance(bundle, dict) or "model" not in bundle:
            raise ModelRegistryError(f"Corrupted model artifact at {path}: missing 'model' key")
        return bundle

    def find_latest_record(self, model_name: str, target_column: str | None = None) -> dict | None:
        """Returns the most recent JSON run record matching `model_name` (and optional `target_column`)."""
        matches: list[dict] = []
        for path in self.registry_dir.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if data.get("model_name") != model_name:
                continue
            if target_column is not None and data.get("target_column") not in (None, target_column):
                continue
            matches.append(data)
        if not matches:
            return None
        matches.sort(key=lambda d: d.get("created_at", ""), reverse=True)
        return matches[0]

    def load_latest_model(self, model_name: str, target_column: str | None = None) -> dict | None:
        """Loads the latest persisted model bundle for `model_name`, or None if no artifact was saved."""
        record = self.find_latest_record(model_name, target_column=target_column)
        if not record or not record.get("artifact_path"):
            return None
        return self.load_model(record["artifact_path"])

    def list_runs(self) -> list[str]:
        return sorted(p.name for p in self.registry_dir.glob("*.json"))

    def load(self, filename: str) -> dict:
        path = self.registry_dir / filename
        if not path.exists():
            raise ModelRegistryError(f"Benchmark run record '{filename}' not found in {self.registry_dir}")
        return json.loads(path.read_text(encoding="utf-8"))
