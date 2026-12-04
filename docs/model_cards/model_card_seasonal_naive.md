# Model Card — seasonal_naive

**Category:** baseline

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Repeats the value observed exactly one seasonal period earlier.

Hyperparameters: `{'seasonal_period': 7}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=4.036, RMSE=5.362, sMAPE=10.1%, MAPE=9.7%, stability(CV)=0.303, folds=8
- **14-day horizon:** MAE=4.554, RMSE=5.737, sMAPE=11.3%, MAPE=11.0%, stability(CV)=0.168, folds=8
- **30-day horizon:** MAE=4.642, RMSE=5.910, sMAPE=11.8%, MAPE=11.7%, stability(CV)=0.130, folds=8

## Strengths

- Zero training cost and fully interpretable — useful as the accuracy floor every other model must beat.

## Limitations

- Cannot adapt to trend, structural change, or exogenous effects (holidays, etc.).

## Deployment Recommendation

Selected as the current CHAMPION model by the Champion Selection Engine — recommended for production use pending ongoing monitoring.
