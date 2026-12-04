# UAC Target-Wise Model Rankings & Behavior Analysis

Complete tabular rankings across all `441` model runs are exported to `reports/uac_benchmark_suite/uac_benchmark_summary.csv` and `reports/uac_benchmark_suite/uac_benchmark_results.json`.

## 1. `hhs_care_population` (Primary Stock Target — `residual_delta_from_origin` ML Formulation)
- **Characteristics:** Highly persistent (`acf1 = 0.9977`), moderate obs-5 reporting cadence (`0.2322`), major downward regime drift (`11,516 -> ~2,484`).
- **Top Performers:** `sarima(1,1,1)(1,0,1,5)` wins **all 7 horizons** (`score = 0.7395–0.8252`), strongly outperforming persistence baselines (`obs_1`: `31.57` vs `last_value 40.27`, `lockedMAE 18.00` vs `19.71`; `cal_14d`: `151.42`, `lockedMAE 55.01`). Regularized tree delta models (`gradient_boosting`, `random_forest`) and `ets` consistently place in the challenger tier.

## 2. `hhs_discharges` (Primary Placement Flow Target)
- **Characteristics:** Strongest obs-5 reporting-week cycle (`0.4454`), Sun–Thu clustering.
- **Top Performers:** `arima` (`obs_1`, `MAE=15.76`), `gradient_boosting` (`obs_2`, `12.00`), `seasonal_naive` (`obs_3`, `23.80`), `random_forest` (`obs_6`, `17.67`), `catboost` (`cal_7d`, `18.00`), `lightgbm` (`cal_14d`, `16.44`), `ets` (`cal_30d`, `33.53`). Gradient-boosted & tree models excel at short-to-medium (`obs_2`, `obs_6`, `cal_7d`, `cal_14d`) flows using lagged cadence/day-of-week features.

## 3. `cbp_custody_population` (Secondary Upstream Stock — `sarima` Excluded)
- **Characteristics:** Weak periodic cycle (`obs5_seas = 0.0017`), irregular intake surges.
- **Top Performers:** `lightgbm` (`obs_1`, `19.81`), `moving_average` (`obs_2: 21.36`, `obs_3: 20.27`, `obs_6: 25.07`, `cal_14d: 25.88`), `catboost` (`cal_7d`, `30.81`), `arima` (`cal_30d`, `43.30`). Because short-term intake surges revert smoothly around local trends, 5-obs `moving_average` proves highly stable on intermediate steps.

## 4. `cbp_transfers` (Secondary Upstream Flow — `sarima` Excluded)
- **Characteristics:** Low obs-5 periodicity (`0.1285`), coupled closely to `cbp_custody_population` (`lag1 corr = 0.9551`).
- **Top Performers:** ML models win `5` of `7` horizons (`linear_regression` `obs_1`: `17.26`; `catboost` `obs_2`: `10.94`; `lightgbm` `obs_3`: `13.00` and `cal_7d`: `13.48`; `gradient_boosting` `obs_6`: `15.77`), leveraging upstream CBP custody population and apprehensions at origin! `moving_average` wins `cal_14d` (`18.75`) and `cal_30d` (`20.71`).

## 5. `transfer_discharge_imbalance_proxy` (Derived Proxy Target)
- **Characteristics:** Volatile net difference proxy (`cbp_transfers - hhs_discharges`, `std = 95.86`, non-identical to HHS delta).
- **Top Performers:** `linear_regression` (`obs_1`: `24.52`, `obs_2`: `18.28`), `arima` (`obs_3`: `29.19`), `random_forest` (`obs_6`: `25.58`), `moving_average` (`cal_7d`: `11.89`, `cal_14d`: `24.45`), `seasonal_naive` (`cal_30d`: `38.64`).
