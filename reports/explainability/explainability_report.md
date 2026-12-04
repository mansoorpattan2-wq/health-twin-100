# HealthTwin AI — ExplainX AI Explainability Report

*Generated: 2026-07-20T09:30:49.011674+00:00 | Run ID: fcc043f17aa9 | Pipeline version: 1.0.0*

## Executive Summary

**Important:** the Phase 4 champion model is `seasonal_naive`, a baseline that uses no engineered features and therefore has no SHAP-based explanation to compute — its entire logic is natively transparent ('repeat the value from exactly one week ago'), which is itself its explanation. The SHAP-based analysis throughout this report is instead run against `xgboost`, the best feature-based **challenger** from Phase 4, explicitly for demonstration and comparison — it is not a substitute explanation of the champion's behavior. Trust Score for `xgboost`: 81/100 (High confidence).

## Champion Model Explanation

`seasonal_naive` forecasts by repeating the value observed exactly one seasonal period (7 days) earlier — a fully transparent, deterministic rule with no learned parameters and no feature dependency, per Phase 4's Model Card for this model.

## Global Drivers

### Global Explainability — `xgboost`

**Ranking stability (bootstrap):** 0.997 (stable)

**Top drivers (SHAP):** `day_of_week`, `occupancy_rate_lag_1`, `occupancy_rate_rolling_14_max`, `occupancy_rate_rolling_30_mean`, `day_of_year_sin`

**Weak predictors (bottom-ranked, candidates for removal):** `year`, `is_weekend`, `is_month_start`, `is_quarter_start`, `is_holiday`

The model's forecasts are driven primarily by `day_of_week`, `occupancy_rate_lag_1`, `occupancy_rate_rolling_14_max`. SHAP and permutation importance agree on 5/5 top features. Ranking stability across bootstrap resamples is high (1.00), meaning the identified top drivers would very likely remain the same if trained on a slightly different sample of historical days.


## Local Prediction Analysis

### Prediction for 2025-01-30 (row 391)

- **Base value:** 43.365
- **Predicted value:** 51.233
- **Reconstruction check:** base + contributions = 51.233 (error=0.00001)

**Top positive contributors (pushed the forecast up):**

- `day_of_week`: +4.798
- `occupancy_rate_lag_1`: +0.881
- `occupancy_rate_rolling_30_mean`: +0.744
- `day_of_year_sin`: +0.584
- `transfers_acceleration_7`: +0.257

**Top negative contributors (pushed the forecast down):**

- `admissions_volatility_14`: -0.284
- `occupancy_rate_rolling_14_max`: -0.237
- `discharges_trend_slope_14`: -0.173
- `transfers_momentum_7`: -0.154
- `admissions_lag_14`: -0.149
### Prediction for 2025-01-31 (row 392)

- **Base value:** 43.365
- **Predicted value:** 53.665
- **Reconstruction check:** base + contributions = 53.665 (error=0.00000)

**Top positive contributors (pushed the forecast up):**

- `day_of_week`: +4.138
- `occupancy_rate_lag_1`: +1.037
- `occupancy_rate_rolling_30_mean`: +0.756
- `day_of_year_sin`: +0.593
- `transfers_acceleration_7`: +0.469

**Top negative contributors (pushed the forecast down):**

- `discharges_growth_rate_7`: -0.221
- `discharges_lag_7`: -0.210
- `discharges_rolling_14_std`: -0.156
- `transfers_rolling_zscore_14`: -0.072
- `occupancy_rate_acceleration_7`: -0.054
### Prediction for 2025-02-01 (row 393)

- **Base value:** 43.365
- **Predicted value:** 36.087
- **Reconstruction check:** base + contributions = 36.087 (error=0.00000)

**Top positive contributors (pushed the forecast up):**

- `occupancy_rate_rolling_14_max`: +1.893
- `occupancy_rate_lag_1`: +0.474
- `admissions_rolling_30_std`: +0.361
- `transfers_acceleration_7`: +0.311
- `occupancy_rate_rolling_30_mean`: +0.310

**Top negative contributors (pushed the forecast down):**

- `day_of_week`: -10.709
- `admissions_volatility_14`: -0.215
- `transfers_rolling_14_median`: -0.206
- `discharges_lag_7`: -0.192
- `admissions_cumulative_sum`: -0.177
### Prediction for 2025-02-02 (row 394)

