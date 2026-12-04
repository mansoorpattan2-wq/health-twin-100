# Model Card — moving_average

**Category:** baseline

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Forecasts the mean of the trailing window of observations.

Hyperparameters: `{'window': 7}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=7.857, RMSE=9.133, sMAPE=19.4%, MAPE=20.3%, stability(CV)=0.218, folds=8
- **14-day horizon:** MAE=8.130, RMSE=9.344, sMAPE=20.2%, MAPE=21.1%, stability(CV)=0.108, folds=8
- **30-day horizon:** MAE=7.717, RMSE=9.010, sMAPE=19.6%, MAPE=21.1%, stability(CV)=0.110, folds=8

## Strengths

- Zero training cost and fully interpretable — useful as the accuracy floor every other model must beat.

## Limitations

- Cannot adapt to trend, structural change, or exogenous effects (holidays, etc.).

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
