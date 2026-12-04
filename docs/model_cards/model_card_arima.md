# Model Card — arima

**Category:** classical

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Autoregressive Integrated Moving Average — linear model on the (differenced) series' own lags and past errors.

Hyperparameters: `{'p': 2, 'd': 1, 'q': 2}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=6.866, RMSE=8.239, sMAPE=17.2%, MAPE=18.4%, stability(CV)=0.211, folds=8
- **14-day horizon:** MAE=7.423, RMSE=8.765, sMAPE=18.6%, MAPE=19.9%, stability(CV)=0.118, folds=8
- **30-day horizon:** MAE=7.194, RMSE=8.733, sMAPE=18.4%, MAPE=20.3%, stability(CV)=0.123, folds=8

## Strengths

- Interpretable parameters with well-understood confidence intervals.

## Limitations

- Assumes a fairly stable trend/seasonal structure; sensitive to outliers.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
