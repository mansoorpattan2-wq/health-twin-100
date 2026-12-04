# UAC ForecastLab Time-Series Research & Readiness Report

- **Run ID:** `33b4f9cc8858`
- **Sample Size:** `720` populated reporting observations (`1075` calendar days: `2023-01-12` to `2025-12-21`)
- **Composite Forecast Readiness Score:** **69.8%** (`moderate — dimension scores disagree substantially, indicating uneven readiness`)
- **Cadence Policy:** Observation-indexed across Sun–Thu releases; missing Friday/Saturday & holidays preserved without interpolation.

## Per-Target Forecasting Readiness Summary

| Target | Overall Readiness | Confidence | Trend Strength | Obs-5 Seasonality | ADF Stat. | KPSS Stat. | Recommended Transform | Change Points | Anomalies |
|---|---:|---|---:|---:|---|---|---|---:|---:|
| `hhs_care_population` | 70.8% | moderate — dimension scores disagree substantially, indicating uneven readiness | 0.999 | 0.232 | False | False | log transform | 4 | 36 |
| `hhs_discharges` | 73.3% | moderate — dimension scores disagree substantially, indicating uneven readiness | 0.925 | 0.445 | False | False | first differencing | 4 | 36 |
| `cbp_custody_population` | 66.6% | moderate — dimension scores disagree substantially, indicating uneven readiness | 0.916 | 0.002 | False | False | log transform | 5 | 35 |
| `cbp_transfers` | 68.5% | moderate — dimension scores disagree substantially, indicating uneven readiness | 0.920 | 0.129 | False | False | first differencing | 5 | 36 |
| `transfer_discharge_imbalance_proxy` | 69.7% | moderate — dimension scores disagree substantially, indicating uneven readiness | 0.781 | 0.300 | True | False | seasonal differencing (evaluate empirically) | 4 | 36 |

## Model Family Readiness (Prepared for Phase 0.3 — Not Executed Yet)

### Seasonal Naive / Moving Average (baseline) — ✅ RECOMMENDED

- **Evidence:** Always included as the mandatory accuracy floor (seasonality strength observed: 0.22)
- **Advantages:** Zero training cost; Fully interpretable; Surprisingly hard to beat on strongly seasonal data
- **Limitations:** Cannot adapt to trend or structural change; No uncertainty quantification beyond historical spread
- **Computational cost:** negligible
- **Interpretability:** complete
- **Data requirements:** minimal — works with as little as 21 days of history

### SARIMA / Exponential Smoothing (ETS) — ⛔ NOT RECOMMENDED YET

- **Evidence:** 720 days of history; seasonality strength 0.22; stationary fraction 0.00
- **Advantages:** Interpretable parameters; Well-understood confidence intervals; Strong on regular seasonal patterns with limited data
- **Limitations:** Assumes fairly stable seasonal structure; Struggles with irregular events unless modeled as exogenous regressors
- **Computational cost:** low
- **Interpretability:** high
- **Data requirements:** at least ~3 full seasonal cycles (>=90 days for weekly seasonality) for stable parameter estimation

### Gradient Boosting (XGBoost / LightGBM) — ✅ RECOMMENDED

- **Evidence:** 720 days of history; 268 engineered features available from Phase 2
- **Advantages:** Captures nonlinearities and interactions automatically; Handles many exogenous features naturally; Strong general tabular performance
- **Limitations:** No native sense of time — relies entirely on engineered features; Cannot extrapolate beyond the observed target range
- **Computational cost:** low-to-moderate
- **Interpretability:** moderate (via SHAP)
- **Data requirements:** benefits from a rich feature set (>=~20 features) and moderate history (>=60 days)

### Regularized Linear Regression (Ridge/Lasso) on engineered features — ⛔ NOT RECOMMENDED YET

- **Evidence:** stationary fraction across target series: 0.00; 268 features available
- **Advantages:** Fast, fully interpretable coefficients; Good sanity-check baseline above seasonal naive
- **Limitations:** Sensitive to multicollinearity — check the Correlation Lab's VIF flags first; Assumes linear relationships
- **Computational cost:** negligible
- **Interpretability:** complete
- **Data requirements:** stationary or well-transformed input series recommended (see Stationarity Lab)

### Deep Learning (LSTM / Temporal Fusion Transformer) — ⛔ NOT RECOMMENDED YET

- **Evidence:** 720 days of history (recommend >=730 for LSTM/TFT); 268 features
- **Advantages:** Can model complex nonlinear temporal dependencies; TFT offers native interpretability via attention/variable-selection weights
- **Limitations:** Data-hungry — high overfitting risk on a single facility's daily series; Harder to explain to non-technical stakeholders than SHAP-on-tabular; Heavier infra/maintenance cost
- **Computational cost:** high
- **Interpretability:** low (LSTM) to moderate (TFT)
- **Data requirements:** multi-year and/or multi-facility pooled history strongly recommended before considering this family


