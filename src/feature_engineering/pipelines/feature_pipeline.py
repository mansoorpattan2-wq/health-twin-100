"""
Feature Intelligence Platform — Pipeline Orchestrator.

Design rationale
-----------------
Implements the corrected flow requested for Phase 2:

    Processed Data
        -> Feature Registry        (generators run, definitions registered)
        -> Feature Validation       (engineered columns checked)
        -> Feature Versioning       (versioned metadata computed)
        -> Feature Store            (versioned dataset persisted, queryable)
        -> Training Pipeline        (Phase 4 — out of scope here)

This differs from a naive "Processed Data -> Feature Engineering" pipeline
in one structural way: the Feature Registry and Feature Store are treated
as durable platform components a training pipeline queries later, not as
an intermediate step whose output is immediately consumed and discarded.
Any future consumer (a notebook, a training script, a different model
team) should call `FeatureStore.load_latest()` — never re-run the
generators itself — the same discipline a real feature store enforces.

As in Phase 1, the orchestrator itself holds no business logic — it only
sequences the engines in order and persists their outputs. Fail-fast
applies throughout: this pipeline does not have a "continue past a broken
generator" mode.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.feature_engineering.fe_config import FeatureEngineeringConfig
from src.feature_engineering.generators.calendar_features import CalendarFeatureGenerator
from src.feature_engineering.generators.ewma_features import EWMAFeatureGenerator
from src.feature_engineering.generators.lag_features import LagFeatureGenerator
from src.feature_engineering.generators.rolling_features import RollingStatisticsGenerator
from src.feature_engineering.generators.trend_features import TrendDynamicsGenerator
from src.feature_engineering.lineage.lineage import FeatureLineageBuilder
from src.feature_engineering.reports.diagnostics import StatisticalDiagnosticsEngine
from src.feature_engineering.reports.feature_documentation import FeatureDocumentationGenerator
from src.feature_engineering.reports.quality_score import FeatureQualityScorer
from src.feature_engineering.registry.feature_registry import FeatureRegistry
from src.feature_engineering.selectors.feature_selector import FeatureSelector
from src.feature_engineering.store.feature_store import FeatureStore
from src.feature_engineering.validators.feature_validator import FeatureValidator
from src.feature_engineering.versioning.feature_versioning import FeatureVersioning
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)


@dataclass
class FeaturePipelineResult:
    run_id: str
    feature_store_version: str
    feature_count: int
    row_count: int
    registry_json_path: str
    registry_markdown_path: str
    validation_report_path: str
    quality_report_path: str
    documentation_path: str
    lineage_markdown_path: str
    lineage_mermaid_path: str
    diagnostics_path: str
    feature_store_path: str


class FeatureIntelligencePipeline:
    """Orchestrates the full Phase 2 Feature Intelligence Platform flow."""

    def __init__(self, config: FeatureEngineeringConfig):
        self.config = config
        gen_cfg = config.generators

        self.generators = [
            LagFeatureGenerator(config.schema.target_columns, gen_cfg.lag_windows),
            RollingStatisticsGenerator(
                config.schema.target_columns, gen_cfg.rolling_windows, gen_cfg.rolling_stats, gen_cfg.rolling_quantiles
            ),
            EWMAFeatureGenerator(config.schema.target_columns, gen_cfg.ewma_spans),
            TrendDynamicsGenerator(
                config.schema.target_columns,
                gen_cfg.trend_window,
                gen_cfg.momentum_window,
                gen_cfg.volatility_window,
                gen_cfg.rate_of_change_periods,
                gen_cfg.rolling_zscore_window,
                gen_cfg.difference_periods,
            ),
            CalendarFeatureGenerator(config.schema.date_column, config.schema.holiday_dates),
        ]

        self.registry = FeatureRegistry(registry_version=config.registry_version)
        self.validator = FeatureValidator(config.validation)
        self.selector = FeatureSelector(config.selection)
        self.quality_scorer = FeatureQualityScorer(config.quality)
        self.versioning = FeatureVersioning(config.pipeline_version, config.registry_version)
        self.feature_store = FeatureStore(config.paths.feature_store_dir)
        self.lineage_builder = FeatureLineageBuilder()
        self.documentation_generator = FeatureDocumentationGenerator()
        self.diagnostics_engine = StatisticalDiagnosticsEngine()

    def run(self, source_dataset_version: str = "unknown") -> FeaturePipelineResult:
        run_id = bind_run_id()
        logger.info("feature engineering pipeline starting", extra={"run_id": run_id})

        raw = pd.read_csv(self.config.paths.processed_data_path)
        original_columns = set(raw.columns)

        # --- Feature generation + Feature Registry ---
        df = raw.copy()
        all_definitions = []
        for generator in self.generators:
            result = generator.generate(df)
            df = result.dataframe
            all_definitions.extend(result.definitions)
            self.registry.register_many(result.definitions)
            for w in result.warnings:
                logger.warning(w, extra={"stage": "feature_generation", "generator": generator.name})

        feature_columns = [c for c in df.columns if c not in original_columns]

        # --- Statistical diagnostics (informational, computed on raw target columns) ---
        diagnostics = self.diagnostics_engine.diagnose(raw, self.config.schema.target_columns)

        # --- Feature Validation ---
        primary_target = self.config.schema.target_columns[0] if self.config.schema.target_columns else None
        validation_report = self.validator.validate(df, feature_columns, self.config.schema.target_columns)

        # --- Feature Quality Score ---
        quality_report = self.quality_scorer.score(
            df, feature_columns, all_definitions, validation_report, target_column=primary_target
        )

        # --- Feature Versioning ---
        metadata = self.versioning.generate(
            df,
            feature_names=feature_columns,
            source_dataset_version=source_dataset_version,
            extra={
                "quality_score": quality_report.overall_score,
                "validation_error_count": validation_report.error_count,
                "validation_warning_count": validation_report.warning_count,
            },
        )

        # --- Feature Store ---
        store_path = self.feature_store.save(df, metadata)

        # --- Lineage ---
        lineage_graph = self.lineage_builder.build(self.registry.all_latest())

        paths = self._persist_reports(validation_report, quality_report, all_definitions, lineage_graph, diagnostics)

        logger.info(
            "feature engineering pipeline complete",
            extra={"run_id": run_id, "version": metadata.version_id, "feature_count": len(feature_columns)},
        )

        return FeaturePipelineResult(
            run_id=run_id,
            feature_store_version=metadata.version_id,
            feature_count=len(feature_columns),
            row_count=len(df),
            registry_json_path=paths["registry_json"],
            registry_markdown_path=paths["registry_md"],
            validation_report_path=paths["validation"],
            quality_report_path=paths["quality"],
            documentation_path=paths["documentation"],
            lineage_markdown_path=paths["lineage_md"],
            lineage_mermaid_path=paths["lineage_mermaid"],
            diagnostics_path=paths["diagnostics"],
            feature_store_path=str(store_path),
        )

    def _persist_reports(self, validation_report, quality_report, definitions, lineage_graph, diagnostics) -> dict[str, str]:
        registry_dir = Path(self.config.paths.registry_dir)
        reports_dir = Path(self.config.paths.reports_dir)
        lineage_dir = Path(self.config.paths.lineage_dir)
        docs_dir = Path(self.config.paths.docs_dir)
        for d in (registry_dir, reports_dir, lineage_dir, docs_dir):
            d.mkdir(parents=True, exist_ok=True)

        registry_json_path = self.registry.save_json(registry_dir / "feature_registry.json")
        registry_md_path = self.registry.save_markdown(registry_dir / "feature_registry.md")

        validation_path = reports_dir / "feature_validation_report.md"
        validation_path.write_text(validation_report.to_markdown(), encoding="utf-8")

        quality_path = reports_dir / "feature_quality_report.md"
        quality_path.write_text(quality_report.to_markdown(), encoding="utf-8")

        documentation_path = self.documentation_generator.save(definitions, docs_dir / "feature_documentation.md")

        lineage_md_path = self.lineage_builder.save_markdown(lineage_graph, lineage_dir / "feature_lineage.md")
        lineage_mermaid_path = self.lineage_builder.save_mermaid(lineage_graph, lineage_dir / "feature_lineage.mmd")

        diagnostics_path = reports_dir / "statistical_diagnostics.md"
        diagnostics_lines = ["# Statistical Diagnostics Report", ""]
        for col, diag in diagnostics.items():
            diagnostics_lines.append(diag.to_markdown())
        diagnostics_path.write_text("\n".join(diagnostics_lines), encoding="utf-8")

        import json
        diagnostics_json_path = reports_dir / "statistical_diagnostics.json"
        diagnostics_json_path.write_text(
            json.dumps({col: diag.to_dict() for col, diag in diagnostics.items()}, indent=2, default=str),
            encoding="utf-8",
        )

        return {
            "registry_json": str(registry_json_path),
            "registry_md": str(registry_md_path),
            "validation": str(validation_path),
            "quality": str(quality_path),
            "documentation": str(documentation_path),
            "lineage_md": str(lineage_md_path),
            "lineage_mermaid": str(lineage_mermaid_path),
            "diagnostics": str(diagnostics_path),
        }


def run_feature_pipeline(
    config_path: str | Path, source_dataset_version: str = "unknown"
) -> FeaturePipelineResult:
    """Convenience entry point: load config from YAML and execute the feature pipeline."""
    config = FeatureEngineeringConfig.from_yaml(config_path)
    pipeline = FeatureIntelligencePipeline(config)
    return pipeline.run(source_dataset_version=source_dataset_version)
