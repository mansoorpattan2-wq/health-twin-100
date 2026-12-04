# Model Card — drift

**Category:** baseline

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Linearly extrapolates the average historical rate of change.

Hyperparameters: `{}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=11.300, RMSE=14.253, sMAPE=29.6%, MAPE=28.7%, stability(CV)=0.413, folds=8
- **14-day horizon:** MAE=11.874, RMSE=14.802, sMAPE=31.0%, MAPE=30.1%, stability(CV)=0.394, folds=8
- **30-day horizon:** MAE=12.177, RMSE=14.894, sMAPE=32.3%, MAPE=31.5%, stability(CV)=0.368, folds=8

## Strengths

- Zero training cost and fully interpretable — useful as the accuracy floor every other model must beat.

## Limitations

- Cannot adapt to trend, structural change, or exogenous effects (holidays, etc.).

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
