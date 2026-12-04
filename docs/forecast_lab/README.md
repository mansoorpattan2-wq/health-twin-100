# HealthTwin AI — Phase 3: ForecastLab AI (Statistical Intelligence Layer)

ForecastLab AI sits between Phase 2's Feature Intelligence Platform and
Phase 4's (future) Model Benchmark Suite. It trains no forecasting
models. Its job is to answer, with evidence: is this dataset
forecast-ready, what statistical properties does it have, and which
model families are actually justified for benchmarking next?

## Platform Flow

```
Phase 1 processed data + Phase 2 feature store
        │
        ▼
Dataset Intelligence          (coverage, sampling regularity, health score)
        │
        ▼
Trend / Seasonality / Stationarity / Autocorrelation Labs
        │
        ▼
Change Point Lab   +   Anomaly Lab   +   Distribution Lab
        │
        ▼
Correlation Lab (on Phase 2's engineered features)
        │
        ▼
Forecast Readiness Engine  →  Forecast Strategy Engine
        │
        ▼
Visualization Studio  →  Research Report Generator
```

## Module Map

| Module | Path | What it answers |
|---|---|---|
| 1. Dataset Intelligence | `dataset_intelligence/dataset_profiler.py` | Is the series complete/regular enough to analyze reliably? |
| 2. Trend Lab | `trend_lab/trend_lab.py` | What trend exists, how strong, how persistent, any structural shift? |
| 3. Seasonality Lab | `seasonality_lab/seasonality_lab.py` | Weekly/monthly/annual cycles — which is dominant, at what confidence? |
| 4. Stationarity Lab | `stationarity_lab/stationarity_lab.py` | ADF + KPSS + variance stability → which transform (if any) is justified? |
| 5. Autocorrelation Lab | `autocorrelation_lab/autocorrelation_lab.py` | ACF/PACF, significant lags, memory length, horizon implications |
| 6. Change Point Lab | `change_point_lab/change_point_lab.py` | Structural breaks (via `ruptures` PELT/BinSeg/Window), magnitude, interpretation |
| 7. Anomaly Lab | `anomaly_lab/anomaly_lab.py` | Rolling Z-score + Isolation Forest + residual-based detection, cross-method agreement |
| 8. Correlation Lab | `correlation_lab/correlation_lab.py` | Feature correlation matrix, clustering, VIF-based multicollinearity |
| 9. Distribution Lab | `distribution_lab/distribution_lab.py` | Skew, kurtosis, normality, outliers, first-half-vs-second-half distribution shift |
| 10. Forecast Readiness Engine | `forecast_readiness/readiness_engine.py` | Weighted, 8-dimension composite readiness score with recommendations |
| 11. Forecast Strategy Engine | `strategy_engine/strategy_engine.py` | Evidence-linked recommendation of which model families to benchmark in Phase 4 |
| 12. Visualization Studio | `visualization/visualization_studio.py` | Publication-quality charts for every lab above |
| 13. Research Report Generator | `reporting/research_report.py` | Assembles everything into one Markdown + JSON research report |

## Why This Order

Dataset Intelligence runs first because every later lab assumes a
minimum of data adequacy (e.g., STL needs 3 full seasonal cycles; ADF/KPSS
need a minimum sample size) — if the data can't support a diagnostic, the
relevant lab says so explicitly rather than returning a misleading number.
Readiness and Strategy are synthesis stages that consume every prior
lab's output, never recompute anything themselves. Visualization and
Reporting run last since both are pure presentation over what's already
computed — consistent with the same principle used in Phase 2's
lineage/documentation generators.

## Configuration Guide

All settings live in `configs/research_config.yaml`:

- **`paths`** — Phase 1 processed data path, Phase 2 feature store dir, output dirs for reports/figures/docs.
- **`schema`** — date column and target columns.
- **`diagnostics`** — seasonal period, max ACF lags, stationarity significance level, minimum observations for STL.
- **`change_points`** — detection method (`pelt`/`binseg`/`window`), penalty, minimum segment size.
- **`anomaly`** — rolling window, Z-score thresholds (rolling and residual), Isolation Forest contamination rate, random seed.
- **`correlation`** — high-correlation threshold, VIF threshold, max features considered for VIF (capped for runtime).
- **`readiness`** — per-dimension weights and minimum acceptable score.

## Example Execution Flow

```bash
export PYTHONPATH=.

python -c "
from src.research.pipelines.research_pipeline import run_research_pipeline
result = run_research_pipeline(
    'configs/research_config.yaml',
    feature_store_path='data/feature_store/<version_id>/features.csv',
)
print(result)
"
```

This produces, under `reports/forecast_lab/`:
- `research_report.md` / `research_report.json` — the full narrative report
- `forecast_lab_diagnostics.json` — every lab's raw diagnostic output
- `figures/` — 30 charts (trend, rolling stats, STL decomposition, ACF/PACF, correlation heatmap, anomaly timeline, change points, distribution, readiness radar) across all configured target columns

## Bugs Encountered and Resolved During Validation

1. **`week_of_year` crash on NaT dates** *(surfaced in Phase 2, still relevant to Phase 3's date handling)* — fixed by using a nullable `Int64` dtype.
2. **Correlation Lab clustering: `ValueError: underlying array is read-only`** — recent pandas/NumPy versions can return read-only array views from arithmetic operations; `np.fill_diagonal` requires a writable array. Fixed by explicitly `.copy()`-ing both the DataFrame and its `.values` array before the in-place diagonal fill in `CorrelationLab._cluster_features`.

Both were caught by actually running the pipeline end-to-end against
Phase 1/2's real output, not by code review alone — consistent with the
validation discipline established in Phases 1 and 2.

## Future Integration Points for Phase 4 (Model Benchmark Suite)

- **Strategy Engine → Model Benchmark Suite:** Phase 4 should read `forecast_lab_diagnostics.json`'s `strategy_engine` section and benchmark exactly the `recommended: true` model families first, using the `evidence` field to justify the choice in its own reporting.
- **Stationarity Lab → preprocessing:** Phase 4's per-series preprocessing should apply the `recommended_transformation` from the Stationarity Lab before model fitting, rather than re-deciding this independently.
- **Correlation Lab → linear model baselines:** `multicollinearity_flags` should be excluded (or the Phase 2 `correlation_filter` selector re-applied) before training the Regularized Linear Regression baseline.
- **Change Point Lab → windowing:** Phase 4's walk-forward validation should use a rolling (not expanding) window for any series where `change_point_lab` detected a structural break, per the Master Prompt 2 windowing decision rule.
- **Anomaly Lab → training data weighting:** high-confidence anomalies (agreement_count >= 2) are candidates for down-weighting or exclusion in training folds, subject to human review — never auto-dropped silently.

## Running Tests

```bash
export PYTHONPATH=.
python -m pytest tests/research/
```

26 unit tests cover: dataset intelligence (including empty-data and
missing-column failure paths), trend detection on a constructed
rising-trend series, weekly seasonality detection with an untestable
annual-cycle case, both stationarity tests running together, ACF/PACF
computation, change-point detection on both an obvious level-shift series
and a flat control series, anomaly detection with cross-method agreement
on an injected spike, correlation/clustering on a deliberately redundant
feature pair, distribution diagnostics including outlier detection, and
both the readiness engine's and strategy engine's evidence-based
decision logic (including the deliberately conservative deep-learning
non-recommendation on insufficient history).
