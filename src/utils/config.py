"""
Configuration loading for the HealthTwin AI data platform.

Design rationale
-----------------
Every tunable value (paths, column names, thresholds, preprocessing
switches) lives in a YAML file, never hardcoded in source. Config is
loaded into typed dataclasses (not a raw dict) so that a typo in a config
key fails fast with a clear `ConfigurationError` at load time, rather than
surfacing as a confusing `KeyError` deep inside a pipeline stage.

`PipelineConfig.from_yaml` is the single entry point every module and the
orchestrator should use — no module should read a YAML file directly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.utils.exceptions import ConfigurationError


@dataclass
class PathsConfig:
    input_path: str
    output_dir: str = "data/processed"
    reports_dir: str = "reports"
    log_dir: str = "logs"
    metadata_dir: str = "data/processed/metadata"


@dataclass
class SchemaConfig:
    date_column: str = "date"
    target_columns: list[str] = field(default_factory=lambda: ["admissions"])
    required_columns: list[str] = field(default_factory=list)
    categorical_columns: list[str] = field(default_factory=list)


@dataclass
class ValidationConfig:
    max_null_percentage: float = 0.10
    allow_negative_counts: bool = False
    max_allowed_time_gap_days: int = 3
    duplicate_check_columns: list[str] = field(default_factory=list)
    rate_bounds: dict[str, list[float]] = field(default_factory=lambda: {"occupancy_rate": [0.0, 1.0]})


@dataclass
class PreprocessingConfig:
    missing_value_strategy: str = "ffill"  # one of: ffill, bfill, interpolate, drop, zero
    duplicate_handling: str = "drop_last"  # one of: drop_first, drop_last, keep
    outlier_method: str = "iqr"  # one of: iqr, zscore, none
    outlier_action: str = "flag"  # one of: flag, clip, drop
    outlier_zscore_threshold: float = 3.5
    normalize_features: bool = False
    duplicate_check_columns: list[str] = field(default_factory=list)
    drop_invalid_dates: bool = True
    allow_negative_counts: bool = False
    rate_bounds: dict[str, list[float]] = field(default_factory=lambda: {"occupancy_rate": [0.0, 1.0]})


@dataclass
class QualityConfig:
    completeness_weight: float = 0.25
    consistency_weight: float = 0.20
    validity_weight: float = 0.25
    uniqueness_weight: float = 0.15
    timeliness_weight: float = 0.15
    min_acceptable_score: float = 0.75


@dataclass
class LoggingConfig:
    level: str = "INFO"


@dataclass
class PipelineConfig:
    paths: PathsConfig
    schema: SchemaConfig = field(default_factory=SchemaConfig)
    validation: ValidationConfig = field(default_factory=ValidationConfig)
    preprocessing: PreprocessingConfig = field(default_factory=PreprocessingConfig)
    quality: QualityConfig = field(default_factory=QualityConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    pipeline_version: str = "1.0.0"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "PipelineConfig":
        path = Path(path)
        if not path.exists():
            raise ConfigurationError(f"Configuration file not found: {path}")
        try:
            with path.open("r", encoding="utf-8") as f:
                raw: dict[str, Any] = yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            raise ConfigurationError(f"Malformed YAML in config file {path}: {exc}") from exc

        try:
            paths_raw = raw.get("paths")
            if not paths_raw or "input_path" not in paths_raw:
                raise ConfigurationError(
                    f"Config {path} must define paths.input_path"
                )
            return cls(
                paths=PathsConfig(**paths_raw),
                schema=SchemaConfig(**raw.get("schema", {})),
                validation=ValidationConfig(**raw.get("validation", {})),
                preprocessing=PreprocessingConfig(**raw.get("preprocessing", {})),
                quality=QualityConfig(**raw.get("quality", {})),
                logging=LoggingConfig(**raw.get("logging", {})),
                pipeline_version=raw.get("pipeline_version", "1.0.0"),
            )
        except TypeError as exc:
            raise ConfigurationError(
                f"Invalid key in config file {path}: {exc}"
            ) from exc
