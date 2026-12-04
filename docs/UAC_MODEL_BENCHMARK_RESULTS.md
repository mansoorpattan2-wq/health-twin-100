# UAC Model Benchmark Results — Phase 0.3 (`uac_benchmark_results.json`)

- **Run Artifacts:** `reports/uac_benchmark_suite/uac_benchmark_results.json`, `reports/uac_benchmark_suite/uac_benchmark_summary.csv` (`441` model-target-horizon evaluations), and `20` PNG diagnostic charts in `reports/uac_benchmark_suite/figures/`.
- **Total Target × Horizon Pairs Evaluated:** `35` (`5` targets × `7` horizons)

## 1. Models Evaluated vs Excluded
- **Executed Across Eligible Targets (`13` families total):**
  - Baselines (`4`): `last_value`, `seasonal_naive` (`s=5`), `moving_average` (`w=5`), `drift`
  - Classical (`3`): `arima(2,1,1)`, `ets` (`seasonal=True` when `obs5_seas >= 0.20`), `sarima(1,1,1)(1,0,1,5)` (`3` eligible targets)
  - Machine Learning (`6`): `linear_regression` (`StandardScaler` + Ridge), `random_forest`, `gradient_boosting`, `xgboost`, `lightgbm`, `catboost`
- **Explicit Exclusions:**
  1. **`experimental_lstm` (Deep Learning Gate):** **EXCLUDED across all 5 targets** — `720` observations `< 730` required minimum, composite readiness `69.8% < 70.0%`, plus irregular 1–10d Fri/Sat/holiday gaps and 4–5 structural breaks.
  2. **`sarima` on `cbp_custody_population` & `cbp_transfers`:** **EXCLUDED (`sarima_eligible = False`)** — Phase 0.2 obs-5 seasonality strength (`0.0017` and `0.1285`) falls below the `0.20` justification threshold, leaving seasonal AR/MA terms unidentifiable.

## 2. Summary of Champion Winners Across All 35 Target × Horizon Benchmarks
- Distinct winning model families: `moving_average` (`8`), `sarima` (`7`), `lightgbm` (`4`), `arima` (`3`), `catboost` (`3`), `linear_regression` (`3`), `gradient_boosting` (`2`), `seasonal_naive` (`2`), `random_forest` (`2`), `ets` (`1`).

| Target | `obs_1` (MAE / Locked) | `obs_2` (MAE / Locked) | `obs_3` (MAE / Locked) | `obs_6` (MAE / Locked) | `cal_7d` (MAE / Locked) | `cal_14d` (MAE / Locked) | `cal_30d` (MAE / Locked) |
|---|---|---|---|---|---|---|---|
| `hhs_care_population` | `sarima` (31.57 / 18.00) | `sarima` (44.36 / 12.69) | `sarima` (59.68 / 9.22) | `sarima` (109.08 / 33.78) | `sarima` (80.28 / 19.33) | `sarima` (151.42 / 55.01) | `sarima` (372.66 / 108.19) |
| `hhs_discharges` | `arima` (15.76 / 5.42) | `gradient_boosting` (12.00 / 7.18) | `seasonal_naive` (23.80 / 6.29) | `random_forest` (17.67 / 6.34) | `catboost` (18.00 / 2.73) | `lightgbm` (16.44 / 4.46) | `ets` (33.53 / 16.99) |
| `cbp_custody_population` | `lightgbm` (19.81 / 10.71) | `moving_average` (21.36 / 7.86) | `moving_average` (20.27 / 5.46) | `moving_average` (25.07 / 7.26) | `catboost` (30.81 / 7.73) | `moving_average` (25.88 / 9.20) | `arima` (43.30 / 13.20) |
| `cbp_transfers` | `linear_regression` (17.26 / 10.95) | `catboost` (10.94 / 5.75) | `lightgbm` (13.00 / 5.62) | `gradient_boosting` (15.77 / 8.71) | `lightgbm` (13.48 / 2.99) | `moving_average` (18.75 / 4.57) | `moving_average` (20.71 / 4.73) |
| `transfer_discharge_imbalance_proxy` | `linear_regression` (24.52 / 8.49) | `linear_regression` (18.28 / 13.66) | `arima` (29.19 / 3.30) | `random_forest` (25.58 / 6.24) | `moving_average` (11.89 / 4.69) | `moving_average` (24.45 / 7.20) | `seasonal_naive` (38.64 / 15.33) |

## 3. Metric Interpretation & Zero-Bound Caveats
- **MAPE Exclusion:** Targets containing `0` observations (`hhs_discharges`, `cbp_transfers`, `transfer_discharge_imbalance_proxy`) trigger automated MAPE exclusion (`mape = None`) when near-zero actuals (`< 1.0`) appear in evaluation folds; `WAPE` and bounded `sMAPE` are reported cleanly alongside `MAE` and `RMSE`.
- **`transfer_discharge_imbalance_proxy` Percentage Error Caveat:** Because the proxy oscillates around zero (`mean = -44.74`, crossing negative/positive regimes), `sMAPE` (`86%–140%`) and `WAPE` (`47%–120%`) inflate near zero crossings even when absolute `MAE` (`11.89–38.64`) is moderate; unit-scale `MAE` and `RMSE` are primary for decision interpretation.

## 4. Cross-Target Empirical Verification
- Independently reproduced Phase 0.2 `lag5 corr(cbp_transfers, hhs_care_population) = 0.7271`.
- First-difference check (`lag5 corr(cbp_transfers, delta_hhs_care) = 0.0484`; `lag1 corr(hhs_discharges, delta_hhs_care) = -0.1166`) proves `0.7271` reflects shared multi-year regime co-movement rather than strong short-run daily causal velocity.
- Controlled out-of-sample Ridge ablation on `hhs_care_population` (`obs_6`, `15` common origins): `target_only_ridge_mae = 159.2205` vs `with_upstream_cbp_ridge_mae = 162.4847` (`+2.05%`), confirming upstream CBP features should be selected inside training folds dynamically rather than assumed universally superior.
