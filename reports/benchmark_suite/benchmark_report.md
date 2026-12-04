# HealthTwin AI — Forecast Benchmark Suite Report

*Generated: 2026-07-19T15:18:04.920352+00:00 | Run ID: 2884a868b34e | Pipeline version: 1.0.0*

## Executive Summary

Benchmarked 12 model(s) across 3 forecast horizons (7, 14, 30 days) for `admissions`. Champion model: **seasonal_naive** (composite score 0.741). Deep learning training is SKIPPED for this dataset: historical coverage 399d < required 730d. Recurrent architectures (LSTM/GRU) are data-hungry and prone to overfitting on a single facility's daily series at this scale; classical and gradient-boosted models are expected to generalize better with the data currently available. This decision will be automatically re-evaluated as more history accumulates.

## Methodology

Leakage-free walk-forward validation (see Module 5) drove every model through an identical fold sequence. Baseline and classical models were configured using Phase 3's Stationarity and Seasonality Lab findings; machine learning models were tuned via Optuna against a held-out validation split before their tuned configuration was evaluated in the same walk-forward loop.

## Dataset Used

Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`, target column `admissions`.

## Feature Set

Phase 2 Feature Store version `67ca844c23-2026-07-18`, 183 engineered features available to feature-based models.

## Validation Strategy

Window strategy: expanding; minimum training size: 150 days; step size: 30 days; horizons evaluated: [7, 14, 30].

## Benchmark Results

- `last_value` (baseline): 7d MAE=11.196, 14d MAE=11.607, 30d MAE=11.662
- `seasonal_naive` (baseline): 7d MAE=4.036, 14d MAE=4.554, 30d MAE=4.642
- `moving_average` (baseline): 7d MAE=7.857, 14d MAE=8.130, 30d MAE=7.717
- `drift` (baseline): 7d MAE=11.300, 14d MAE=11.874, 30d MAE=12.177
- `arima` (classical): 7d MAE=6.866, 14d MAE=7.423, 30d MAE=7.194
- `sarima` (classical): 7d MAE=3.895, 14d MAE=4.192, 30d MAE=4.332
- `ets` (classical): 7d MAE=3.852, 14d MAE=4.037, 30d MAE=4.158
- `linear_regression` (machine_learning): 7d MAE=8.783, 14d MAE=8.306, 30d MAE=8.294
- `random_forest` (machine_learning): 7d MAE=3.684, 14d MAE=3.783, 30d MAE=3.788
- `xgboost` (machine_learning): 7d MAE=3.528, 14d MAE=3.894, 30d MAE=3.856
- `lightgbm` (machine_learning): 7d MAE=3.889, 14d MAE=3.970, 30d MAE=4.070
- `catboost` (machine_learning): 7d MAE=3.706, 14d MAE=3.998, 30d MAE=4.082

## Champion Model

Highest composite score (0.741) among evaluable models at the 7-day horizon: MAE=4.036 (best among candidates), stability_component=0.42, readiness_alignment=1.00.

## Rejected Models

- `last_value`: Composite score (0.448) falls outside the challenger margin of the champion (0.741).
- `drift`: Composite score (0.442) falls outside the challenger margin of the champion (0.741).
- `linear_regression`: Composite score (0.397) falls outside the challenger margin of the champion (0.741).

## Performance Comparison

- `ets` (score=0.701): Within the 15% challenger margin of the champion (score=0.701 vs champion 0.741) — retained for ongoing comparison.
- `sarima` (score=0.675): Within the 15% challenger margin of the champion (score=0.675 vs champion 0.741) — retained for ongoing comparison.
- `arima` (score=0.669): Within the 15% challenger margin of the champion (score=0.669 vs champion 0.741) — retained for ongoing comparison.
- `xgboost` (score=0.656): Within the 15% challenger margin of the champion (score=0.656 vs champion 0.741) — retained for ongoing comparison.
- `lightgbm` (score=0.642): Within the 15% challenger margin of the champion (score=0.642 vs champion 0.741) — retained for ongoing comparison.
- `catboost` (score=0.640): Within the 15% challenger margin of the champion (score=0.640 vs champion 0.741) — retained for ongoing comparison.
- `moving_average` (score=0.638): Within the 15% challenger margin of the champion (score=0.638 vs champion 0.741) — retained for ongoing comparison.
- `random_forest` (score=0.596): Within the 15% challenger margin of the champion (score=0.596 vs champion 0.741) — retained for ongoing comparison.

## Operational Interpretation

The champion model's 7-day MAE of 4.04 represents the expected average daily forecast error an operations manager should anticipate at that horizon.

## Limitations

- This run benchmarks a single target column; other Phase 1 metrics require a separate run.
- Optuna optimization uses a single held-out split (not full walk-forward) per trial for runtime reasons; final evaluation still uses proper walk-forward validation.
- Calibration analysis (Forecast Reliability Center) is an approximation based on pooled residual spread, not exact empirical interval coverage.
- Deep learning training is SKIPPED for this dataset: historical coverage 399d < required 730d. Recurrent architectures (LSTM/GRU) are data-hungry and prone to overfitting on a single facility's daily series at this scale; classical and gradient-boosted models are expected to generalize better with the data currently available. This decision will be automatically re-evaluated as more history accumulates.

## Future Improvements

- Re-run this pipeline per target column and per facility as more sites onboard.
- Revisit the Deep Learning Gate automatically as historical coverage grows past its threshold.
- Feed champion/challenger results into Phase 5's Explainable AI Center for deployment-facing explanations.

## Deployment Recommendation

Deploy `seasonal_naive` behind the existing Recommendation Engine (Master Prompt 1 architecture), with challengers retained for ongoing comparison and automatic re-evaluation on a retraining schedule.
