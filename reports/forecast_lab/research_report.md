# HealthTwin AI — ForecastLab AI Research Report

*Generated: 2026-07-19T03:25:35.716528+00:00 | Run ID: a5e615ed6826 | Pipeline version: 1.0.0*

## Executive Summary

This dataset scores 76.7% on the Forecast Readiness Engine (moderate confidence) across 397 observations spanning 399 days. Recommended model families to benchmark next: Seasonal Naive / Moving Average (baseline), SARIMA / Exponential Smoothing (ETS), Gradient Boosting (XGBoost / LightGBM).

## Dataset Overview

# Dataset Intelligence Report

**Dataset Health Score: 99.7%**

## Coverage

- Observations: 397
- Historical coverage: 399 days
- Sampling interval: 1.00 days
- Detected frequency: daily
- Missing timestamps: 1
- Duplicate timestamps: 0
- Completeness ratio: 99.0%
- Coverage score: 99.0%

## Health Subscores

- Timestamp integrity: 99.7%
- Value completeness: 100.0%
- Calendar completeness: 99.0%
- Historical depth: 100.0%

## Target Distribution Summary

- **admissions**: mean=43.382, std=9.151, min=-5.000, max=59.000, median=46.000
- **discharges**: mean=41.166, std=9.083, min=9.000, max=59.000, median=43.000
- **transfers**: mean=5.023, std=2.092, min=0.000, max=11.000, median=5.000
- **occupancy_rate**: mean=0.600, std=0.121, min=-0.200, max=1.400, median=0.600

## Missing Value Summary

- date: 0.3% missing
- facility_id: 0.0% missing
- ward: 0.0% missing
- admissions: 0.0% missing
- discharges: 0.0% missing
- transfers: 0.0% missing
- occupancy_rate: 0.0% missing
- admissions_is_outlier: 0.0% missing
- discharges_is_outlier: 0.0% missing
- transfers_is_outlier: 0.0% missing
- occupancy_rate_is_outlier: 0.0% missing

## Trend Findings

### `admissions`

- **Overall trend slope:** -0.0159 units/day
- **Recent growth rate (7-day):** 2.09%
- **Recent acceleration:** 0.5625
- **Trend strength:** 0.307 (0=no trend, 1=trend-dominated)
- **Trend persistence:** 0.836 (fraction of windows moving in the same direction)
- **Structural shift detected:** False
- **Interpretation:** The series shows a moderate falling trend with consistent direction across recent windows. This matters for forecasting because a moderate trend component means models should either explicitly capture trend (e.g., trend feature, differencing) or risk systematically under/over-predicting as the series moves away from its historical mean.

### `discharges`

- **Overall trend slope:** -0.0159 units/day
- **Recent growth rate (7-day):** 0.67%
- **Recent acceleration:** 0.7054
- **Trend strength:** 0.443 (0=no trend, 1=trend-dominated)
- **Trend persistence:** 0.873 (fraction of windows moving in the same direction)
- **Structural shift detected:** False
- **Interpretation:** The series shows a moderate falling trend with consistent direction across recent windows. This matters for forecasting because a moderate trend component means models should either explicitly capture trend (e.g., trend feature, differencing) or risk systematically under/over-predicting as the series moves away from its historical mean.

### `transfers`

- **Overall trend slope:** -0.0003 units/day
- **Recent growth rate (7-day):** 88.89%
- **Recent acceleration:** -0.0536
- **Trend strength:** 0.510 (0=no trend, 1=trend-dominated)
- **Trend persistence:** 0.418 (fraction of windows moving in the same direction)
- **Structural shift detected:** False
- **Interpretation:** The series shows a moderate falling trend with inconsistent direction across recent windows. This matters for forecasting because a moderate trend component means models should either explicitly capture trend (e.g., trend feature, differencing) or risk systematically under/over-predicting as the series moves away from its historical mean.

### `occupancy_rate`

- **Overall trend slope:** -0.0006 units/day
- **Recent growth rate (7-day):** 6.79%
- **Recent acceleration:** 0.0018
- **Trend strength:** 0.765 (0=no trend, 1=trend-dominated)
- **Trend persistence:** 0.455 (fraction of windows moving in the same direction)
- **Structural shift detected:** True
- **Interpretation:** The series shows a strong falling trend with inconsistent direction across recent windows. This matters for forecasting because a strong trend component means models should either explicitly capture trend (e.g., trend feature, differencing) or risk systematically under/over-predicting as the series moves away from its historical mean. A structural shift was detected partway through the series — consider segmenting training data at that point.


