"""
Custom exception hierarchy for the HealthTwin AI data platform.

Design rationale
----------------
A single base exception (`HealthTwinError`) lets calling code catch "any
platform error" without needing to know every specific subtype. Each stage
of the pipeline raises a specific subtype so callers (and logs) can tell
*where* in the pipeline something went wrong without parsing error strings.

These exceptions are meant to be raised with enough context (file path,
column name, expected vs. actual) that a log line alone is enough to
diagnose the failure — never raise a bare exception with no detail.
"""

from __future__ import annotations


class HealthTwinError(Exception):
    """Base exception for all HealthTwin AI data platform errors."""


class ConfigurationError(HealthTwinError):
    """Raised when pipeline configuration is missing, malformed, or invalid."""


class IngestionError(HealthTwinError):
    """Raised when a raw data file cannot be located, read, or parsed."""


class SchemaValidationError(HealthTwinError):
    """Raised when a dataset's columns/types do not match the expected schema."""


class DataValidationError(HealthTwinError):
    """Raised when data fails validation rules (nulls, duplicates, ranges, etc.)."""


class PreprocessingError(HealthTwinError):
    """Raised when a preprocessing step cannot be completed safely."""


class ProfilingError(HealthTwinError):
    """Raised when the profiling engine cannot compute a profile for the data."""


class QualityScoringError(HealthTwinError):
    """Raised when the data quality engine cannot compute a quality score."""


class MetadataError(HealthTwinError):
    """Raised when metadata cannot be generated or persisted."""


# ---------------------------------------------------------------------------
# Phase 2 — Feature Intelligence Platform exceptions
# ---------------------------------------------------------------------------


class FeatureGenerationError(HealthTwinError):
    """Raised when a feature generator cannot compute its output safely."""


class FeatureValidationError(HealthTwinError):
    """Raised when a generated feature set fails a validation rule severe enough to block promotion."""


class FeatureRegistryError(HealthTwinError):
    """Raised when the feature registry cannot register, look up, or export a feature definition."""


class FeatureSelectionError(HealthTwinError):
    """Raised when a feature selection strategy cannot be applied to the given feature set."""


class FeatureVersioningError(HealthTwinError):
    """Raised when a feature dataset version cannot be computed or persisted."""


class FeatureLineageError(HealthTwinError):
    """Raised when feature lineage cannot be constructed or exported."""


class FeatureStoreError(HealthTwinError):
    """Raised when the feature store cannot save, load, or list a versioned feature set."""


# ---------------------------------------------------------------------------
# Phase 3 — ForecastLab AI (Statistical Intelligence Layer) exceptions
# ---------------------------------------------------------------------------


class ResearchConfigurationError(HealthTwinError):
    """Raised when ForecastLab AI configuration is missing, malformed, or invalid."""


class InsufficientDataError(HealthTwinError):
    """Raised when a lab does not have enough observations to compute a reliable diagnostic."""


class DiagnosticComputationError(HealthTwinError):
    """Raised when a statistical diagnostic cannot be computed safely for the given series."""


class VisualizationError(HealthTwinError):
    """Raised when a chart cannot be rendered or saved."""


class ResearchReportError(HealthTwinError):
    """Raised when the research report cannot be assembled or exported."""


# ---------------------------------------------------------------------------
# Phase 4 — Forecast Benchmark Suite exceptions
# ---------------------------------------------------------------------------


class BenchmarkConfigurationError(HealthTwinError):
    """Raised when Benchmark Suite configuration is missing, malformed, or invalid."""


class ModelTrainingError(HealthTwinError):
    """Raised when a forecasting model cannot be fit safely."""


class ModelPredictionError(HealthTwinError):
    """Raised when a fitted model cannot produce a prediction safely."""


class ValidationEngineError(HealthTwinError):
    """Raised when the walk-forward validation engine cannot execute a fold safely."""


class OptimizationError(HealthTwinError):
    """Raised when hyperparameter optimization cannot complete safely."""


class ExperimentTrackingError(HealthTwinError):
    """Raised when experiment tracking cannot log a run safely."""


class ChampionSelectionError(HealthTwinError):
    """Raised when the champion selection engine cannot reach a decision safely."""


class ModelRegistryError(HealthTwinError):
    """Raised when the benchmark model registry cannot save, load, or list a run."""


# ---------------------------------------------------------------------------
# Phase 5 — ExplainX AI (Explainable AI & Model Intelligence Platform) exceptions
# ---------------------------------------------------------------------------


class ExplainabilityConfigurationError(HealthTwinError):
    """Raised when ExplainX AI configuration is missing, malformed, or invalid."""


class ExplanationComputationError(HealthTwinError):
    """Raised when a global, local, or interaction explanation cannot be computed safely."""


class SensitivityAnalysisError(HealthTwinError):
    """Raised when a perturbation/sensitivity experiment cannot be run safely."""


class CounterfactualGenerationError(HealthTwinError):
    """Raised when no valid counterfactual can be found within realistic bounds."""


class DriftAnalysisError(HealthTwinError):
    """Raised when drift/stability diagnostics cannot be computed safely."""


class TrustScoringError(HealthTwinError):
    """Raised when the Trust Engine cannot compute a trust score safely."""


# ---------------------------------------------------------------------------
# Phase 6 — Decision Intelligence Engine exceptions
# ---------------------------------------------------------------------------


class DecisionConfigurationError(HealthTwinError):
    """Raised when Decision Intelligence Engine configuration is missing, malformed, or invalid."""


class CapacityComputationError(HealthTwinError):
    """Raised when capacity intelligence metrics cannot be computed safely."""


class RiskComputationError(HealthTwinError):
    """Raised when a risk score cannot be computed safely."""


class ResourcePlanningError(HealthTwinError):
    """Raised when resource requirements cannot be estimated safely."""


class RecommendationError(HealthTwinError):
    """Raised when a recommendation cannot be generated safely."""


class PolicyEvaluationError(HealthTwinError):
    """Raised when a policy rule cannot be evaluated safely."""


# ---------------------------------------------------------------------------
# Phase 7 — Digital Twin Decision Intelligence Platform exceptions
# ---------------------------------------------------------------------------


class ScenarioDefinitionError(HealthTwinError):
    """Raised when a scenario cannot be constructed, serialized, or loaded safely."""


class SimulationError(HealthTwinError):
    """Raised when the Digital Twin simulation cannot propagate a scenario through the pipeline safely."""


class ImpactAnalysisError(HealthTwinError):
    """Raised when scenario-vs-baseline impact cannot be computed safely."""


class OptimizationRankingError(HealthTwinError):
    """Raised when scenarios cannot be ranked or an optimal strategy cannot be selected safely."""