- **Base value:** 43.365
- **Predicted value:** 36.880
- **Reconstruction check:** base + contributions = 36.880 (error=0.00002)

**Top positive contributors (pushed the forecast up):**

- `occupancy_rate_rolling_14_max`: +1.939
- `transfers_acceleration_7`: +0.432
- `admissions_rolling_30_std`: +0.351
- `occupancy_rate_lag_1`: +0.338
- `occupancy_rate_rolling_7_q75`: +0.313

**Top negative contributors (pushed the forecast down):**

- `day_of_week`: -10.390
- `discharges_growth_rate_7`: -0.221
- `transfers_rolling_14_median`: -0.206
- `discharges_lag_7`: -0.174
- `discharges_lag_1`: -0.140
### Prediction for 2025-02-03 (row 395)

- **Base value:** 43.365
- **Predicted value:** 48.387
- **Reconstruction check:** base + contributions = 48.387 (error=0.00000)

**Top positive contributors (pushed the forecast up):**

- `day_of_week`: +4.093
- `occupancy_rate_rolling_30_mean`: +0.730
- `day_of_year_sin`: +0.627
- `occupancy_rate_lag_1`: +0.580
- `occupancy_rate_rolling_14_max`: +0.410

**Top negative contributors (pushed the forecast down):**

- `occupancy_rate_growth_rate_7`: -0.639
- `discharges_rolling_14_std`: -0.228
- `transfers_acceleration_7`: -0.195
- `discharges_growth_rate_7`: -0.192
- `discharges_trend_slope_14`: -0.172

## Interaction Findings

### Feature Interactions — `xgboost`

Analyzed top 8 features.

**Top interaction pairs:**

- `day_of_week` × `occupancy_rate_rolling_14_max`: 0.5273
- `day_of_week` × `occupancy_rate_lag_1`: 0.2010
- `day_of_week` × `occupancy_rate_rolling_30_mean`: 0.1681
- `day_of_week` × `day_of_year_sin`: 0.1142
- `occupancy_rate_lag_1` × `admissions_rolling_14_mean`: 0.0661
- `day_of_week` × `discharges_rolling_14_std`: 0.0477
- `day_of_week` × `admissions_rolling_14_mean`: 0.0468
- `occupancy_rate_lag_1` × `day_of_year_sin`: 0.0270
- `day_of_week` × `transfers_acceleration_7`: 0.0242
- `occupancy_rate_lag_1` × `occupancy_rate_rolling_30_mean`: 0.0228

The strongest interaction is between `day_of_week` and `occupancy_rate_rolling_14_max` (strength=0.5273), meaning the model's use of one of these features depends on the value of the other — e.g., a calendar feature's effect may differ depending on the recent trend level, rather than contributing independently. Interactions below this magnitude are comparatively minor and the model's behavior is reasonably approximated as additive across those feature pairs.


## Sensitivity Analysis

### Sensitivity Analysis — `xgboost` (row 395)

- **Most sensitive feature:** `occupancy_rate_rolling_30_mean`
- **Robustness score:** 0.983 (0=fragile, 1=robust)

This forecast is most sensitive to `occupancy_rate_rolling_30_mean` among the features tested. Overall the forecast is robust to the perturbation magnitudes tested (robustness=0.98). No threshold-like discontinuities were detected.


## Counterfactual Examples

### Counterfactual — row 395, target change -15%

- Original prediction: 48.387
- Target prediction: 41.129
- Achieved prediction: 35.214

**Changes required:**

- `day_of_week`: 0.000 → 5.053

Changing `day_of_week` from 0.00 to 5.05 moves the forecast toward a 15% decrease, achieving a prediction of 35.21, close to the 41.13 target.

### Counterfactual — row 395, target change +15%

- Original prediction: 48.387
- Target prediction: 55.645
- Achieved prediction: 50.253

**Changes required:**

- `day_of_week`: 0.000 → 4.105
- `occupancy_rate_lag_1`: 0.727 → 0.811

Changing `day_of_week` from 0.00 to 4.11; `occupancy_rate_lag_1` from 0.73 to 0.81 moves the forecast toward a 15% increase, achieving a prediction of 50.25, close to the 55.65 target.


## Drift Assessment

### Drift & Stability — `xgboost`

- **Prediction drift:** PSI=0.8450 (significant)
- **Importance ranking drift:** correlation=0.948 (1.0=no drift, 0=fully reshuffled)
- **Concept drift indicator:** insufficient fold history to assess concept drift

