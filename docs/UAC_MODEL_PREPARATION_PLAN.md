# UAC Model Preparation Plan (Prepared for Phase 0.3)

> **Phase 0.2 Scope Guardrail:** Benchmarking and Champion Selection are **prepared only** in Phase 0.2 and **NOT** executed here. Full walk-forward benchmarking executes in Phase 0.3.

## 1. Benchmark Configuration (`configs/uac_benchmark_config.yaml`)
- **Execution Status:** `PREPARED_NOT_EXECUTED_IN_PHASE_0_2`
- **Separate Target Runs (5 Targets):**
  1. `hhs_care_population`
  2. `hhs_discharges`
  3. `cbp_custody_population`
  4. `cbp_transfers`
  5. `transfer_discharge_imbalance_proxy`
- **Validation Strategy:**
  - `window_strategy: expanding`
  - `cadence_policy: observation_indexed_with_explicit_gap_features_no_interpolation`
  - `observation_horizons: [5, 10, 20]` (approx. `7, 14, 28` calendar days under ~5 obs/week cadence)
  - `min_train_observations: 120`
  - `step_size_observations: 15`
  - `seasonal_period_observation_steps: 5`

## 2. Prepared Model Matrix per Target
- **Baselines (Mandatory Floors):** `last_value`, `seasonal_naive_5obs`, `moving_average`, `drift`
- **Statistical Models:** `arima`, `sarima` (evaluating `d=1` and `s=5`), `ets`
- **Machine Learning Models (Optuna-tuned, `25` trials, date-keyed `align_features_and_target`):**
  - `linear_regression` (Ridge / ElasticNet regularized), `random_forest`, `xgboost`, `lightgbm`, `catboost`
- **Deep Learning Gate:** Expected skip (`720 < 730` populated observations; `allow_experimental_training: false`).

## 3. Target-Specific Modeling Safeguards for Phase 0.3
1. **No target leakage in multi-step recursive rollouts:** Dynamic features (`uac_*_lag1`, `lag_1..20`, rolling means) MUST be recomputed sequentially from predicted values at step `h` and known future reporting dates/gaps.
2. **Non-stationarity handling:** Compare level prediction vs first-difference target prediction (`delta_hhs_care`) for `hhs_care_population` to avoid tree extrapolation bounds during shifting macro regimes.
3. **Backend serving continuity:** `GET /api/v1/uac/forecast/{target}` returns `status: "pending_phase_0_3_benchmark"` until Phase 0.3 persists UAC champions into `data/uac_model_registry/`.
