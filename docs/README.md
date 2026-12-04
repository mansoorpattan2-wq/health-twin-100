# HealthTwin AI — Phase 1: Data Engineering Foundation

This module is the **Data Intelligence Pipeline**: the trusted, versioned
foundation that every downstream ML pipeline (feature engineering,
forecasting, explainability) will consume. It contains no forecasting
models, no dashboard, and no ML training — that is intentional scope
discipline, not an oversight.

## Pipeline Flow

```
Raw Dataset
    │
    ▼
Data Ingestion Layer      (src/ingestion)
    │
    ▼
Schema Validation          (src/validation)
    │
    ▼
Data Quality Assessment    (src/quality)
    │
    ▼
Profiling Engine           (src/profiling)
    │
    ▼
Preprocessing Pipeline      (src/preprocessing)
    │
    ▼
Metadata Generation         (src/metadata)
    │
    ▼
Versioned Processed Dataset
    │
    ▼
ML Feature Store (next phase)
```

Orchestration lives in `src/pipelines/pipeline.py` (`DataIntelligencePipeline`),
which sequences the stages above and persists every output. The orchestrator
contains no business logic of its own — each stage class owns its own rules.

## Module Responsibilities

| Module | Responsibility |
|---|---|
| `src/ingestion` | Reads raw CSV/Excel/Parquet files; checks existence, extension, schema, encoding, emptiness, duplicates; computes a source-file checksum for provenance. Never mutates data. |
| `src/validation` | Runs read-only rule checks (missing values, duplicates, invalid dates, negative counts, categorical cardinality, type mismatches, chronological order, time gaps) and produces a `ValidationReport`. Never mutates data or "fixes" issues — see design rationale in the module docstring. |
| `src/quality` | Computes a weighted, five-dimension Data Quality Score (completeness, consistency, validity, uniqueness, timeliness) from the raw data and its validation report. Produces warnings and recommendations. |
| `src/profiling` | Produces a purely descriptive profile: shape, per-column statistics, cardinality, correlations, time span, sampling frequency, and flagged anomalies (e.g., zero-variance columns). Outputs both JSON and Markdown from the same underlying object. |
| `src/preprocessing` | The **only** module permitted to mutate data: date parsing, sorting/indexing, duplicate handling, type conversion, missing-value handling, outlier handling — every step configurable and logged with before/after counts. |
| `src/metadata` | Generates a versioned metadata sidecar (content checksum, row/column counts, feature list, missing summary, pipeline version) for every processed dataset, and persists it as JSON. |
| `src/pipelines` | Orchestrates the above into a single `run()` call and persists all reports. |
| `src/utils` | Shared logging (`get_logger`, `StageTimer`), configuration loading (`PipelineConfig.from_yaml`), and the custom exception hierarchy. No module should reach for `print()`, hardcode a path, or raise a bare `Exception`. |

## Configuration Guide

All tunable behavior lives in `configs/pipeline_config.yaml`. Key sections:

- **`paths`** — input file location, output directories for processed data, reports, logs, and metadata.
- **`schema`** — the date column, target (numeric) columns, required columns, and categorical columns. Ingestion and validation both read this, so schema is defined once.
- **`validation`** — thresholds: max acceptable null percentage, whether negative counts are allowed, max acceptable time gap in days, and which columns define a "duplicate."
- **`preprocessing`** — missing-value strategy (`ffill`/`bfill`/`interpolate`/`zero`/`drop`), duplicate handling (`drop_first`/`drop_last`/`keep`), outlier method (`iqr`/`zscore`/`none`) and action (`flag`/`clip`/`drop`).
- **`quality`** — per-dimension weights and the minimum acceptable overall score.
- **`logging`** — log level.

To point the pipeline at a different file, change `paths.input_path` — no
code changes are ever required for a new data source, as long as its
schema matches `schema.required_columns`.

## How to Extend the Pipeline

- **New validation rule:** add a `_check_*` method to `DataValidator` returning `list[ValidationIssue]`, and call it from `validate()`. Existing rules are untouched.
- **New preprocessing step:** add a method to `Preprocessor` following the existing pattern (mutate `df`, append to `summary.steps_applied`, record before/after counts in `summary.details`), and call it from `run()` in the desired order.
- **New file format for ingestion:** add a branch in `DataIngestor._read_file` and add the extension to `SUPPORTED_EXTENSIONS`.
- **New quality dimension:** add a method to `DataQualityEngine`, a weight field to `QualityConfig`, and include it in the `subscores`/`weights` dicts in `score()`.
- **Parquet ingestion** is already wired in (`SUPPORTED_EXTENSIONS` includes `.parquet`) as the future-ready path called out in the requirements.

## Example Execution Flow

```bash
# From the repository root, with PYTHONPATH set to include src/
export PYTHONPATH=.

python -c "
from src.pipelines.pipeline import run_pipeline
result = run_pipeline('configs/pipeline_config.yaml')
print(result)
"
```

This will:
1. Ingest `data/raw/sample_operational_data.csv` (configurable).
2. Validate it and produce `reports/validation_report_<version>.md`.
3. Score its quality and produce `reports/quality_report_<version>.md`.
4. Profile it and produce `reports/profiling_report_<version>.md` and `.json`.
5. Preprocess it into a clean, sorted, indexed dataset.
6. Generate and save `data/processed/metadata/metadata_<version>.json`.
7. Persist the processed dataset to `data/processed/processed_<version>.csv`.
8. Write structured JSON logs to `logs/pipeline.log`.

## Running Tests

```bash
export PYTHONPATH=.
python -m pytest
```

32 unit tests cover: successful ingestion, missing file, invalid schema,
encoding fallback, duplicate detection, every validation rule, every
preprocessing strategy, quality scoring on clean vs. dirty data, profiling
diagnostics, and metadata determinism/persistence.

## Design Principles Applied

- **Separation of observation and mutation** — validation, quality scoring, and profiling all read the *raw* data and never change it; preprocessing is the sole mutation point. This means quality/profile reports always reflect the true condition of the source, which matters for audit and for deciding whether a dataset version should be trusted for model training at all.
- **Fail-fast** — ingestion and validation raise on structural problems (missing file, missing required columns, unparseable schema) rather than silently proceeding with corrupted assumptions.
- **Configuration over code** — every threshold and strategy is YAML-driven; no module hardcodes a path, column name, or numeric threshold.
- **Structured, greppable logs** — every stage logs start/finish/runtime/rows-processed/output-location via `StageTimer`, as single-line JSON, correlated by a `run_id` bound once per pipeline execution.
- **Provenance and reproducibility** — every processed dataset carries a metadata sidecar with a content checksum, a source-file checksum, and the pipeline version that produced it, so any dataset on disk can be traced back to exactly how it was made.
