# HealthTwin AI — Phase 0.4 Pre-Implementation Audit (`ExplainX & Forecast Reliability`)

**Audit Date:** 2026-12-04  
**Verified Predecessor Commit:** `4fd8b0d8c23de59c087588bd7f9c6325f90ec5a1` (clean working tree)  
**Verified Archives:** `healthtwin-ai-phase0.1-recovery.zip` (`6,271,415` bytes, `448` files), `healthtwin-ai-phase0.2-recovery.zip` (`19,429,618` bytes, `648` files), `healthtwin-ai-phase0.3-recovery.zip` (`93,674,364` bytes, `1,047` files) — all readable valid ZIPs.  
**Compute Environment:** `12` CPU cores, `31.60` GB RAM (`17.12` GB available), `170.07` GB free disk.

---

## 1. Existing Functionality Verified
1. **Phase 0.3 Benchmarking & Model Registry (`src/uac/`, `data/uac_model_registry/`):**
   - `5` UAC targets × `7` horizons (`obs_1`, `obs_2`, `obs_3`, `obs_6`, `cal_7d`, `cal_14d`, `cal_30d`) evaluated across `441` model runs (`reports/uac_benchmark_suite/uac_benchmark_results.json` & `uac_benchmark_summary.csv`).
   - Exactly `35` champion manifests (`champion_{target}__{horizon}.json`), `35` `BenchmarkRunRecord` files, and `35` `.joblib` bundles persist cleanly (`MovingAverage: 8`, `SARIMA: 7`, `LightGBM: 4`, `ARIMA: 3`, `CatBoost: 3`, `LinearRegression: 3`, `GradientBoosting: 2`, `SeasonalNaive: 2`, `RandomForest: 2`, `ETS: 1`).
   - `UACForecastServer` (`src/uac/serving.py`) and FastAPI routes (`/api/v1/uac/champions`, `/api/v1/uac/benchmarks`, `/api/v1/uac/forecast/{target}`) resolve persisted `.joblib` artifacts cleanly with JWT+RBAC and audit logging.
   - All `268` Phase 0.2 features + `6` origin snapshots + `origin_gap_days` verified in `build_origin_strict_features` with fold-local median imputation and `target_idx <= fold_origin_idx`.
2. **Legacy Phase 5 Explainability Modules (`src/explainability/`):**
   - Reusable calculators: `compute_permutation_importance`, `compute_gain_importance`, `compute_ranking_stability` (`src/explainability/feature_importance/importance_calculators.py`).
   - Reusable `DriftLab._psi` & PSI threshold framing (`src/explainability/drift/drift_lab.py`).
   - Weighted composite `TrustEngine` pattern (`src/explainability/trust_engine/trust_engine.py`).

## 2. Missing Functionality & Existing Defects Identified
1. **Hospital-Hardcoded Phase 5 Scope:** `ExplainabilityPipeline` and `configs/explainability_config.yaml` only target a single hospital series (`admissions`), and `ResponsibleAIChecker` hardcodes hospital ethical text (`"admissions, discharges, transfers, occupancy"`).
2. **Missing `GradientBoostingForecaster` & `Pipeline(StandardScaler, Ridge)` Support:** `GlobalExplainer` and `LocalExplainer` define `_TREE_MODEL_NAMES = {"random_forest", "xgboost", "lightgbm", "catboost"}` — omitting `gradient_boosting` — and `LocalExplainer` expects `fitted_estimator.coef_` directly whereas UAC `linear_regression` wraps `Pipeline([("scaler", StandardScaler()), ("ridge", Ridge(...))])`.
3. **No Residual-Delta Reconstruction Aware Attribution:** `hhs_care_population` and `cbp_custody_population` ML models predict `delta = y[target] - y[origin]` wrapped in `UACDirectHorizonForecaster`. Naive SHAP on `_estimator` explains $\Delta y$, not raw level $y_{origin} + \Delta y$, unless both delta attribution and origin anchor reconstruction are explicitly reconciled.
4. **No Statistical (`ARIMA`/`SARIMA`/`ETS`) or Baseline Structural Explanations:** UAC champions include `11` classical and `10` baseline winners (`21/35` total!), which must NEVER be faked with SHAP and instead need model-structure, differencing, seasonal, trend, window, and observation-influence explanations.
5. **Missing Residual Diagnostics Engine:** No out-of-sample residual ACF/PACF, Ljung–Box test, heteroscedasticity check, outlier residual scan, or 2024 vs 2025 error breakdown exists yet.
6. **Missing Irregular-Cadence & Regime-Shift / 5-Obs Seasonal Alignment Diagnostics:** `DriftLab` only runs a naive 50/50 split without reference (`2024`) vs current (`2025`) PSI, KS tests, cadence-gap drift, severity tiers (`INFO/WATCH/WARNING/CRITICAL`), or verification of `s=5` weekday alignment (empirical measurement shows `t-5` matches the same weekday on only `539/715 = 75.38%` of observations, spanning `5–17` calendar days).
7. **Missing Constrained Non-Negative Presentation Layer & API/Dashboard Contracts:** No `/api/v1/uac/explain/*`, `/api/v1/uac/reliability*`, `/api/v1/uac/diagnostics/*`, `/api/v1/uac/drift`, `/api/v1/uac/regimes`, or `/api/v1/uac/interval-calibration/*` endpoints exist.

