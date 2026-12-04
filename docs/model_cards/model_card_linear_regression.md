# Model Card — linear_regression

**Category:** machine_learning

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Ridge-regularized linear regression on Phase 2's engineered feature set.

Hyperparameters: `{'alpha': 1.0, 'copy_X': True, 'fit_intercept': True, 'max_iter': None, 'positive': False, 'random_state': 42, 'solver': 'auto', 'tol': 0.0001}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18` and Phase 2 feature set version `67ca844c23-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=8.783, RMSE=12.158, sMAPE=21.0%, MAPE=20.4%, stability(CV)=0.521, folds=8
- **14-day horizon:** MAE=8.306, RMSE=11.076, sMAPE=20.7%, MAPE=19.6%, stability(CV)=0.466, folds=8
- **30-day horizon:** MAE=8.294, RMSE=10.866, sMAPE=21.7%, MAPE=20.6%, stability(CV)=0.401, folds=8

## Strengths

- Captures nonlinear relationships and interactions across Phase 2's engineered feature set.

## Limitations

- Relies entirely on engineered features for temporal structure; cannot extrapolate beyond the observed target range.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
