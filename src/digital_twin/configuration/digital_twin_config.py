"""
Configuration for the Digital Twin Decision Intelligence Platform (Phase 7).

Design rationale
-----------------
Follows the exact typed-dataclass + `from_yaml` pattern used across every
prior phase. Cost-per-unit assumptions (nurse-day cost, bed-expansion
cost, emergency response cost) are explicit, named, configurable
constants — the same "real operational policy numbers a facility
administrator sets, not something a model should infer" reasoning
already used for Phase 6's staffing ratios, applied here to cost.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.utils.exceptions import DecisionConfigurationError


@dataclass
class DigitalTwinPathsConfig:
    processed_data_path: str
    feature_store_dir: str = "data/feature_store"
    benchmark_diagnostics_path: str = "reports/benchmark_suite/benchmark_suite_diagnostics.json"
    explainability_diagnostics_path: str = "reports/explainability/explainability_diagnostics.json"
    research_diagnostics_path: str = "reports/forecast_lab/forecast_lab_diagnostics.json"
    decision_engine_config_path: str = "configs/decision_engine_config.yaml"
    scenarios_dir: str = "data/scenarios"
    reports_dir: str = "reports/digital_twin"
    figures_dir: str = "reports/digital_twin/figures"


@dataclass
class CostSettings:
    cost_per_nurse_day: float = 450.0
    cost_per_case_worker_day: float = 350.0
    cost_per_support_staff_day: float = 250.0
    cost_per_expanded_bed_day: float = 800.0
    emergency_response_cost_flat: float = 15000.0
    cost_per_unmet_shortfall_unit: float = 1200.0  # penalty cost per unit of unresolved shortfall (risk/quality cost proxy)


@dataclass
class OptimizationWeights:
    risk_weight: float = 0.25
    cost_weight: float = 0.20
    confidence_weight: float = 0.15
    capacity_weight: float = 0.15
    feasibility_weight: float = 0.15
    policy_compliance_weight: float = 0.10
    rejection_score_threshold: float = 0.35  # scenarios scoring below this are rejected outright


@dataclass
class UncertaintySettings:
    emergency_event_uncertainty_multiplier: float = 1.5
    per_multiplier_uncertainty_gain: float = 0.15  # extra uncertainty per unit of |multiplier - 1|


@dataclass
class DigitalTwinConfig:
    paths: DigitalTwinPathsConfig
    cost: CostSettings = field(default_factory=CostSettings)
    optimization: OptimizationWeights = field(default_factory=OptimizationWeights)
    uncertainty: UncertaintySettings = field(default_factory=UncertaintySettings)
    pipeline_version: str = "1.0.0"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "DigitalTwinConfig":
        path = Path(path)
        if not path.exists():
            raise DecisionConfigurationError(f"Digital Twin config not found: {path}")
        try:
            with path.open("r", encoding="utf-8") as f:
                raw: dict[str, Any] = yaml.safe_load(f) or {}
        except yaml.YAMLError as exc:
            raise DecisionConfigurationError(f"Malformed YAML in {path}: {exc}") from exc

        paths_raw = raw.get("paths")
        if not paths_raw or "processed_data_path" not in paths_raw:
            raise DecisionConfigurationError(f"Config {path} must define paths.processed_data_path")

        try:
            return cls(
                paths=DigitalTwinPathsConfig(**paths_raw),
                cost=CostSettings(**raw.get("cost", {})),
                optimization=OptimizationWeights(**raw.get("optimization", {})),
                uncertainty=UncertaintySettings(**raw.get("uncertainty", {})),
                pipeline_version=raw.get("pipeline_version", "1.0.0"),
            )
        except TypeError as exc:
            raise DecisionConfigurationError(f"Invalid key in config file {path}: {exc}") from exc