## 3. Compatibility Risks & Mitigation
- **Legacy Hospital Test Preservation:** Do NOT alter `src/explainability/*` interfaces in ways that break the `214` ML or `37` backend tests (`test_ml_routes.py` reads `reports/explainability/explainability_diagnostics.json`). Build modular Phase 0.4 UAC ExplainX modules cleanly under `src/uac/` (`src/uac/explainx.py`, `reliability.py`, `diagnostics_drift.py`, `explainx_pipeline.py`) reusing Phase 5's `importance_calculators.py` & PSI helpers while preserving legacy Phase 5 untouched.
- **SHAP Resource & Runtime Budget:** Bounds global SHAP matrices (`<= 120` representative origin rows), validates tree compatibility empirically across all persisted tree champions, and caches precomputed artifacts keyed by `(target, horizon_key, model_version, dataset_version)`.

## 4. Planned Implementation Sequence
1. Create `configs/uac_explainability_config.yaml` with documented configurable reliability weights and drift severity thresholds (`INFO`, `WATCH`, `WARNING`, `CRITICAL`).
2. Implement `src/uac/explainx.py`: model-specific explanations for Tree (`RandomForest`, `GradientBoosting`, `XGBoost`, `LightGBM`, `CatBoost` via SHAP `TreeExplainer` + permutation/gain + residual-delta reconciliation), Scaled Linear Ridge (exact unscaled + standardized contributions + collinearity VIF/corr warnings), Statistical (`ARIMA`, `SARIMA`, `ETS` structural parameter decomposition + `s=5` observation-step disclosure), and Baselines (`last_value`, `seasonal_naive`, `moving_average`, `drift` deterministic rule trace), with strict non-causality and exact manifest/version matching.
3. Implement `src/uac/reliability.py`: Forecast Reliability Indicator (explicit formula, weighted components, missing-value handling, validation against historical errors), Small-Sample Interval Calibration Audit (`rolling_oos_conformal` preservation + separate non-negative clamped presentation fields + scaled/adaptive justification check).
4. Implement `src/uac/diagnostics_drift.py`: Out-of-sample Residual Diagnostics (ACF/PACF, Ljung–Box, heteroscedasticity, outliers, 2024 vs 2025), Multi-Signal Drift Monitoring (target/feature/error/residual/cadence PSI + KS + rolling mean/var + 4 severity levels), and Regime-Shift & 5-Observation Seasonal Alignment Investigation (`2024` vs `2025` distributions, rankings, error amplitudes, widths, `75.38%` `t-5` weekday alignment proof).
5. Implement `src/uac/explainx_pipeline.py`: Generate cached artifacts (`reports/uac_explainability/`), dashboard-ready ExplainX contracts, and reproducible research charts (`reports/uac_explainability/figures/`).
6. Extend `backend/app/` (`/api/v1/uac/explain/{target}`, `/reliability`, `/reliability/{target}`, `/diagnostics/{target}`, `/drift`, `/regimes`, `/interval-calibration/{target}`) with RBAC, audit logging, and strict zero-path/secret sanitization.
7. Add exhaustive tests in `tests/uac/` & `backend/tests/`, run all suites + FastAPI smoke tests, author the 9 required Phase 0.4 docs, update `IMPLEMENTATION_STATUS.md`, commit, and package `healthtwin-ai-phase0.4-recovery.zip`.