**Features with the most distributional drift:**

- `admissions_cumulative_sum`: PSI=15.1944 (significant)
- `discharges_cumulative_sum`: PSI=15.1944 (significant)
- `transfers_cumulative_sum`: PSI=15.1944 (significant)
- `occupancy_rate_cumulative_sum`: PSI=15.1944 (significant)
- `admissions_rolling_30_min`: PSI=11.8343 (significant)
- `week_of_year`: PSI=11.3454 (significant)
- `occupancy_rate_rolling_30_median`: PSI=11.0336 (significant)
- `occupancy_rate_rolling_30_max`: PSI=10.4615 (significant)

119 feature(s) show significant distributional drift and 30 show moderate drift between early and late history. Prediction output drift is significant. Feature importance rankings are stable over time (correlation=0.95). Insufficient fold history to assess concept drift.


## Trust Score

# Trust Score

**80.6 / 100** — High confidence

## Component Scores

- Model Stability: 69.2%
- Explanation Consistency: 99.7%
- Prediction Confidence: 59.7%
- Data Quality: 99.7%
- Forecast Readiness: 76.7%

## Warnings

None.

## Recommendations

None.

## Responsible AI Notes

# Responsible AI Report

## Missing Value Sensitivity

- `occupancy_rate_lag_1`: 1.4% relative prediction shift when imputed to median
- `day_of_week`: 0.0% relative prediction shift when imputed to median
- `occupancy_rate_rolling_14_max`: 0.0% relative prediction shift when imputed to median
- `occupancy_rate_rolling_30_mean`: 0.0% relative prediction shift when imputed to median
- `day_of_year_sin`: 0.0% relative prediction shift when imputed to median

## Outlier Sensitivity

- `day_of_week`: 27.2% relative prediction shift under an extreme (1st/99th percentile) value
- `occupancy_rate_lag_1`: 2.6% relative prediction shift under an extreme (1st/99th percentile) value
- `occupancy_rate_rolling_14_max`: 0.0% relative prediction shift under an extreme (1st/99th percentile) value
- `occupancy_rate_rolling_30_mean`: 0.0% relative prediction shift under an extreme (1st/99th percentile) value
- `day_of_year_sin`: 0.0% relative prediction shift under an extreme (1st/99th percentile) value

## Feature Dominance

No single feature dominates (`day_of_week` is highest at 38.8%).

## Explanation Consistency: 99.7%

## Limitations

- Missing-value and outlier sensitivity are tested one feature at a time (ceteris paribus); simultaneous multi-feature failures are not modeled.
- Feature dominance is measured via SHAP importance share, not causal necessity — a dominant feature is not necessarily wrong, but does represent a single point of failure worth monitoring.
- These checks evaluate the model in isolation; they do not evaluate the upstream Phase 1/2 pipelines that produce the features being tested.

## Ethical Considerations for Healthcare Operations Forecasting

This model forecasts OPERATIONAL demand metrics (admissions, discharges, transfers, occupancy) for capacity planning — it does not diagnose patients, assess clinical risk, or recommend treatment, and must never be repurposed to do so without an entirely separate validation process specific to clinical use. Forecast errors affect staffing and resource planning decisions, not direct patient care decisions; nonetheless, systematic under-forecasting could indirectly contribute to under-staffing, so the Trust Score and this Responsible AI report should be reviewed by an operations lead before the model is used to reduce planned staffing below historical baselines.


## Operational Interpretation

For `xgboost`, the top operational drivers (day_of_week, occupancy_rate_lag_1, occupancy_rate_rolling_14_max) should be monitored for data-quality issues with elevated priority, since forecast quality depends on them most heavily.

## Limitations

- SHAP-based modules apply only to feature-based models; the actual Phase 4 champion (a baseline) is explained natively instead, not via SHAP — see the executive summary.
- Interaction analysis is capped to the top-K features and a row subsample for runtime reasons.
- Counterfactual search is greedy and bounded to historically observed feature ranges; it may not find a counterfactual for large requested changes.
- Drift analysis compares only two halves of available history, not a continuous timeline.

## Future Work

- Feed this report's trust score and drift snapshot into Phase 6's Decision Intelligence Engine.
- Re-run this pipeline whenever Phase 4 promotes a new champion, so explainability always tracks the currently deployed model.
- If a future feature-based model becomes champion, this pipeline explains it directly with no configuration change needed.
