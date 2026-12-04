# HealthTwin AI — Feature Explanations & Structural Drivers by Target (Phase 0.4)

Empirical summary of ExplainX outputs across all **35 persisted Phase 0.3 champions** (`reports/uac_explainability/uac_explainx_summary.json`). Across all 11 Tree SHAP champions, the maximum additive SHAP reconstruction error (`|base + sum(SHAP) - raw_pred|`) observed is **`0.0`**.

---

## 1. Target-by-Target Explanation Breakdown

| UAC Target | Champion Distribution Across 7 Horizons | Representative Drivers (Verified Global Importance / Fitted Structure) | Domain Interpretation (Operational, Non-Causal) |
| :--- | :--- | :--- | :--- |
| **`hhs_care_population`** | `sarima` (7/7) | `SARIMA` structural parameters (`ar.L1`, `ma.L1`, `ar.S.L5`) + 10-step recent care level window | High persistence (`0.99+` autocorrelation) makes autoregressive seasonal state-space smoothing dominant; seasonal period `s=5` captures approximate weekly observation cadence. |
| **`hhs_discharges`** | `arima` (`obs_1`), `gradient_boosting` (`obs_2`), `seasonal_naive` (`obs_3`), `random_forest` (`obs_6`), `catboost` (`cal_7d`), `lightgbm` (`cal_14d`), `ets` (`cal_30d`) | At `cal_7d` (`catboost` TreeSHAP): `hhs_care_population_rolling_5_median`, `hhs_discharges_at_origin`, `hhs_care_population_lag_1`. At `obs_1` (`arima`): `ar.L1`, `ar.L2`, `ma.L1`. | Multi-day discharge throughput scales strongly with current HHS care pool size (`hhs_care_population` rolling median / lag-1) and recent discharge velocity (`hhs_discharges_at_origin`). |
| **`cbp_custody_population`** | `lightgbm` (`obs_1`), `moving_average` (`obs_2, obs_3, obs_6, cal_14d`), `catboost` (`cal_7d`), `arima` (`cal_30d`) | At `obs_1` (`lightgbm` delta TreeSHAP): `cbp_custody_population_at_origin`, `uac_net_cbp_accumulation_lag1`, `cbp_apprehensions_at_origin`. At `cal_7d` (`catboost`): `cbp_custody_population_at_origin`, `cbp_custody_population_rolling_5_min`, `cbp_apprehensions_at_origin`. | Short-term CBP custody changes reflect starting custody stock, upstream apprehensions at origin, and recent net CBP accumulation/drain dynamics. |
| **`cbp_transfers`** | `linear_regression` (`obs_1`), `catboost` (`obs_2`), `lightgbm` (`obs_3, cal_7d`), `gradient_boosting` (`obs_6`), `moving_average` (`cal_14d, cal_30d`) | At `obs_1` (`linear_regression` Ridge): `cbp_custody_population_at_origin`, `cbp_apprehensions_at_origin`, `cbp_transfers_at_origin`. At `cal_7d` (`lightgbm`): `cbp_transfers_rolling_10_q75`, `cbp_custody_population_at_origin`, `cbp_custody_population_rolling_5_max`. | Transfers out of CBP custody co-move with upstream CBP custody holding levels, recent apprehension inflows, and trailing transfer throughput quantiles. |
| **`transfer_discharge_imbalance_proxy`** | `linear_regression` (`obs_1, obs_2`), `arima` (`obs_3`), `random_forest` (`obs_6`), `moving_average` (`cal_7d, cal_14d`), `seasonal_naive` (`cal_30d`) | At `obs_1` (`linear_regression` Ridge): `transfer_discharge_imbalance_proxy_at_origin`, `transfer_discharge_imbalance_proxy_lag_1`, `transfer_discharge_imbalance_proxy_lag_3`. | Net transfer-minus-discharge proxy behaves as a fast-reverting flow spread dominated by short auto-lags (`t, t-1, t-3`) with multi-day smoothing at longer horizons. |

---

## 2. Multicollinearity Caveat on Linear Champions

All 3 `linear_regression` (`Pipeline(StandardScaler, Ridge)`) champions exhibit correlated lagged engineered features (`|r| >= 0.80`). Because Ridge L2 regularization shrinks correlated predictors jointly, individual feature coefficients represent conditional partial weights inside collinear lag groups rather than isolated marginal sensitivities.

---

## 3. Research Visualizations

- `reports/uac_explainability/figures/fig03_tree_shap_global_importance_hhs_discharges.png`
- `reports/uac_explainability/figures/fig04_tree_shap_local_waterfall_stock_vs_flow.png`
- `reports/uac_explainability/figures/fig05_linear_standardized_vs_unscaled_contributions.png`
- `reports/uac_explainability/figures/fig06_statistical_structural_decomposition.png`
