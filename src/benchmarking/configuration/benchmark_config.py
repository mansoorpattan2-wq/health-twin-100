"""
Configuration for the Forecast Benchmark Suite (Phase 4).

Design rationale
-----------------
Follows the exact typed-dataclass + `from_yaml` pattern established in
Phases 1-3. Kept as its own config rather than folded into
`ResearchConfig` since benchmarking settings (horizons, validation window
strategy, Optuna trial budgets) evolve independently of the statistical
research labs' settings, even though both consume the same processed
dataset and feature store.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.utils.exceptions import BenchmarkConfigurationError


@dataclass
class BenchmarkPathsConfig:
    processed_data_path: str
    feature_store_dir: str = "data/feature_store"
    research_diagnostics_path: str = "reports/forecast_lab/forecast_lab_diagnostics.json"
    reports_dir: str = "reports/benchmark_suite"
    figures_dir: str = "reports/benchmark_suite/figures"
    model_registry_dir: str = "data/model_registry"
    mlflow_tracking_dir: str = "mlruns"
    model_cards_dir: str = "docs/model_cards"


@dataclass
class BenchmarkSchemaConfig:
    date_column: str = "date"
    target_columns: list[str] = field(default_factory=lambda: ["admissions"])


@dataclass
class ValidationSettings:
    horizons: list[int] = field(default_factory=lambda: [7, 14, 30])
    window_strategy: str = "expanding"  # expanding | rolling
    min_train_size: int = 90
    step_size: int = 14  # days between successive walk-forward origins
    seasonal_period: int = 7
    random_state: int = 42


@dataclass
class OptunaSettings:
    n_trials: int = 20
    timeout_seconds: int = 120
    random_state: int = 42


@dataclass
class DeepLearningGateSettings:
    min_history_days_required: int = 730
    min_readiness_score_required: float = 0.70
    allow_experimental_training: bool = False  # if True, trains a labeled-experimental LSTM anyway


@dataclass
class ChampionSelectionWeights:
    accuracy_weight: float = 0.40
    stability_weight: float = 0.20
    interpretability_weight: float = 0.15
    runtime_weight: float = 0.10
    readiness_alignment_weight: float = 0.15


@dataclass
class BenchmarkConfig:
    paths: BenchmarkPathsConfig
    schema: BenchmarkSchemaConfig = field(default_factory=BenchmarkSchemaConfig)
    validation: ValidationSettings = field(default_factory=ValidationSettings)
    optuna: OptunaSettings = field(default_factory=OptunaSettings)
    deep_learning_gate: DeepLearningGateSettings = field(default_factory=DeepLearningGateSettings)
    champion_selection: ChampionSelectionWeights = field(default_factory=ChampionSelectionWeights)
    pipeline_version: str = "1.0.0"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "BenchmarkConfig":
        path = Path(path)
        if not path.exists():
            raise BenchmarkConfigurationError(f"Benchmark Suite config not found: {path}")
        try:
            with path.open("r", encoding="utf-8") as f:
                raw: dict[str, Any] = yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            raise BenchmarkConfigurationError(f"Malformed YAML in {path}: {exc}") from exc

        paths_raw = raw.get("paths")
        if not paths_raw or "processed_data_path" not in paths_raw:
            raise BenchmarkConfigurationError(f"Config {path} must define paths.processed_data_path")

        try:
            return cls(
                paths=BenchmarkPathsConfig(**paths_raw),
                schema=BenchmarkSchemaConfig(**raw.get("schema", {})),
                validation=ValidationSettings(**raw.get("validation", {})),
                optuna=OptunaSettings(**raw.get("optuna", {})),
                deep_learning_gate=DeepLearningGateSettings(**raw.get("deep_learning_gate", {})),
                champion_selection=ChampionSelectionWeights(**raw.get("champion_selection", {})),
                pipeline_version=raw.get("pipeline_version", "1.0.0"),
            )
        except TypeError as exc:
            raise BenchmarkConfigurationError(f"Invalid key in config file {path}: {exc}") from exc
