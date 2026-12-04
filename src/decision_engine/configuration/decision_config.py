"""
Configuration for the Decision Intelligence Engine (Phase 6).

Design rationale
-----------------
Follows the exact typed-dataclass + `from_yaml` pattern used across every
prior phase. Every threshold that turns a number into an operational
judgment — what counts as "high" capacity stress, how many days ahead
counts as "early" warning, how policy rules trigger — lives here, never
hardcoded in an engine, because these are business/operational decisions
a hospital administrator should be able to tune without touching code
(this is the concrete meaning of "policies must be editable through
configuration files" from Module 9's brief, generalized to every module).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from src.utils.exceptions import DecisionConfigurationError


@dataclass
class DecisionPathsConfig:
    processed_data_path: str
    feature_store_dir: str = "data/feature_store"
    benchmark_diagnostics_path: str = "reports/benchmark_suite/benchmark_suite_diagnostics.json"
    explainability_diagnostics_path: str = "reports/explainability/explainability_diagnostics.json"
    research_diagnostics_path: str = "reports/forecast_lab/forecast_lab_diagnostics.json"
    reports_dir: str = "reports/decision_engine"
    figures_dir: str = "reports/decision_engine/figures"
    dashboard_api_dir: str = "reports/decision_engine/dashboard_api"
    model_registry_dir: str = "data/model_registry"


@dataclass
class DecisionSchemaConfig:
    date_column: str = "date"
    admissions_column: str = "admissions"
    discharges_column: str = "discharges"
    transfers_column: str = "transfers"
    occupancy_column: str = "occupancy_rate"
    forecast_horizons: list[int] = field(default_factory=lambda: [7, 14, 30])


@dataclass
class CapacitySettings:
    total_bed_capacity: int = 60  # assumed facility bed count; occupancy_rate * capacity = occupied beds
    buffer_target_pct: float = 0.15  # desired spare capacity fraction
    stress_warning_threshold: float = 0.85  # occupancy fraction considered "stress"
    stress_critical_threshold: float = 0.95
    trend_window_days: int = 14


@dataclass
class RiskWeights:
    capacity_risk_weight: float = 0.30
    forecast_risk_weight: float = 0.20
    operational_risk_weight: float = 0.20
    staffing_risk_weight: float = 0.15
    resource_risk_weight: float = 0.15
    low_threshold: float = 0.25
    moderate_threshold: float = 0.50
    high_threshold: float = 0.75  # >= this is "critical"


@dataclass
class ResourceSettings:
    patients_per_nurse: float = 4.0
    patients_per_case_worker: float = 12.0
    beds_per_support_staff: float = 8.0
    shortage_buffer_pct: float = 0.10  # recommend adjustment if projected need exceeds current by this much
    current_nurses: float = 12.0
    current_case_workers: float = 4.0
    current_support_staff: float = 6.0


@dataclass
class AlertSettings:
    surge_relative_threshold: float = 0.20  # forecast vs. historical average, relative increase
    slowdown_relative_threshold: float = -0.20
    high_uncertainty_relative_width: float = 0.30  # interval width / point forecast
    trust_decline_threshold: float = 70.0  # Phase 5 trust score floor
    lookahead_days: int = 7


@dataclass
class PriorityWeights:
    risk_weight: float = 0.30
    urgency_weight: float = 0.25
    confidence_weight: float = 0.15
    business_impact_weight: float = 0.20
    operational_cost_weight: float = 0.10  # higher cost slightly lowers priority (cost-aware)


@dataclass
class ConfidenceWeights:
    forecast_confidence_weight: float = 0.25
    trust_score_weight: float = 0.25
    interval_width_weight: float = 0.15
    drift_weight: float = 0.15
    data_quality_weight: float = 0.10
    explainability_stability_weight: float = 0.10
    min_reliable_score: float = 60.0


@dataclass
class DecisionConfig:
    paths: DecisionPathsConfig
    schema: DecisionSchemaConfig = field(default_factory=DecisionSchemaConfig)
    capacity: CapacitySettings = field(default_factory=CapacitySettings)
    risk: RiskWeights = field(default_factory=RiskWeights)
    resources: ResourceSettings = field(default_factory=ResourceSettings)
    alerts: AlertSettings = field(default_factory=AlertSettings)
    priority: PriorityWeights = field(default_factory=PriorityWeights)
    confidence: ConfidenceWeights = field(default_factory=ConfidenceWeights)
    pipeline_version: str = "1.0.0"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "DecisionConfig":
        path = Path(path)
        if not path.exists():
            raise DecisionConfigurationError(f"Decision Engine config not found: {path}")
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
                paths=DecisionPathsConfig(**paths_raw),
                schema=DecisionSchemaConfig(**raw.get("schema", {})),
                capacity=CapacitySettings(**raw.get("capacity", {})),
                risk=RiskWeights(**raw.get("risk", {})),
                resources=ResourceSettings(**raw.get("resources", {})),
                alerts=AlertSettings(**raw.get("alerts", {})),
                priority=PriorityWeights(**raw.get("priority", {})),
                confidence=ConfidenceWeights(**raw.get("confidence", {})),
                pipeline_version=raw.get("pipeline_version", "1.0.0"),
            )
        except TypeError as exc:
            raise DecisionConfigurationError(f"Invalid key in config file {path}: {exc}") from exc