## Seasonality Findings

### `admissions`

- **weekly** (period=7d): strength=0.698
- **monthly** (period=30d): strength=0.057
- **annual**: not testable — needs >= 1095 observations (3 full cycles), has 397

- **Dominant cycle:** weekly (strength=0.698)
- **Confidence:** high
- **Forecast implications:** Strong weekly seasonality — ensure lag-7 features and day-of-week calendar features are included; a 7-day forecast horizon should be highly learnable from this pattern alone.

### `discharges`

- **weekly** (period=7d): strength=0.758
- **monthly** (period=30d): strength=0.029
- **annual**: not testable — needs >= 1095 observations (3 full cycles), has 397

- **Dominant cycle:** weekly (strength=0.758)
- **Confidence:** high
- **Forecast implications:** Strong weekly seasonality — ensure lag-7 features and day-of-week calendar features are included; a 7-day forecast horizon should be highly learnable from this pattern alone.

### `transfers`

- **weekly** (period=7d): strength=0.146
- **monthly** (period=30d): strength=0.606
- **annual**: not testable — needs >= 1095 observations (3 full cycles), has 397

- **Dominant cycle:** monthly (strength=0.606)
- **Confidence:** high
- **Forecast implications:** Monthly-scale seasonality detected — consider month/week-of-month calendar features and a 30-day evaluation horizon.

### `occupancy_rate`

- **weekly** (period=7d): strength=0.021
- **monthly** (period=30d): strength=0.098
- **annual**: not testable — needs >= 1095 observations (3 full cycles), has 397

- **Dominant cycle:** monthly (strength=0.098)
- **Confidence:** low
- **Forecast implications:** No strong seasonal cycle detected — calendar features may add limited value; prioritize lag/trend features.


## Stationarity Assessment

### `admissions`

