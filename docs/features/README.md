# HealthTwin AI — Phase 2: Feature Intelligence Platform

This module transforms Phase 1's trusted processed data into a versioned,
validated, documented feature dataset — a lightweight **Feature Store**,
not a one-shot feature-engineering script. No forecasting models are
trained here; that is Phase 4 (Model Benchmark Suite).

## Platform Flow

```
Processed Data (Phase 1 output)
    │
    ▼
Feature Registry            (every generated feature registered with full metadata)
    │
    ▼
Feature Validation           (missing/infinite/constant/duplicate/correlation/leakage checks)
    │
    ▼
Feature Versioning           (checksum + registry + pipeline + source-dataset version)
    │
    ▼
Feature Store                (versioned, queryable, filesystem-backed)
    │
    ▼
Training Pipeline (Phase 4 — out of scope here)
```

This is the corrected architecture (vs. a naive "Processed Data ->
Feature Engineering" one-shot transform) requested for this phase — the
Feature Registry and Feature Store are durable platform components a
training pipeline queries later, in the spirit of Feast/Tecton/Uber
Michelangelo at a lightweight, filesystem-backed scale.

## The Ten Engines, and Where They Live

| Engine | Module | Responsibility |
|---|---|---|
| 1. Feature Registry | `registry/feature_registry.py` | Central catalog of every `FeatureDefinition` (name, formula, business meaning, dependencies, version, tags, etc.); exports JSON + Markdown |
| 2. Time Series Feature Generators | `generators/lag_features.py`, `rolling_features.py`, `ewma_features.py`, `trend_features.py` | Lags, rolling stats, EWMA, trend slope, growth rate, acceleration, momentum, volatility, rate of change, rolling z-score, cumulative sum, differences |
| 3. Calendar Intelligence | `generators/calendar_features.py` | Day-of-week, week/month/quarter/year, weekend/month/quarter start-end flags, sin/cos cyclical encoding, configurable holiday hook |
| 4. Statistical Diagnostics | `reports/diagnostics.py` | ACF/PACF, STL-based trend/seasonality strength, ADF + KPSS stationarity tests, distribution summary |
| 5. Feature Validation | `validators/feature_validator.py` | Missing/infinite/constant/near-constant/duplicate/correlation/variance/leakage checks |
| 6. Feature Selection | `selectors/feature_selector.py` | Variance threshold, correlation filtering, mutual information, RFE (given an external estimator); tree-based importance documented as a Phase 4 integration point |
| 7. Feature Versioning | `versioning/feature_versioning.py` | Version ID, checksum, feature count, pipeline/registry/source-dataset versions |
| 8. Feature Lineage | `lineage/lineage.py` | Dependency graph built directly from registered definitions; exports Markdown + Mermaid diagram |
| 9. Feature Quality Score | `reports/quality_score.py` | Weighted composite: completeness, stability, redundancy, interpretability, forecast-utility proxy |
| 10. Feature Documentation | `reports/feature_documentation.py` | Per-feature purpose, business interpretation, formula, dependencies, usage notes, horizon suitability, expected behavior |

Plus the **Feature Store** (`store/feature_store.py`) — the persistence
layer these engines write into, and **`pipelines/feature_pipeline.py`**,
which orchestrates all of the above.

## Anti-Leakage Discipline

Every generator that reads its own target column (rolling stats, EWMA,
trend/dynamics features) shifts the series by one day **before**
computing anything, so no feature for day *t* ever includes day *t*'s own
value. Lag and calendar features don't need this — a lag is defined as
strictly historical, and calendar features derive only from the date,
never the target. The Feature Validator's `data_leakage_risk` rule is a
second line of defense that flags any feature with suspiciously high
correlation to the current-day target, in case a future generator
regresses on this discipline.

## Configuration Guide

All settings live in `configs/feature_engineering_config.yaml`:

- **`paths.processed_data_path`** — point this at Phase 1's processed CSV output.
- **`schema`** — date column, target columns, and a configurable holiday date list.
- **`generators`** — every window/span/period used by every generator (lag windows, rolling windows/stats/quantiles, EWMA spans, trend/momentum/volatility windows, rate-of-change periods, rolling z-score window, difference periods).
- **`validation`** — missing-percentage threshold, near-constant variance threshold, correlation threshold, variance threshold.
- **`selection`** — variance/correlation thresholds, mutual-info top-k, RFE feature count.
- **`quality`** — per-dimension weights and minimum acceptable score.

## Example Execution Flow

```bash
export PYTHONPATH=.

python -c "
from src.feature_engineering.pipelines.feature_pipeline import run_feature_pipeline
result = run_feature_pipeline(
    'configs/feature_engineering_config.yaml',
    source_dataset_version='<phase1-dataset-version>',
)
print(result)
"
```

This will:
1. Load the processed dataset and run every generator, registering each produced feature.
2. Run statistical diagnostics on the raw target columns.
3. Validate the engineered feature columns.
4. Score overall feature quality.
5. Compute versioned metadata and persist the feature set to the Feature Store.
6. Build and export the lineage graph (Markdown + Mermaid).
7. Export the Feature Registry (JSON + Markdown) and per-feature documentation.

**Consuming the result later (e.g., from a training pipeline):**

```python
from src.feature_engineering.store.feature_store import FeatureStore

store = FeatureStore("data/feature_store")
df, metadata = store.load_latest()          # or store.load_version("<version_id>")
```

A training pipeline should always go through the `FeatureStore` — never
re-run the generators directly — the same discipline a real feature store
enforces.

## How to Extend

- **New generator:** implement `BaseFeatureGenerator` (see `base/base_generator.py`), add it to the `generators` list in `FeatureIntelligencePipeline.__init__`. Nothing else changes.
- **New validation rule:** add a `_check_*` method to `FeatureValidator`.
- **New selection strategy:** add a method to `FeatureSelector` returning a `SelectionResult`.
- **New quality dimension:** add a method and a weight field to `FeatureQualityScorer`/`QualityScoreWeights`.

## Running Tests

```bash
export PYTHONPATH=.
python -m pytest tests/feature_engineering/
```

41 unit tests cover every generator, the registry (including version
history), the validator (including the leakage-risk rule), the selector
(all four implemented strategies plus the documented-not-implemented tree
importance method), versioning determinism, the Feature Store's
save/load/list interface, and lineage graph construction/export.
