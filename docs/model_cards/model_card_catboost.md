# Model Card — catboost

**Category:** machine_learning

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Gradient-boosted decision tree ensemble (CatBoost, ordered boosting) over Phase 2's engineered feature set.

Hyperparameters: `{'iterations': 156, 'learning_rate': 0.2708160864249968, 'depth': 3, 'loss_function': 'RMSE', 'verbose': False, 'random_state': 42}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18` and Phase 2 feature set version `67ca844c23-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=3.706, RMSE=4.622, sMAPE=9.3%, MAPE=9.5%, stability(CV)=0.327, folds=8
- **14-day horizon:** MAE=3.998, RMSE=5.077, sMAPE=9.9%, MAPE=10.1%, stability(CV)=0.164, folds=8
- **30-day horizon:** MAE=4.082, RMSE=5.261, sMAPE=10.4%, MAPE=10.9%, stability(CV)=0.136, folds=8

## Strengths

- Captures nonlinear relationships and interactions across Phase 2's engineered feature set.

## Limitations

- Relies entirely on engineered features for temporal structure; cannot extrapolate beyond the observed target range.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
