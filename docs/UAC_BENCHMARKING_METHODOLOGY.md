# UAC Benchmarking Methodology — Phase 0.3

## 1. Dual Forecasting Perspectives (Irregular Cadence Design)
The official dataset contains `720` populated agency reporting observations spanning `1,075` calendar days (`2023-01-12` to `2025-12-21`) under an irregular ~5-day Sun–Thu publishing rhythm (`Fri=2`, `Sat=0`). Rather than distorting series via zero-fill or blind daily interpolation, `src/uac/benchmarking.py` evaluates every target under two explicit timestamp-aware perspectives:
1. **Observation-Step Horizons (`obs`):** `h ∈ {1, 2, 3, 6}` future reporting observations. At origin index `i`, target index is `j = i + h`, retaining exact realized calendar elapsed days `(dates[j] - dates[i]).days`.
2. **Calendar-Date Horizons (`cal`):** `D ∈ {7, 14, 30}` calendar days from `origin_timestamp`:
   - `requested_target_date = origin_date + D days`
   - Deterministic schedule resolution maps `requested_target_date` to the earliest reporting date `>= requested_target_date` within `max_schedule_slip_days = 4`.
   - At forecast origin, statistical/baseline models forecast `k_sched` Sun–Thu reporting steps (`count_scheduled_reporting_steps(origin, scheduled_target)`) computed using calendar weekday arithmetic alone (zero future peeking).
   - **Limitation at `D=30d`:** Because `+30 mod 7 = +2`, Wed/Thu origins map onto Fri/Sat non-reporting days; exact-date hits drop to `57.4%` (vs `94.1%` at `7d`, `93.8%` at `14d`), shifting actual observation timestamps forward onto Sunday (`+1` to `+2` days, `99.6%` coverage within 4 days).

## 2. Dataset, Feature Integrity & Zero-Leakage Audit
- **Verified Snapshot:** `data/uac_processed/uac_processed_latest.csv` (`sha256` verified, `720` chronological rows, `0` duplicates, `0` nulls).
- **Feature Audit (`data/uac_feature_store/54f594bc1b-2026-12-04`):** Reused all `268` leakage-free lagged/rolling/ewma/trend/flow/calendar features at index `<= i` plus `{metric}_at_origin` closing origin snapshots (`6` columns) and `origin_gap_days` in `build_origin_strict_features`.
- **Direct Multi-Step Leakage Guard:** In every fold at origin `orig`, direct ML training pairs `(r -> target_r)` strictly enforce **`target_idx <= orig`**, preventing any future observation `> orig` from entering direct multi-step regression targets or fold preprocessing.
- **Fold-Local Preprocessing:** Median imputation, near-zero variance filtering (`var > 1e-8`), and top-25 correlation ranking (`_fold_local_select_and_impute`) are fit exclusively inside each fold's training rows `train_origins` and applied identically to the single origin test row `X_origin[orig]`.

## 3. Chronological Splits & Hyperparameter Optimization
- **Common Out-of-Sample Walk-Forward Origins (`15` origins, `step_size=32`, expanding from `min_train_observations=260`):** Covers `2024-03` through `2025-12` identically across all eligible models so comparisons use exact common forecast origins.
- **Locked Holdout Period vs Optuna Tuning Separation:** Optuna TPE searches (`6` trials per tree family, `seed=42`, bounded complexity `n_estimators/iterations ∈ [40, 100]`, `tree_method="hist"` on XGBoost) run strictly inside pre-cutoff observations (`target_idx < 500`), validating on an inner chronological split. The final locked test period (`origins >= 500`, `2025` regime) never touches Optuna or feature selection before evaluation.
- **Residual-Delta Stock Formulation:** For non-stationary stock targets (`hhs_care_population`, `cbp_custody_population`), ML models fit `delta = y[target] - y[origin]` and reconstruct `y_pred = y[origin] + pred_delta`, eliminating tree range-extrapolation failure across the `11,516 -> ~2,484` multi-year shift.
