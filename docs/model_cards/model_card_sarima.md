# Model Card — sarima

**Category:** classical

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

ARIMA extended with a seasonal autoregressive/moving-average component at the detected period.

Hyperparameters: `{'order': (1, 1, 1), 'seasonal_order': (1, 0, 1, 7)}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=3.895, RMSE=5.157, sMAPE=9.7%, MAPE=9.9%, stability(CV)=0.457, folds=8
- **14-day horizon:** MAE=4.192, RMSE=5.338, sMAPE=10.3%, MAPE=10.5%, stability(CV)=0.245, folds=8
- **30-day horizon:** MAE=4.332, RMSE=5.587, sMAPE=11.0%, MAPE=11.7%, stability(CV)=0.206, folds=8

## Strengths

- Interpretable parameters with well-understood confidence intervals.

## Limitations

- Assumes a fairly stable trend/seasonal structure; sensitive to outliers.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
