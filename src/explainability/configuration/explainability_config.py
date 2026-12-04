"""
Configuration for ExplainX AI (Phase 5 — Explainable AI & Model Intelligence Platform).

Design rationale
-----------------
Follows the exact typed-dataclass + `from_yaml` pattern established across
Phases 1-4. Kept as its own config since explainability settings
(bootstrap sample counts for ranking stability, perturbation magnitudes,
drift window sizes, trust-score weights) evolve independently of the
benchmarking settings that produced the models being explained.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.utils.exceptions import ExplainabilityConfigurationError


@dataclass
class ExplainabilityPathsConfig:
    processed_data_path: str
    feature_store_dir: str = "data/feature_store"
    benchmark_diagnostics_path: str = "reports/benchmark_suite/benchmark_suite_diagnostics.json"
    research_diagnostics_path: str = "reports/forecast_lab/forecast_lab_diagnostics.json"
    reports_dir: str = "reports/explainability"
    figures_dir: str = "reports/explainability/figures"
    monitoring_dir: str = "data/explainability_monitoring"


@dataclass
class ExplainabilitySchemaConfig:
    date_column: str = "date"
    target_column: str = "admissions"


@dataclass
class GlobalExplainabilitySettings:
    n_bootstrap_samples: int = 15
    bootstrap_fraction: float = 0.8
    top_k_features: int = 15
    random_state: int = 42


@dataclass
class LocalExplainabilitySettings:
    n_local_examples: int = 5


@dataclass
class InteractionSettings:
    top_k_for_interactions: int = 8  # capped: SHAP interaction values are O(features^2) per sample
    max_samples_for_interactions: int = 60


@dataclass
class SensitivitySettings:
    perturbation_fractions: list[float] = field(default_factory=lambda: [-0.20, -0.10, 0.10, 0.20])
    n_curve_points: int = 15


@dataclass
class CounterfactualSettings:
    target_relative_changes: list[float] = field(default_factory=lambda: [-0.15, 0.15])
    max_features_to_change: int = 3
    max_search_steps: int = 50


@dataclass
class DriftSettings:
    early_window_fraction: float = 0.5  # split point between "early" and "late" halves
    psi_warning_threshold: float = 0.10
    psi_critical_threshold: float = 0.25


@dataclass
class TrustScoreWeights:
    model_stability_weight: float = 0.25
    explanation_consistency_weight: float = 0.20
    prediction_confidence_weight: float = 0.20
    data_quality_weight: float = 0.20
    forecast_readiness_weight: float = 0.15
    min_acceptable_score: float = 60.0  # on a 0-100 scale


@dataclass
class ExplainabilityConfig:
    paths: ExplainabilityPathsConfig
    schema: ExplainabilitySchemaConfig = field(default_factory=ExplainabilitySchemaConfig)
    global_explainability: GlobalExplainabilitySettings = field(default_factory=GlobalExplainabilitySettings)
    local_explainability: LocalExplainabilitySettings = field(default_factory=LocalExplainabilitySettings)
    interaction: InteractionSettings = field(default_factory=InteractionSettings)
    sensitivity: SensitivitySettings = field(default_factory=SensitivitySettings)
    counterfactual: CounterfactualSettings = field(default_factory=CounterfactualSettings)
    drift: DriftSettings = field(default_factory=DriftSettings)
    trust: TrustScoreWeights = field(default_factory=TrustScoreWeights)
    pipeline_version: str = "1.0.0"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ExplainabilityConfig":
        path = Path(path)
        if not path.exists():
            raise ExplainabilityConfigurationError(f"ExplainX AI config not found: {path}")
        try:
            with path.open("r", encoding="utf-8") as f:
                raw: dict[str, Any] = yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            raise ExplainabilityConfigurationError(f"Malformed YAML in {path}: {exc}") from exc

        paths_raw = raw.get("paths")
        if not paths_raw or "processed_data_path" not in paths_raw:
            raise ExplainabilityConfigurationError(f"Config {path} must define paths.processed_data_path")

        try:
            return cls(
                paths=ExplainabilityPathsConfig(**paths_raw),
                schema=ExplainabilitySchemaConfig(**raw.get("schema", {})),
                global_explainability=GlobalExplainabilitySettings(**raw.get("global_explainability", {})),
                local_explainability=LocalExplainabilitySettings(**raw.get("local_explainability", {})),
                interaction=InteractionSettings(**raw.get("interaction", {})),
                sensitivity=SensitivitySettings(**raw.get("sensitivity", {})),
                counterfactual=CounterfactualSettings(**raw.get("counterfactual", {})),
                drift=DriftSettings(**raw.get("drift", {})),
                trust=TrustScoreWeights(**raw.get("trust", {})),
                pipeline_version=raw.get("pipeline_version", "1.0.0"),
            )
        except TypeError as exc:
            raise ExplainabilityConfigurationError(f"Invalid key in config file {path}: {exc}") from exc
