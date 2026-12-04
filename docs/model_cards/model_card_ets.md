# Model Card — ets

**Category:** classical

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Holt-Winters exponential smoothing — recency-weighted level/trend/seasonal decomposition.

Hyperparameters: `{'seasonal_period': 7, 'enable_seasonal': True, 'enable_trend': True}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=3.852, RMSE=5.039, sMAPE=9.7%, MAPE=9.8%, stability(CV)=0.409, folds=8
- **14-day horizon:** MAE=4.037, RMSE=5.076, sMAPE=9.9%, MAPE=9.9%, stability(CV)=0.251, folds=8
- **30-day horizon:** MAE=4.158, RMSE=5.252, sMAPE=10.5%, MAPE=10.8%, stability(CV)=0.177, folds=8

## Strengths

- Interpretable parameters with well-understood confidence intervals.

## Limitations

- Assumes a fairly stable trend/seasonal structure; sensitive to outliers.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
