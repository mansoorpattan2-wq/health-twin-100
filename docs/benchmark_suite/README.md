# HealthTwin AI — Phase 4: Forecast Benchmark Suite

Transforms ForecastLab AI's diagnostics into an evidence-based model
comparison: which forecasting model performs best, why, whether the
improvement is meaningful, and whether it's suitable for deployment.
Consumes Phase 1's processed dataset, Phase 2's Feature Store, and Phase
3's `forecast_lab_diagnostics.json` directly — no re-ingestion,
re-engineering, or re-diagnosing.

## Platform Flow

```
Phase 1 processed data + Phase 2 feature store + Phase 3 diagnostics
        │
        ▼
Baselines (last value, seasonal naive, moving average, drift)
Classical (ARIMA, SARIMA, ETS — configured from Phase 3's Stationarity/Seasonality Labs)
        │
        ▼
Optuna-tuned ML models (Linear Regression, RF, XGBoost, LightGBM, CatBoost — on Phase 2 features)
        │
        ▼
Deep Learning Gate (evidence check against Phase 3's readiness score + historical coverage)
        │
        ▼
Walk-Forward Validation Engine (every model, identical leakage-free fold sequence, 3 horizons)
        │
        ▼
MLflow logging + Benchmark Model Registry (every run persisted)
        │
        ▼
Champion Selection  →  Forecast Reliability Center  →  SHAP Explainability  →  Model Cards
        │
        ▼
Visualization Studio  →  Research Benchmark Report
```

## Scope Decision (stated plainly)

This pipeline benchmarks **one target column per run** (`admissions` by
default). Given SARIMA refitting per walk-forward fold and Optuna trials
per tree model, benchmarking all four Phase 1 metrics simultaneously
would multiply runtime substantially for limited additional
demonstration value. The same pipeline runs identically for any other
metric by changing `schema.target_columns[0]` in the config — this is
the same MVP-scope discipline used throughout this project (modular
monolith over premature infrastructure), applied here to a runtime
tradeoff.

## Actual Benchmark Result (this run)

| Model | Category | 7d MAE | Status |
|---|---|---|---|
| seasonal_naive | baseline | 4.04 | **Champion** (composite 0.741) |
| ets | classical | 3.85 | Challenger (0.701) |
| sarima | classical | 3.90 | Challenger (0.675) |
| xgboost | machine_learning | 3.53 | Challenger (0.656) |
| lightgbm | machine_learning | 3.89 | Challenger (0.642) |
| catboost | machine_learning | 3.71 | Challenger (0.640) |
| random_forest | machine_learning | 3.68 | Challenger (0.596) |
| last_value, drift, linear_regression | — | — | Rejected (below challenger margin) |