## Stationarity & Structural Shifts by Series

### `hhs_care_population`

- **ADF:** statistic=-1.027, p=0.7433 -> non-stationary
- **KPSS:** statistic=3.248, p=0.0100 -> non-stationary
- **Variance stability ratio:** 48947.99 (unstable)
- **Recommended transformation:** log transform
- **Reasoning:** Rolling variance shows meaningful instability (variance scales with level), which a log or Box-Cox transform directly addresses by stabilizing variance across the series' range.

### `hhs_care_population`

- **Skewness:** -0.115 | **Kurtosis:** -1.139
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 0 (0.0%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is roughly symmetric and light-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.

### `hhs_discharges`

- **ADF:** statistic=-0.707, p=0.8451 -> non-stationary
- **KPSS:** statistic=3.482, p=0.0100 -> non-stationary
- **Variance stability ratio:** 14918.35 (unstable)
- **Recommended transformation:** first differencing
- **Reasoning:** Both ADF and KPSS agree the series is non-stationary — first-order differencing (y[t] - y[t-1]) is the standard remedy for a stochastic trend before applying models that assume stationarity (e.g., ARIMA's 'I' term).

### `hhs_discharges`

- **Skewness:** 0.144 | **Kurtosis:** -0.902
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 0 (0.0%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is roughly symmetric and moderate-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.

### `cbp_custody_population`

- **ADF:** statistic=-2.292, p=0.1746 -> non-stationary
- **KPSS:** statistic=1.845, p=0.0100 -> non-stationary
- **Variance stability ratio:** 4764.91 (unstable)
- **Recommended transformation:** log transform
- **Reasoning:** Rolling variance shows meaningful instability (variance scales with level), which a log or Box-Cox transform directly addresses by stabilizing variance across the series' range.

### `cbp_custody_population`

- **Skewness:** 0.325 | **Kurtosis:** -0.819
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 0 (0.0%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is roughly symmetric and moderate-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.

### `cbp_transfers`

- **ADF:** statistic=-1.895, p=0.3342 -> non-stationary
- **KPSS:** statistic=2.097, p=0.0100 -> non-stationary
- **Variance stability ratio:** 14865.50 (unstable)
- **Recommended transformation:** first differencing
- **Reasoning:** Both ADF and KPSS agree the series is non-stationary — first-order differencing (y[t] - y[t-1]) is the standard remedy for a stochastic trend before applying models that assume stationarity (e.g., ARIMA's 'I' term).

### `cbp_transfers`

- **Skewness:** 0.133 | **Kurtosis:** -0.965
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 0 (0.0%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is roughly symmetric and moderate-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.

### `transfer_discharge_imbalance_proxy`

- **ADF:** statistic=-2.971, p=0.0377 -> stationary
- **KPSS:** statistic=1.816, p=0.0100 -> non-stationary
- **Variance stability ratio:** 2364.28 (unstable)
- **Recommended transformation:** seasonal differencing (evaluate empirically)
- **Reasoning:** ADF and KPSS disagree, which often indicates trend-stationarity (stationary around a deterministic trend/seasonal pattern) rather than a unit root — seasonal differencing (y[t] - y[t-period]) is worth testing empirically rather than assuming first differencing is needed.

### `transfer_discharge_imbalance_proxy`

- **Skewness:** -1.003 | **Kurtosis:** 1.304
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 35 (4.9%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is left-skewed and heavy-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. 4.9% of observations are IQR outliers. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.

### `cbp_apprehensions`

- **ADF:** statistic=-2.026, p=0.2752 -> non-stationary
- **KPSS:** statistic=2.143, p=0.0100 -> non-stationary
- **Variance stability ratio:** 17242.43 (unstable)
- **Recommended transformation:** first differencing
- **Reasoning:** Both ADF and KPSS agree the series is non-stationary — first-order differencing (y[t] - y[t-1]) is the standard remedy for a stochastic trend before applying models that assume stationarity (e.g., ARIMA's 'I' term).

### `cbp_apprehensions`

- **Skewness:** 0.311 | **Kurtosis:** -0.826
- **Normality (Shapiro-Wilk):** p=0.0000 -> not normal
- **Outliers (IQR method):** 0 (0.0%)
- **Distribution shift (first half vs. second half, KS test):** p=0.0000 -> shift detected
- **Interpretation:** The distribution is roughly symmetric and moderate-tailed; it is not well-approximated by a normal distribution — prefer models/metrics robust to non-normality (e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals. A distribution shift was detected between the first and second half of the series — treat early-period statistics with caution when used to inform current operations.
