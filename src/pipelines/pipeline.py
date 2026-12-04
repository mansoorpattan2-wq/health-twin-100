"""
Data Intelligence Pipeline Orchestrator.

Design rationale
-----------------
This module wires the independent stages (ingestion → validation →
quality assessment → profiling → preprocessing → metadata) together in
the order:

    Raw Dataset
        -> Data Ingestion Layer
        -> Schema Validation
        -> Data Quality Assessment
        -> Profiling Engine
        -> Preprocessing Pipeline
        -> Metadata Generation
        -> Versioned Processed Dataset

Quality assessment and profiling both run against the *raw, validated*
data (before preprocessing changes it) so the quality/profile reports
describe the true condition of the source data — exactly the same
transparency argument made in the validation module's docstring. The
processed dataset that preprocessing produces is what gets persisted and
versioned; the raw-data reports are persisted alongside it for audit.

The orchestrator itself contains no business logic — it only sequences
calls to the stage classes and persists their outputs. Every stage raising
an exception stops the pipeline immediately (fail-fast); there is no
"continue on error" mode, since a downstream ML pipeline consuming a
partially-processed dataset silently is a worse outcome than a clearly
failed pipeline run.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.ingestion.ingestion import DataIngestor
from src.metadata.metadata import MetadataGenerator
from src.preprocessing.preprocessing import Preprocessor
from src.profiling.profiling import DataProfiler
from src.quality.quality import DataQualityEngine
from src.utils.config import PipelineConfig
from src.utils.logging_config import bind_run_id, get_logger
from src.validation.validation import DataValidator

logger = get_logger(__name__)


@dataclass
class PipelineRunResult:
    run_id: str
    processed_data_path: str
    validation_report_path: str
    profiling_report_paths: tuple[str, str]
    quality_report_path: str
    metadata_path: str
    dataset_version: str
    overall_quality_score: float


class DataIntelligencePipeline:
    """
    Orchestrates the full Phase 1 data engineering flow for a single input
    file, from raw ingestion through to a versioned, metadata-backed
    processed dataset.
    """

    def __init__(self, config: PipelineConfig):
        self.config = config
        self.ingestor = DataIngestor(config.schema)
        self.validator = DataValidator(config.schema, config.validation)
        self.profiler = DataProfiler(config.schema)
        self.quality_engine = DataQualityEngine(config.schema, config.quality)
        self.preprocessor = Preprocessor(config.schema, config.preprocessing, validation_config=config.validation)
        self.metadata_generator = MetadataGenerator(config.pipeline_version)

    def run(self) -> PipelineRunResult:
        run_id = bind_run_id()
        logger.info("pipeline run starting", extra={"run_id": run_id})

        ingestion_result = self.ingestor.ingest(self.config.paths.input_path)
        raw_df = ingestion_result.dataframe

        validation_report = self.validator.validate(raw_df)
        quality_report = self.quality_engine.score(raw_df, validation_report)
        profile = self.profiler.profile(raw_df)

        processed_df, preprocessing_summary = self.preprocessor.run(raw_df)

        metadata = self.metadata_generator.generate(
            processed_df,
            source_file_checksum=ingestion_result.file_checksum,
            extra={
                "preprocessing_summary": preprocessing_summary.to_dict(),
                "quality_score": quality_report.overall_score,
                "validation_error_count": validation_report.error_count,
                "validation_warning_count": validation_report.warning_count,
            },
        )

        paths = self._persist_outputs(
            processed_df, validation_report, profile, quality_report, metadata
        )

        logger.info(
            "pipeline run complete",
            extra={
                "run_id": run_id,
                "dataset_version": metadata.dataset_version,
                "quality_score": quality_report.overall_score,
            },
        )

        return PipelineRunResult(
            run_id=run_id,
            processed_data_path=paths["processed_data"],
            validation_report_path=paths["validation_report"],
            profiling_report_paths=(paths["profiling_md"], paths["profiling_json"]),
            quality_report_path=paths["quality_report"],
            metadata_path=paths["metadata"],
            dataset_version=metadata.dataset_version,
            overall_quality_score=quality_report.overall_score,
        )

    def _persist_outputs(self, processed_df, validation_report, profile, quality_report, metadata) -> dict[str, str]:
        output_dir = Path(self.config.paths.output_dir)
        reports_dir = Path(self.config.paths.reports_dir)
        metadata_dir = Path(self.config.paths.metadata_dir)
        for d in (output_dir, reports_dir, metadata_dir):
            d.mkdir(parents=True, exist_ok=True)

        version = None  # computed after metadata, but metadata needs no path — safe order below
        processed_path = output_dir / f"processed_{metadata.dataset_version}.csv"
        processed_df.to_csv(processed_path, index=False)

        validation_path = reports_dir / f"validation_report_{metadata.dataset_version}.md"
        validation_path.write_text(validation_report.to_markdown(), encoding="utf-8")

        profiling_md_path = reports_dir / f"profiling_report_{metadata.dataset_version}.md"
        profiling_md_path.write_text(profile.to_markdown(), encoding="utf-8")

        profiling_json_path = reports_dir / f"profiling_report_{metadata.dataset_version}.json"
        import json
        profiling_json_path.write_text(json.dumps(profile.to_dict(), indent=2, default=str), encoding="utf-8")

        quality_path = reports_dir / f"quality_report_{metadata.dataset_version}.md"
        quality_path.write_text(quality_report.to_markdown(), encoding="utf-8")

        metadata_path = metadata_dir / f"metadata_{metadata.dataset_version}.json"
        self.metadata_generator.save(metadata, metadata_path)

        return {
            "processed_data": str(processed_path),
            "validation_report": str(validation_path),
            "profiling_md": str(profiling_md_path),
            "profiling_json": str(profiling_json_path),
            "quality_report": str(quality_path),
            "metadata": str(metadata_path),
        }


def run_pipeline(config_path: str | Path) -> PipelineRunResult:
    """Convenience entry point: load config from YAML and execute the pipeline."""
    config = PipelineConfig.from_yaml(config_path)
    pipeline = DataIntelligencePipeline(config)
    return pipeline.run()
