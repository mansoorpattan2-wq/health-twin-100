"""
Configuration for the Feature Intelligence Platform.

Design rationale
-----------------
Kept as its own config module (mirroring `src/utils/config.py` from Phase
1) rather than folded into `PipelineConfig`, because feature engineering
configuration evolves independently of data-engineering configuration —
adding a new lag window should never require touching ingestion/validation
config, and vice versa. `FeatureEngineeringConfig.from_yaml` is the single
entry point every generator, validator, and selector should receive its
settings through; nothing reads a YAML file directly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.utils.exceptions import ConfigurationError


@dataclass
class FEPathsConfig:
    processed_data_path: str
    registry_dir: str = "reports/feature_registry"
    reports_dir: str = "reports/feature_engineering"
    feature_store_dir: str = "data/feature_store"
    lineage_dir: str = "reports/feature_lineage"
    docs_dir: str = "docs/features"


@dataclass
class FESchemaConfig:
    date_column: str = "date"
    target_columns: list[str] = field(default_factory=lambda: ["admissions"])
    holiday_dates: list[str] = field(default_factory=list)


@dataclass
class GeneratorConfig:
    lag_windows: list[int] = field(default_factory=lambda: [1, 3, 7, 14, 30])
    rolling_windows: list[int] = field(default_factory=lambda: [7, 14, 30])
    rolling_stats: list[str] = field(
        default_factory=lambda: ["mean", "median", "std", "var", "min", "max"]
    )
    rolling_quantiles: list[float] = field(default_factory=lambda: [0.25, 0.75])
    ewma_spans: list[int] = field(default_factory=lambda: [7, 30])
    trend_window: int = 14
    momentum_window: int = 7
    volatility_window: int = 14
    rate_of_change_periods: list[int] = field(default_factory=lambda: [1, 7])
    rolling_zscore_window: int = 14
    difference_periods: list[int] = field(default_factory=lambda: [1, 7])


@dataclass
class ValidationThresholds:
    max_missing_percentage: float = 0.20
    near_constant_variance_threshold: float = 1e-6
    correlation_threshold: float = 0.98
    variance_threshold: float = 1e-8


@dataclass
class SelectionConfig:
    variance_threshold: float = 1e-8
    correlation_threshold: float = 0.95
    mutual_info_top_k: int = 15
    rfe_n_features: int = 10


@dataclass
class QualityScoreWeights:
    completeness_weight: float = 0.25
    stability_weight: float = 0.20
    redundancy_weight: float = 0.20
    interpretability_weight: float = 0.15
    forecast_utility_weight: float = 0.20
    min_acceptable_score: float = 0.70


@dataclass
class FeatureEngineeringConfig:
    paths: FEPathsConfig
    schema: FESchemaConfig = field(default_factory=FESchemaConfig)
    generators: GeneratorConfig = field(default_factory=GeneratorConfig)
    validation: ValidationThresholds = field(default_factory=ValidationThresholds)
    selection: SelectionConfig = field(default_factory=SelectionConfig)
    quality: QualityScoreWeights = field(default_factory=QualityScoreWeights)
    registry_version: str = "1.0.0"
    pipeline_version: str = "1.0.0"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "FeatureEngineeringConfig":
        path = Path(path)
        if not path.exists():
            raise ConfigurationError(f"Feature engineering config not found: {path}")
        try:
            with path.open("r", encoding="utf-8") as f:
                raw: dict[str, Any] = yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            raise ConfigurationError(f"Malformed YAML in {path}: {exc}") from exc

        paths_raw = raw.get("paths")
        if not paths_raw or "processed_data_path" not in paths_raw:
            raise ConfigurationError(f"Config {path} must define paths.processed_data_path")

        try:
            return cls(
                paths=FEPathsConfig(**paths_raw),
                schema=FESchemaConfig(**raw.get("schema", {})),
                generators=GeneratorConfig(**raw.get("generators", {})),
                validation=ValidationThresholds(**raw.get("validation", {})),
                selection=SelectionConfig(**raw.get("selection", {})),
                quality=QualityScoreWeights(**raw.get("quality", {})),
                registry_version=raw.get("registry_version", "1.0.0"),
                pipeline_version=raw.get("pipeline_version", "1.0.0"),
            )
        except TypeError as exc:
            raise ConfigurationError(f"Invalid key in config file {path}: {exc}") from exc
