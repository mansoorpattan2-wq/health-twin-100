# UAC Feature Engineering Specification (`src/uac/feature_engineering.py`)

## 1. Summary
- **Pipeline Run ID:** `c57f1d835f95`
- **Feature Store Version:** `54f594bc1b-2026-12-04` (`data/uac_feature_store/54f594bc1b-2026-12-04/`)
- **Feature Matrix Shape:** `720` observations × `269` columns (`date` + `268` engineered features)
- **Registry Artifacts:** `reports/uac_feature_registry/uac_feature_registry.{json,md}` and `uac_feature_catalog.json`

## 2. Feature Families Implemented
1. **`UACCadenceAndGapFeatureGenerator` (5 features, known at calendar boundary `t`):**
   - `uac_obs_gap_days`: calendar days since preceding observation (`(date[t] - date[t-1]).days`)
   - `uac_is_post_multi_day_gap`: binary flag when `uac_obs_gap_days > 1`
   - `uac_obs_gap_days_lag1`: preceding observation interval length
   - `uac_is_sunday_resumption`: Sunday resumption flag after Fri/Sat non-reporting window
   - `uac_days_since_series_start`: cumulative calendar days since `2023-01-12`
2. **`UACFlowAndPressureFeatureGenerator` (8 domain features, strictly shifted `>= t-1`):**
   - `uac_discharge_to_care_ratio_lag1` (`hhs_discharges[t-1] / max(hhs_care_population[t-1], 1)`)
   - `uac_transfer_to_custody_ratio_lag1` (`cbp_transfers[t-1] / max(cbp_custody_population[t-1], 1)`)
   - `uac_cbp_to_hhs_load_ratio_lag1` (`cbp_custody_population[t-1] / max(hhs_care_population[t-1], 1)`)
   - `uac_imbalance_proxy_to_care_pct_lag1`
   - `uac_care_delta_per_obs_day_lag1`
   - `uac_net_cbp_accumulation_lag1` (`cbp_apprehensions[t-1] - cbp_transfers[t-1]`)
   - `uac_cum_imbalance_proxy_5obs_lag1`, `uac_cum_imbalance_proxy_20obs_lag1`
3. **Standard Phase 2 Temporal Generators across all 6 UAC series (`configs/uac_feature_engineering_config.yaml`):**
   - Observation-step lags `[1, 2, 3, 5, 10, 20]` (`LagFeatureGenerator`)
   - Shifted rolling statistics (`5, 10, 20` observations: `mean, median, std, min, max, q25, q75`) (`RollingStatisticsGenerator`)
   - Shifted EWMA spans `[5, 20]` (`EWMAFeatureGenerator`)
   - Shifted trend/momentum/volatility/ROC/z-score/differences (`TrendDynamicsGenerator`)
   - Calendar & cyclical encodings (`CalendarFeatureGenerator`)

## 3. Anti-Leakage & Date-Key Alignment Across All 5 Targets
Every target is aligned independently via `align_features_and_target` (date-keyed, zero positional `iloc[:len]` slicing) and verified absent from `_CONTEMPORANEOUS_OUTCOME_COLS`:

| Target | Aligned Rows | Complete-Case Rows | Features | Leakage Check | Target Mean | Target Std |
|---|---:|---:|---:|---|---:|---:|
| `hhs_care_population` | 720 | 653 | 268 | Passed (`True`) | 6061.27 | 2833.07 |
| `hhs_discharges` | 720 | 653 | 268 | Passed (`True`) | 173.41 | 125.70 |
| `cbp_custody_population` | 720 | 653 | 268 | Passed (`True`) | 171.49 | 126.35 |
| `cbp_transfers` | 720 | 653 | 268 | Passed (`True`) | 128.67 | 97.32 |
| `transfer_discharge_imbalance_proxy` | 720 | 653 | 268 | Passed (`True`) | -44.74 | 95.86 |