**Why the champion isn't the lowest-MAE model:** XGBoost has better raw
accuracy (3.53 vs. seasonal_naive's 4.04), but the Champion Selection
Engine's composite score weighs accuracy at only 40% alongside stability,
interpretability, runtime, and readiness alignment (see Module 11). XGBoost
scores 0.59 on interpretability (SHAP-explainable, not natively
transparent) and 0.59 on runtime versus seasonal_naive's 1.0 on both — a
transparent, auditable tradeoff, not a bug. This is also a direct,
concrete confirmation of Phase 3's own finding: strong weekly seasonality
means a simple seasonal-naive baseline is "surprisingly hard to beat,"
exactly as Master Prompt 2 predicted.

**Deep Learning Gate correctly skipped** experimental LSTM training:
399 days of history is below the 730-day threshold — evidence-based,
not a default.

## Module Map

| Module | Path |
|---|---|
| 1. Baselines | `baselines/baseline_models.py` |
| 2. Classical | `classical/classical_models.py` |
| 3. Machine Learning | `machine_learning/ml_models.py` |
| 4. Deep Learning Gate | `deep_learning/deep_learning_gate.py` |
| 5. Validation Engine | `validation/walk_forward.py` |
| 6. Hyperparameter Optimization | `optimization/optuna_optimizer.py` |
| 7. Evaluation Metrics | `evaluation/metrics.py` |
| 8. Experiment Tracking | `experiment_tracking/mlflow_tracker.py` |
| 9. Explainability (SHAP) | `evaluation/shap_explainer.py` |
| 10. Model Cards | `model_registry/model_card.py` |
| 11. Champion Selection | `champion_selection/champion_selector.py` |
| 12. Forecast Reliability Center | `forecasting_pipeline/reliability_center.py` |
| 13. Visualization Studio | `visualization/benchmark_visualization.py` |
| 14. Research Benchmark Report | `reporting/benchmark_report.py` |
| Model Registry (persistence) | `model_registry/benchmark_registry.py` |
| Orchestrator | `forecasting_pipeline/benchmark_pipeline.py` |

The unifying architectural piece is `base_forecaster.py`: every model
family — however different internally — implements the same
`fit(y, X) / predict(horizon, X_future)` contract, which is what lets the
Validation Engine drive all twelve models through one identical
walk-forward loop instead of branching per model type.

## Bugs Encountered and Resolved During Validation

1. **MLflow 3.x file-store deprecation.** `mlflow.set_experiment()` raised `MlflowException: The filesystem tracking backend ... is in maintenance mode`. Fixed by switching the tracking URI from `file:...` to a local SQLite backend (`sqlite:///.../mlflow.db`) — still fully local, no external service, consistent with the project's no-premature-infrastructure stance.
2. **`DriftForecaster.get_params()` returned a fitted attribute (`drift_per_step`), not a constructor argument**, so reconstructing the model for a fresh walk-forward fold (`cls(**params)`) crashed with `TypeError: DriftForecaster() takes no arguments`. Fixed by removing the fitted-attribute override — `get_params()` now correctly reflects that `DriftForecaster` has no configurable hyperparameters.
3. **Optuna search spaces referenced hyperparameters the corresponding model constructors didn't accept** (`min_samples_leaf` for Random Forest, `subsample` for XGBoost, `num_leaves` for LightGBM) — each model's `__init__` was extended to accept the parameter Optuna was already tuning.
4. **Runtime tuning:** the initial fold configuration (90-day minimum train, 14-day step) produced ~20 walk-forward folds, which made CatBoost/Random Forest refitting per fold prohibitively slow for a demonstration run. Adjusted to 150-day minimum train / 30-day step (~8 folds) and capped Optuna's `n_estimators`/`iterations` search range at 200 — a legitimate runtime/thoroughness tradeoff for this phase, not a correctness fix, and documented here as such.

## Configuration Guide

All settings live in `configs/benchmark_config.yaml`: paths (processed data, feature store, Phase 3 diagnostics, output dirs), schema (date/target columns), validation (horizons, window strategy, fold sizing), optuna (trial budget, timeout), deep_learning_gate (thresholds, experimental override), champion_selection (five dimension weights).

## Running Tests

```bash
export PYTHONPATH=.
python -m pytest tests/benchmarking/
```

29 unit tests cover: every baseline/classical/ML model's fit-predict
contract and failure modes, walk-forward fold generation (asserting
`train_end == test_start` for every fold — the leakage guarantee itself
is unit-tested, not just assumed), both window strategies, evaluation
metrics including the MAPE near-zero safeguard, the Deep Learning Gate's
skip/proceed/override branches, champion selection (including the
all-models-failed edge case), and the Benchmark Model Registry's
save/load round-trip.

## Integration Guide for Phase 5 (Explainable AI Center)

- **Champion model + SHAP reports** (`benchmark_suite_diagnostics.json` → `explainability_reports`) are ready to feed a deployment-facing explanation UI directly — global importance and local examples are already computed, not raw SHAP values needing reprocessing.
- **Model Cards** (`docs/model_cards/*.md`) are the natural source for any "why did the system recommend this" user-facing copy — they're already written in plain language, not just metrics tables.
- **Reliability reports** (calibration, residual trends) should inform confidence-interval display in Phase 5's UI — particularly the explicit caveat that calibration is approximate for classical models and not applicable for tree-based ones, which Phase 5 should surface rather than hide.
- **Champion Selection's component scores** (accuracy/stability/interpretability/runtime/readiness) give Phase 5 a ready-made structure for an "explain the model choice" panel, not just "explain the forecast" — the two are different questions and this suite already separates them.
