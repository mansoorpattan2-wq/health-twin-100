# Model Card — random_forest

**Category:** machine_learning

## Purpose

Forecast operational demand metrics at 7, 14, 30-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.

## Architecture

Bagged ensemble of decision trees over Phase 2's engineered feature set.

Hyperparameters: `{'bootstrap': True, 'ccp_alpha': 0.0, 'criterion': 'squared_error', 'max_depth': 13, 'max_features': 1.0, 'max_leaf_nodes': None, 'max_samples': None, 'min_impurity_decrease': 0.0, 'min_samples_leaf': 2, 'min_samples_split': 2, 'min_weight_fraction_leaf': 0.0, 'monotonic_cst': None, 'n_estimators': 118, 'n_jobs': -1, 'oob_score': False, 'random_state': 42, 'verbose': 0, 'warm_start': False}`

## Training Data

Trained via walk-forward validation (8/8 folds succeeded) on Phase 1 processed dataset version `3ffbc60e1b-2026-07-18` and Phase 2 feature set version `67ca844c23-2026-07-18`.

## Evaluation Metrics

- **7-day horizon:** MAE=3.684, RMSE=4.525, sMAPE=9.2%, MAPE=9.0%, stability(CV)=0.296, folds=8
- **14-day horizon:** MAE=3.783, RMSE=4.759, sMAPE=9.3%, MAPE=9.4%, stability(CV)=0.154, folds=8
- **30-day horizon:** MAE=3.788, RMSE=4.782, sMAPE=9.7%, MAPE=10.0%, stability(CV)=0.105, folds=8

## Strengths

- Captures nonlinear relationships and interactions across Phase 2's engineered feature set.

## Limitations

- Relies entirely on engineered features for temporal structure; cannot extrapolate beyond the observed target range.

## Deployment Recommendation

Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion.
