# HealthTwin AI — ExplainX Architecture Specification (Phase 0.4)

**Project:** HealthTwin AI — Predictive Forecasting of Care Load & Placement Demand  
**Domain:** U.S. HHS Unaccompanied Alien Children (UAC) Operational Planning (Non-Clinical)  
**Pipeline Version:** `0.4.0-uac-explainx`

---

## 1. Design Philosophy: Model-Matched Explainability

Phase 0.3 persisted **35 champion models** (`5` UAC targets × `7` horizons: `obs_1, obs_2, obs_3, obs_6, cal_7d, cal_14d, cal_30d`) spanning **4 distinct model families**. ExplainX (`src/uac/explainx.py`) strictly refuses one-size-fits-all or fabricated SHAP attributions:

| Model Family | Champion Count (of 35) | `shap_applicable` | Explanation Method (`explanation_method`) | Verification / Reconciliation Check |
| :--- | :---: | :---: | :--- | :--- |
| **Tree Ensembles** (`CatBoost`, `LightGBM`, `RandomForest`, `GradientBoosting`) | **11** | `True` | `shap_tree_explainer` (`shap.TreeExplainer` + Permutation MAE delta + Gain importance) | `base_value + sum(SHAP) == raw_estimator_prediction` (`max_abs_err = 0.0`) + explicit residual-delta anchor reconciliation on stock models |
| **Regularized Linear** (`Pipeline(StandardScaler, Ridge)`) | **3** | `False` | `linear_ridge_standardized_decomposition` | Exact `intercept + sum(z_i * coef_i) == pipeline_prediction` (`err < 1e-6`), unscaled effective slope `coef / scale`, pairwise collinearity audit (`\|r\| >= 0.80`) |
| **Statistical State-Space** (`SARIMA`, `ARIMA`, `ETS`) | **11** | `False` | `statistical_structural_decomposition` | Fitted AR/MA/seasonal parameters (`AIC`, `BIC`, smoothing weights), 10-observation recent trajectory, and mandatory `s=5` observation-step cadence disclosure for `SARIMA` |
| **Deterministic Baselines** (`moving_average`, `seasonal_naive`) | **10** | `False` | `deterministic_baseline_rule` | Exact mathematical rule inputs (e.g., last-5 observation mean or exact `t-5` lag observation) matched to point forecast |

---

## 2. Residual-Delta Anchor Reconciliation (Stock vs Flow Targets)

In Phase 0.3 (`src/uac/benchmarking.py`), non-stationary stock models (`hhs_care_population`, `cbp_custody_population`) predict **residual changes** $\Delta = y_{target} - y_{origin}$, whereas flow/imbalance models predict target levels directly. ExplainX preserves this contract cleanly:
- **Estimator Space:** `shap.TreeExplainer` and `Ridge` attribute exact feature contributions to the predicted delta $\hat{\Delta}$ around the model's `base_value` / `intercept`.
- **Operational Level Space:** `explained_prediction = {target}_at_origin + raw_estimator_prediction`, and `baseline_reference_prediction = {target}_at_origin + base_value`, explicitly documented in `output_transformation_note` and `structural_details`.

---

## 3. Caching, Provenance & Safe Degradation

- **Fingerprint Keying:** Each cached explanation file (`reports/uac_explainability/cache/explain_{target}__{horizon_key}__{sha256_16}.json`) hashes `(model_version, dataset_sha256, origin_index, origin_date)`. Any dataset update or champion replacement invalidates the stale key automatically.
- **No Fabricated Fallbacks:** Unknown targets or invalid horizons raise `ValueError` (mapped to HTTP `400`). Missing persisted manifests or artifacts return `ExplainXResult(status="unavailable", explained_prediction=None)` cleanly.
- **Strict Non-Causal Boundary:** Every response includes `CAUSAL_NON_CLAIM` stating that statistical/ML feature attributions do not establish real-world causality or individual child-level behavior.