- **ADF:** statistic=-1.888, p=0.3377 -> non-stationary
- **KPSS:** statistic=1.941, p=0.0100 -> non-stationary
- **Variance stability ratio:** 3530.20 (unstable)
- **Recommended transformation:** first differencing
- **Reasoning:** Both ADF and KPSS agree the series is non-stationary — first-order differencing (y[t] - y[t-1]) is the standard remedy for a stochastic trend before applying models that assume stationarity (e.g., ARIMA's 'I' term).

### `discharges`

- **ADF:** statistic=-1.927, p=0.3194 -> non-stationary
- **KPSS:** statistic=2.181, p=0.0100 -> non-stationary
- **Variance stability ratio:** 18.52 (unstable)
- **Recommended transformation:** log transform
- **Reasoning:** Rolling variance shows meaningful instability (variance scales with level), which a log or Box-Cox transform directly addresses by stabilizing variance across the series' range.

### `transfers`

- **ADF:** statistic=-8.926, p=0.0000 -> stationary
- **KPSS:** statistic=0.016, p=0.1000 -> stationary
- **Variance stability ratio:** 34.80 (unstable)
- **Recommended transformation:** none (borderline — inspect visually)
- **Reasoning:** Test results are mixed and do not clearly indicate a single transformation; visual inspection of the series and its rolling statistics is recommended before deciding.

### `occupancy_rate`

- **ADF:** statistic=-0.863, p=0.8000 -> non-stationary
- **KPSS:** statistic=1.836, p=0.0100 -> non-stationary
- **Variance stability ratio:** 766.50 (unstable)
- **Recommended transformation:** first differencing
- **Reasoning:** Both ADF and KPSS agree the series is non-stationary — first-order differencing (y[t] - y[t-1]) is the standard remedy for a stochastic trend before applying models that assume stationarity (e.g., ARIMA's 'I' term).


## Change Point Analysis

### `admissions` (method: pelt)

- **2024-07-13** — mean shifted from 46.13 to 40.86 (magnitude=5.27). A moderate level decrease (~11% relative change) — worth reviewing against known operational events (policy change, capacity change, reporting-system migration) around this date; if confirmed as a genuine regime change, consider segmenting or reweighting training data at this point.

### `discharges` (method: pelt)

No structural breaks detected.

### `transfers` (method: pelt)

No structural breaks detected.

### `occupancy_rate` (method: pelt)

- **2024-02-05** — mean shifted from 0.63 to 0.73 (magnitude=0.09). A moderate level increase (~15% relative change) — worth reviewing against known operational events (policy change, capacity change, reporting-system migration) around this date; if confirmed as a genuine regime change, consider segmenting or reweighting training data at this point.
- **2024-06-08** — mean shifted from 0.73 to 0.58 (magnitude=0.15). A moderate level decrease (~21% relative change) — worth reviewing against known operational events (policy change, capacity change, reporting-system migration) around this date; if confirmed as a genuine regime change, consider segmenting or reweighting training data at this point.
- **2024-08-07** — mean shifted from 0.58 to 0.47 (magnitude=0.10). A moderate level decrease (~18% relative change) — worth reviewing against known operational events (policy change, capacity change, reporting-system migration) around this date; if confirmed as a genuine regime change, consider segmenting or reweighting training data at this point.
- **2024-12-05** — mean shifted from 0.47 to 0.60 (magnitude=0.13). A moderate level increase (~27% relative change) — worth reviewing against known operational events (policy change, capacity change, reporting-system migration) around this date; if confirmed as a genuine regime change, consider segmenting or reweighting training data at this point.


## Anomaly Summary

### `admissions`

- Method counts: {'rolling_zscore': 1, 'isolation_forest': 20, 'residual': 2}

- High-confidence anomalies (flagged by 2+ methods): 2

  - **2024-02-20**: value=-5.00, flagged by rolling_zscore, isolation_forest, residual
  - **2024-01-31**: value=59.00, flagged by isolation_forest, residual
  - **2024-02-27**: value=58.00, flagged by isolation_forest
  - **2024-02-29**: value=56.00, flagged by isolation_forest
  - **2024-03-06**: value=56.00, flagged by isolation_forest
  - **2024-04-11**: value=58.00, flagged by isolation_forest
  - **2024-04-18**: value=56.00, flagged by isolation_forest
  - **2024-05-03**: value=58.00, flagged by isolation_forest
  - **2024-05-06**: value=58.00, flagged by isolation_forest
  - **2024-06-04**: value=57.00, flagged by isolation_forest
  - **2024-06-11**: value=58.00, flagged by isolation_forest
  - **2024-08-11**: value=24.00, flagged by isolation_forest
  - **2024-08-18**: value=23.00, flagged by isolation_forest
  - **2024-08-24**: value=19.00, flagged by isolation_forest
  - **2024-08-31**: value=22.00, flagged by isolation_forest

### `discharges`

- Method counts: {'rolling_zscore': 0, 'isolation_forest': 16, 'residual': 1}

- High-confidence anomalies (flagged by 2+ methods): 1

  - **2024-10-20**: value=9.00, flagged by isolation_forest, residual
  - **2024-03-20**: value=57.00, flagged by isolation_forest
  - **2024-04-11**: value=58.00, flagged by isolation_forest
  - **2024-05-06**: value=59.00, flagged by isolation_forest
  - **2024-05-17**: value=56.00, flagged by isolation_forest
  - **2024-06-25**: value=56.00, flagged by isolation_forest
  - **2024-07-04**: value=57.00, flagged by isolation_forest
  - **2024-07-06**: value=23.00, flagged by isolation_forest
  - **2024-07-08**: value=56.00, flagged by isolation_forest
  - **2024-07-27**: value=20.00, flagged by isolation_forest
  - **2024-08-11**: value=21.00, flagged by isolation_forest
  - **2024-08-17**: value=18.00, flagged by isolation_forest
  - **2024-08-24**: value=17.00, flagged by isolation_forest
  - **2024-08-31**: value=21.00, flagged by isolation_forest
  - **2024-11-24**: value=19.00, flagged by isolation_forest

### `transfers`

- Method counts: {'rolling_zscore': 0, 'isolation_forest': 13, 'residual': 0}

- High-confidence anomalies (flagged by 2+ methods): 0

  - **2024-01-24**: value=0.00, flagged by isolation_forest
  - **2024-01-25**: value=0.00, flagged by isolation_forest
  - **2024-02-08**: value=10.00, flagged by isolation_forest
  - **2024-02-10**: value=10.00, flagged by isolation_forest
  - **2024-03-29**: value=0.00, flagged by isolation_forest
  - **2024-05-05**: value=10.00, flagged by isolation_forest
  - **2024-05-27**: value=0.00, flagged by isolation_forest
  - **2024-05-29**: value=0.00, flagged by isolation_forest
  - **2024-06-06**: value=10.00, flagged by isolation_forest
  - **2024-10-04**: value=11.00, flagged by isolation_forest
  - **2025-01-01**: value=11.00, flagged by isolation_forest
  - **2025-01-02**: value=10.00, flagged by isolation_forest
  - **2025-01-30**: value=10.00, flagged by isolation_forest

### `occupancy_rate`

- Method counts: {'rolling_zscore': 2, 'isolation_forest': 20, 'residual': 2}

- High-confidence anomalies (flagged by 2+ methods): 2

  - **2024-04-10**: value=1.40, flagged by rolling_zscore, isolation_forest, residual
  - **2024-07-19**: value=-0.20, flagged by rolling_zscore, isolation_forest, residual
  - **2024-02-28**: value=0.78, flagged by isolation_forest
  - **2024-03-11**: value=0.79, flagged by isolation_forest
  - **2024-03-12**: value=0.78, flagged by isolation_forest
  - **2024-03-21**: value=0.78, flagged by isolation_forest
  - **2024-03-29**: value=0.81, flagged by isolation_forest
  - **2024-04-17**: value=0.78, flagged by isolation_forest
  - **2024-04-25**: value=0.79, flagged by isolation_forest
  - **2024-05-18**: value=0.79, flagged by isolation_forest
  - **2024-08-25**: value=0.39, flagged by isolation_forest
  - **2024-09-23**: value=0.41, flagged by isolation_forest
  - **2024-09-24**: value=0.41, flagged by isolation_forest
  - **2024-09-25**: value=0.41, flagged by isolation_forest
  - **2024-09-26**: value=0.40, flagged by isolation_forest


## Correlation Insights

# Feature Relationship Report

- High-correlation pairs (>= threshold): 383
- Feature clusters found: 32
- Features flagged for multicollinearity (VIF): 10

**Redundancy summary:** Of 182 numeric features, 383 pairs exceed the correlation threshold and 10 show high multicollinearity (VIF). This is expected given Phase 2 generated multiple rolling/EWMA variants over shared windows; apply the Phase 2 correlation_filter selector or drop flagged features before training linear models, which are more sensitive to multicollinearity than tree-based models.

## Top High-Correlation Pairs

- `admissions_growth_rate_7` <-> `admissions_roc_7`: 1.000
- `admissions_momentum_7` <-> `admissions_diff_7`: 1.000
- `discharges_growth_rate_7` <-> `discharges_roc_7`: 1.000
- `discharges_momentum_7` <-> `discharges_diff_7`: 1.000
- `transfers_growth_rate_7` <-> `transfers_roc_7`: 1.000
- `transfers_momentum_7` <-> `transfers_diff_7`: 1.000
- `occupancy_rate_growth_rate_7` <-> `occupancy_rate_roc_7`: 1.000
- `occupancy_rate_momentum_7` <-> `occupancy_rate_diff_7`: 1.000
- `admissions_cumulative_sum` <-> `discharges_cumulative_sum`: 1.000
- `admissions_cumulative_sum` <-> `transfers_cumulative_sum`: 0.999
- `discharges_cumulative_sum` <-> `transfers_cumulative_sum`: 0.999
- `discharges_cumulative_sum` <-> `occupancy_rate_cumulative_sum`: 0.999
- `admissions_cumulative_sum` <-> `occupancy_rate_cumulative_sum`: 0.998
- `occupancy_rate_rolling_30_mean` <-> `occupancy_rate_ewma_30`: 0.998
- `discharges_rolling_30_std` <-> `discharges_rolling_30_var`: 0.998
- `occupancy_rate_rolling_30_median` <-> `occupancy_rate_rolling_30_q25`: 0.998
- `occupancy_rate_rolling_30_median` <-> `occupancy_rate_rolling_30_q75`: 0.997
- `occupancy_rate_rolling_14_median` <-> `occupancy_rate_rolling_14_q75`: 0.997
- `occupancy_rate_rolling_14_median` <-> `occupancy_rate_rolling_14_q25`: 0.996
- `occupancy_rate_rolling_30_mean` <-> `occupancy_rate_rolling_30_median`: 0.996

## Feature Clusters

- Cluster 33: admissions_lag_1, admissions_rolling_zscore_14
- Cluster 32: discharges_lag_1, discharges_rolling_zscore_14
- Cluster 94: admissions_rolling_7_mean, admissions_rolling_7_q25
- Cluster 59: admissions_rolling_7_std, admissions_rolling_7_var
- Cluster 86: admissions_rolling_14_mean, admissions_rolling_14_median, admissions_rolling_14_q75, discharges_rolling_14_mean, discharges_rolling_14_median, discharges_rolling_14_q75
- Cluster 57: admissions_rolling_14_std, admissions_rolling_14_var, admissions_volatility_14
- Cluster 85: admissions_rolling_30_mean, admissions_rolling_30_median, admissions_rolling_30_q75, discharges_rolling_30_mean, discharges_rolling_30_median, discharges_rolling_30_q75, occupancy_rate_rolling_7_mean, occupancy_rate_rolling_7_median ...
- Cluster 55: admissions_rolling_30_std, admissions_rolling_30_var
- Cluster 81: discharges_rolling_7_mean, discharges_rolling_7_q75
- Cluster 52: discharges_rolling_7_std, discharges_rolling_7_var
- Cluster 53: discharges_rolling_14_std, discharges_rolling_14_var
- Cluster 51: discharges_rolling_30_std, discharges_rolling_30_var
- Cluster 11: transfers_rolling_7_mean, transfers_rolling_7_median, transfers_rolling_7_q25, transfers_rolling_7_q75, transfers_ewma_7
- Cluster 100: transfers_rolling_7_std, transfers_rolling_7_var
- Cluster 15: transfers_rolling_14_mean, transfers_rolling_14_median, transfers_ewma_30
- Cluster 101: transfers_rolling_14_std, transfers_rolling_14_var
- Cluster 104: transfers_rolling_30_std, transfers_rolling_30_var
- Cluster 108: occupancy_rate_rolling_7_std, occupancy_rate_rolling_7_var
- Cluster 109: occupancy_rate_rolling_14_std, occupancy_rate_rolling_14_var, occupancy_rate_volatility_14
- Cluster 107: occupancy_rate_rolling_30_std, occupancy_rate_rolling_30_var
- Cluster 96: admissions_ewma_7, discharges_ewma_7
- Cluster 1: admissions_growth_rate_7, admissions_roc_7
- Cluster 3: admissions_momentum_7, admissions_diff_7
- Cluster 65: admissions_cumulative_sum, discharges_cumulative_sum, transfers_cumulative_sum, occupancy_rate_cumulative_sum
- Cluster 5: discharges_growth_rate_7, discharges_roc_7
- Cluster 4: discharges_momentum_7, discharges_diff_7
- Cluster 35: discharges_roc_1, discharges_diff_1
- Cluster 23: transfers_growth_rate_7, transfers_roc_7
- Cluster 22: transfers_momentum_7, transfers_diff_7
- Cluster 110: occupancy_rate_growth_rate_7, occupancy_rate_roc_7
- Cluster 112: occupancy_rate_momentum_7, occupancy_rate_diff_7
- Cluster 71: week_of_year, month, quarter

## Multicollinearity Flags (VIF)

- `admissions_rolling_7_std`: VIF=89.5
- `admissions_rolling_7_var`: VIF=30.1
- `admissions_rolling_14_mean`: VIF=19.6
- `admissions_rolling_14_median`: VIF=14.5
- `admissions_rolling_7_mean`: VIF=inf
- `admissions_rolling_7_median`: VIF=inf
- `admissions_rolling_7_min`: VIF=inf
- `admissions_rolling_7_max`: VIF=inf
- `admissions_rolling_7_q25`: VIF=inf
- `admissions_rolling_7_q75`: VIF=inf

### Distribution Findings

### `admissions`

- **Skewness:** -0.909 | **Kurtosis:** 1.163
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 2 (0.5%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is left-skewed and heavy-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.

### `discharges`

- **Skewness:** -0.572 | **Kurtosis:** -0.236
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 1 (0.3%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is left-skewed and moderate-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.

### `transfers`

- **Skewness:** 0.156 | **Kurtosis:** -0.073
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 13 (3.3%)
- **Distribution shift (first half vs. second half, KS test):** p=0.5542 -> no shift detected
- **Interpretation:** The distribution is roughly symmetric and moderate-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. 3.3% of observations are IQR outliers.

### `occupancy_rate`

- **Skewness:** -0.044 | **Kurtosis:** 8.048
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 2 (0.5%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is roughly symmetric and heavy-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.


## Forecast Readiness

# Forecast Readiness Report

**Overall Readiness Score: 76.7%**
**Confidence:** moderate — dimension scores disagree substantially, indicating uneven readiness

## Dimension Scores

- Data Quality: 99.7%
- Historical Depth: 100.0%
- Trend Clarity: 50.6%
- Seasonality Strength: 54.0%
- Stationarity: 25.0%
- Missingness: 100.0%
- Feature Richness: 100.0%
- Operational Stability: 98.4%

## Improvement Recommendations

- Apply the transformation recommended by the Stationarity Lab before using models that assume stationarity.

## Model Strategy Recommendations

### Seasonal Naive / Moving Average (baseline) — ✅ RECOMMENDED

- **Evidence:** Always included as the mandatory accuracy floor (seasonality strength observed: 0.54)
- **Advantages:** Zero training cost; Fully interpretable; Surprisingly hard to beat on strongly seasonal data
- **Limitations:** Cannot adapt to trend or structural change; No uncertainty quantification beyond historical spread
- **Computational cost:** negligible
- **Interpretability:** complete
- **Data requirements:** minimal — works with as little as 21 days of history

### SARIMA / Exponential Smoothing (ETS) — ✅ RECOMMENDED

- **Evidence:** 399 days of history; seasonality strength 0.54; stationary fraction 0.25
- **Advantages:** Interpretable parameters; Well-understood confidence intervals; Strong on regular seasonal patterns with limited data
- **Limitations:** Assumes fairly stable seasonal structure; Struggles with irregular events unless modeled as exogenous regressors
- **Computational cost:** low
- **Interpretability:** high
- **Data requirements:** at least ~3 full seasonal cycles (>=90 days for weekly seasonality) for stable parameter estimation

### Gradient Boosting (XGBoost / LightGBM) — ✅ RECOMMENDED

- **Evidence:** 399 days of history; 182 engineered features available from Phase 2
- **Advantages:** Captures nonlinearities and interactions automatically; Handles many exogenous features naturally; Strong general tabular performance
- **Limitations:** No native sense of time — relies entirely on engineered features; Cannot extrapolate beyond the observed target range
- **Computational cost:** low-to-moderate
- **Interpretability:** moderate (via SHAP)
- **Data requirements:** benefits from a rich feature set (>=~20 features) and moderate history (>=60 days)

### Regularized Linear Regression (Ridge/Lasso) on engineered features — ⛔ NOT RECOMMENDED YET

- **Evidence:** stationary fraction across target series: 0.25; 182 features available
- **Advantages:** Fast, fully interpretable coefficients; Good sanity-check baseline above seasonal naive
- **Limitations:** Sensitive to multicollinearity — check the Correlation Lab's VIF flags first; Assumes linear relationships
- **Computational cost:** negligible
- **Interpretability:** complete
- **Data requirements:** stationary or well-transformed input series recommended (see Stationarity Lab)

### Deep Learning (LSTM / Temporal Fusion Transformer) — ⛔ NOT RECOMMENDED YET

- **Evidence:** 399 days of history (recommend >=730 for LSTM/TFT); 182 features
- **Advantages:** Can model complex nonlinear temporal dependencies; TFT offers native interpretability via attention/variable-selection weights
- **Limitations:** Data-hungry — high overfitting risk on a single facility's daily series; Harder to explain to non-technical stakeholders than SHAP-on-tabular; Heavier infra/maintenance cost
- **Computational cost:** high
- **Interpretability:** low (LSTM) to moderate (TFT)
- **Data requirements:** multi-year and/or multi-facility pooled history strongly recommended before considering this family


## Operational Risks

- Overall high-confidence anomaly rate: 0.31% across target columns.
- 5 structural break(s) detected across target columns; review against known operational events.
- 10 engineered feature(s) flagged for multicollinearity — avoid these in linear model baselines without the Phase 2 correlation filter applied.

## Limitations

- Autocorrelation lab uses `statsmodels` sample size for lag testing.
- This is a rules-based, evidence-linked strategy engine — it does not train or validate any model itself; all recommendations must still be confirmed empirically in Phase 4 benchmarking.
- Structural break and anomaly detection are univariate per target column; multivariate joint anomalies are not modeled in this phase.
- Seasonality/trend strength estimates on short series (<90 days) carry low confidence, as flagged explicitly in the relevant lab outputs.

## Future Work

- Phase 4 (Model Benchmark Suite): benchmark the recommended model families above using walk-forward validation, per the Master Prompt 2 benchmarking protocol.
- Wire the Correlation Lab's `multicollinearity_flags` and the Phase 2 `correlation_filter` selector together automatically ahead of linear-model training.
- Extend the Change Point Lab and Anomaly Lab outputs into the Decision Intelligence Layer's alerting rules once Phase 4 forecasts are available.
- Distribution shift and change-point findings from this phase should inform Phase 4's expanding-vs-rolling window choice per series.
