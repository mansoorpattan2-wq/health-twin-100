# Model Card — lightgbm

**Category:** machine_learning

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Gradient-boosted decision tree ensemble (LightGBM, leaf-wise growth) over Phase 2's engineered feature set.

Hyperparameters: `{'boosting_type': 'gbdt', 'class_weight': None, 'colsample_bytree': 1.0, 'importance_type': 'split', 'learning_rate': 0.2708160864249968, 'max_depth': -1, 'min_child_samples': 20, 'min_child_weight': 0.001, 'min_split_gain': 0.0, 'n_estimators': 156, 'n_jobs': -1, 'num_leaves': 8, 'objective': None, 'random_state': 42, 'reg_alpha': 0.0, 'reg_lambda': 0.0, 'subsample': 1.0, 'subsample_for_bin': 200000, 'subsample_freq': 0, 'verbosity': -1}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18` and Phase 2 feature set version `67ca844c23-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=3.889, RMSE=4.939, sMAPE=9.5%, MAPE=9.4%, stability(CV)=0.386, folds=8
- **14-day horizon:** MAE=3.970, RMSE=5.301, sMAPE=9.8%, MAPE=9.7%, stability(CV)=0.176, folds=8
- **30-day horizon:** MAE=4.070, RMSE=5.275, sMAPE=10.3%, MAPE=10.5%, stability(CV)=0.202, folds=8

## Strengths

- Captures nonlinear relationships and interactions across Phase 2's engineered feature set.

## Limitations

- Relies entirely on engineered features for temporal structure; cannot extrapolate beyond the observed target range.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
