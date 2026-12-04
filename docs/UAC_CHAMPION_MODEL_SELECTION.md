# UAC Champion Model Selection Specification

## 1. Multi-Criteria Composite Scoring (`configs/uac_benchmark_config.yaml`)
Rather than crowning whichever model minimizes average MAE alone (even if unstable or severely biased), `_score_and_select_champion` evaluates every eligible model across five normalized `[0..1]` criteria:
- **Out-of-Sample Accuracy (`45%`):** `min_mae / max(mae, 1e-8)` — invariant to poorly scaled outliers so bad models never distort relative efficiency.
- **Fold-to-Fold Stability (`20%`):** `1 / (1 + prediction_stability_cv)` where CV = `std(fold_MAEs) / mean(fold_MAEs)`.
- **Forecast Bias Penalty (`15%`):** `1 / (1 + |bias| / mae)`.
- **Out-of-Sample Calibration (`10%`):** `1 - min(1, |empirical_cov_80 - 0.80| / 0.25)`.
- **Runtime & Complexity (`10%`):** `0.5 * runtime_norm + 0.5 * interpretability_complexity_prior`.

## 2. Acceptance Criteria & Baseline Floor Gating
Any candidate whose full walk-forward MAE exceeds **`1.5 × last_value MAE`** is individually rejected before champion ranking. Challengers within `challenger_margin = 0.12` of the champion composite score are retained cleanly in `champion_selection.challengers`.

## 3. Target- & Horizon-Specific Independence
All `35` target × horizon combinations cleared the baseline acceptance gate (`status = "selected"`), yielding `10` distinct winning algorithms across different dynamics:
- Persistent slow stock (`hhs_care_population`): **`sarima`** (`7/7` horizons)
- Periodic placement flow (`hhs_discharges`): **Tree ensembles + ARIMA/ETS/Seasonal Naive**
- Intake/transfer flows (`cbp_custody_population`, `cbp_transfers`, `transfer_discharge_imbalance_proxy`): **`moving_average` / `lightgbm` / `catboost` / `gradient_boosting` / `linear_regression` / `arima` / `seasonal_naive`**
