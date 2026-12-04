# Model Card — last_value

**Category:** baseline

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Persists the most recent observed value forward for every forecast step.

Hyperparameters: `{}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=11.196, RMSE=14.104, sMAPE=29.3%, MAPE=28.5%, stability(CV)=0.406, folds=8
- **14-day horizon:** MAE=11.607, RMSE=14.501, sMAPE=30.1%, MAPE=29.5%, stability(CV)=0.382, folds=8
- **30-day horizon:** MAE=11.662, RMSE=14.269, sMAPE=30.4%, MAPE=30.4%, stability(CV)=0.338, folds=8

## Strengths

- Zero training cost and fully interpretable — useful as the accuracy floor every other model must beat.

## Limitations

- Cannot adapt to trend, structural change, or exogenous effects (holidays, etc.).

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
