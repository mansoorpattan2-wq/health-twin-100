"""
Configuration for ForecastLab AI (Phase 3 — Statistical Intelligence Layer).

Design rationale
-----------------
Follows the exact pattern established in Phase 1 (`src/utils/config.py`)
and Phase 2 (`src/feature_engineering/fe_config.py`): typed dataclasses
loaded via a single `ResearchConfig.from_yaml` entry point, so a typo in
the YAML fails fast with a clear error rather than a buried `KeyError`.
Kept as its own config (not folded into Phase 1/2 configs) because
research/diagnostic settings (seasonal period, ADF significance level,
anomaly contamination rate) evolve independently of ingestion or feature
generation settings.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.utils.exceptions import ResearchConfigurationError


@dataclass
class ResearchPathsConfig:
    processed_data_path: str
    feature_store_dir: str = "data/feature_store"
    reports_dir: str = "reports/forecast_lab"
    figures_dir: str = "reports/forecast_lab/figures"
    docs_dir: str = "docs/forecast_lab"


@dataclass
class ResearchSchemaConfig:
    date_column: str = "date"
    target_columns: list[str] = field(default_factory=lambda: ["admissions"])


@dataclass
class DiagnosticsSettings:
    seasonal_period: int = 7
    max_acf_lags: int = 30
    stationarity_alpha: float = 0.05
    min_observations_for_stl: int = 21  # 3x seasonal period, minimum for a reliable decomposition


@dataclass
class ChangePointSettings:
    method: str = "pelt"  # pelt | binseg | window
    penalty: float = 10.0
    min_size: int = 7  # minimum days between change points


@dataclass
class AnomalySettings:
    rolling_window: int = 14
    rolling_zscore_threshold: float = 3.0
    isolation_forest_contamination: float = 0.05
    residual_zscore_threshold: float = 3.0
    random_state: int = 42


@dataclass
class CorrelationSettings:
    high_correlation_threshold: float = 0.90
    vif_threshold: float = 10.0
    max_features_for_vif: int = 30  # VIF is O(n^2)-ish; cap for runtime safety


@dataclass
class ReadinessWeights:
    data_quality_weight: float = 0.15
    historical_depth_weight: float = 0.10
    trend_clarity_weight: float = 0.10
    seasonality_strength_weight: float = 0.15
    stationarity_weight: float = 0.15
    missingness_weight: float = 0.15
    feature_richness_weight: float = 0.10
    operational_stability_weight: float = 0.10
    min_acceptable_score: float = 0.65


@dataclass
class ResearchConfig:
    paths: ResearchPathsConfig
    schema: ResearchSchemaConfig = field(default_factory=ResearchSchemaConfig)
    diagnostics: DiagnosticsSettings = field(default_factory=DiagnosticsSettings)
    change_points: ChangePointSettings = field(default_factory=ChangePointSettings)
    anomaly: AnomalySettings = field(default_factory=AnomalySettings)
    correlation: CorrelationSettings = field(default_factory=CorrelationSettings)
    readiness: ReadinessWeights = field(default_factory=ReadinessWeights)
    pipeline_version: str = "1.0.0"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ResearchConfig":
        path = Path(path)
        if not path.exists():
            raise ResearchConfigurationError(f"ForecastLab AI config not found: {path}")
        try:
            with path.open("r", encoding="utf-8") as f:
                raw: dict[str, Any] = yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            raise ResearchConfigurationError(f"Malformed YAML in {path}: {exc}") from exc

        paths_raw = raw.get("paths")
        if not paths_raw or "processed_data_path" not in paths_raw:
            raise ResearchConfigurationError(f"Config {path} must define paths.processed_data_path")

        try:
            return cls(
                paths=ResearchPathsConfig(**paths_raw),
                schema=ResearchSchemaConfig(**raw.get("schema", {})),
                diagnostics=DiagnosticsSettings(**raw.get("diagnostics", {})),
                change_points=ChangePointSettings(**raw.get("change_points", {})),
                anomaly=AnomalySettings(**raw.get("anomaly", {})),
                correlation=CorrelationSettings(**raw.get("correlation", {})),
                readiness=ReadinessWeights(**raw.get("readiness", {})),
                pipeline_version=raw.get("pipeline_version", "1.0.0"),
            )
        except TypeError as exc:
            raise ResearchConfigurationError(f"Invalid key in config file {path}: {exc}") from exc
