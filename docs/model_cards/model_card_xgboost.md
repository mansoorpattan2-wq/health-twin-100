# Model Card — xgboost

**Category:** machine_learning

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Gradient-boosted decision tree ensemble (XGBoost) over Phase 2's engineered feature set.

Hyperparameters: `{'objective': 'reg:squarederror', 'base_score': None, 'booster': None, 'callbacks': None, 'colsample_bylevel': None, 'colsample_bynode': None, 'colsample_bytree': None, 'device': None, 'early_stopping_rounds': None, 'enable_categorical': True, 'eval_metric': None, 'feature_types': None, 'feature_weights': None, 'gamma': None, 'grow_policy': None, 'importance_type': None, 'interaction_constraints': None, 'learning_rate': 0.027010527749605478, 'max_bin': None, 'max_cat_threshold': None, 'max_cat_to_onehot': None, 'max_delta_step': None, 'max_depth': 4, 'max_leaves': None, 'min_child_weight': None, 'missing': nan, 'monotone_constraints': None, 'multi_strategy': None, 'n_estimators': 142, 'n_jobs': -1, 'num_parallel_tree': None, 'random_state': 42, 'reg_alpha': None, 'reg_lambda': None, 'sampling_method': None, 'scale_pos_weight': None, 'subsample': 0.7465447373174767, 'tree_method': None, 'validate_parameters': None, 'verbosity': 0}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18` and Phase 2 feature set version `67ca844c23-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=3.528, RMSE=4.286, sMAPE=8.8%, MAPE=8.8%, stability(CV)=0.308, folds=8
- **14-day horizon:** MAE=3.894, RMSE=5.083, sMAPE=9.7%, MAPE=9.8%, stability(CV)=0.210, folds=8
- **30-day horizon:** MAE=3.856, RMSE=4.950, sMAPE=9.9%, MAPE=10.3%, stability(CV)=0.156, folds=8

## Strengths

- Captures nonlinear relationships and interactions across Phase 2's engineered feature set.

## Limitations

- Relies entirely on engineered features for temporal structure; cannot extrapolate beyond the observed target range.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
