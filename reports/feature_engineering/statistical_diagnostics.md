# Statistical Diagnostics Report

### `admissions`

- **Trend strength:** 0.307 (0=no trend, 1=fully trend-dominated)
- **Seasonality strength:** 0.698 (0=no seasonality, 1=fully seasonal)
- **Stationarity conclusion:** Both tests agree: series appears non-stationary (trend/seasonality likely present)
  - ADF: statistic=-1.888, p=0.3377
  - KPSS: statistic=1.941, p=0.0100
- **ACF (lags 1-30):** [0.331, -0.12, -0.178, -0.165, -0.102, 0.293, 0.676, 0.297, -0.122, -0.131, -0.156, -0.089, 0.311, 0.652, 0.242, -0.108, -0.114, -0.118, -0.093, 0.271, 0.621, 0.256, -0.112, -0.126, -0.141, -0.087, 0.291, 0.555, 0.238, -0.081]
- **PACF (lags 1-30):** [0.332, -0.259, -0.051, -0.128, -0.052, 0.364, 0.561, 0.029, -0.055, 0.111, -0.059, -0.007, 0.179, 0.306, -0.083, 0.047, 0.065, 0.031, -0.048, 0.02, 0.23, 0.022, -0.023, -0.02, -0.023, -0.026, 0.079, 0.019, 0.029, 0.054]
- **Distribution:** mean=43.382, std=9.151, skewness=-0.909, kurtosis=1.163, min=-5.000, max=59.000

### `discharges`

- **Trend strength:** 0.443 (0=no trend, 1=fully trend-dominated)
- **Seasonality strength:** 0.758 (0=no seasonality, 1=fully seasonal)
- **Stationarity conclusion:** Both tests agree: series appears non-stationary (trend/seasonality likely present)
  - ADF: statistic=-1.927, p=0.3194
  - KPSS: statistic=2.181, p=0.0100
- **ACF (lags 1-30):** [0.36, -0.117, -0.136, -0.115, -0.109, 0.297, 0.7, 0.32, -0.11, -0.117, -0.117, -0.095, 0.319, 0.648, 0.263, -0.103, -0.091, -0.118, -0.126, 0.281, 0.63, 0.263, -0.106, -0.064, -0.07, -0.057, 0.293, 0.58, 0.229, -0.092]
- **PACF (lags 1-30):** [0.361, -0.285, 0.025, -0.119, -0.061, 0.427, 0.558, -0.009, -0.037, 0.063, -0.06, 0.001, 0.225, 0.217, -0.091, 0.036, 0.06, -0.065, -0.078, 0.065, 0.191, -0.02, -0.013, 0.102, 0.057, 0.114, 0.079, 0.085, -0.038, 0.041]
- **Distribution:** mean=41.166, std=9.083, skewness=-0.572, kurtosis=-0.236, min=9.000, max=59.000

### `transfers`

- **Trend strength:** 0.510 (0=no trend, 1=fully trend-dominated)
- **Seasonality strength:** 0.146 (0=no seasonality, 1=fully seasonal)
- **Stationarity conclusion:** Both tests agree: series appears stationary
  - ADF: statistic=-8.926, p=0.0000
  - KPSS: statistic=0.016, p=0.1000
- **ACF (lags 1-30):** [0.518, 0.459, 0.403, 0.283, 0.239, 0.127, 0.003, -0.067, -0.194, -0.233, -0.309, -0.349, -0.413, -0.467, -0.476, -0.403, -0.385, -0.386, -0.268, -0.229, -0.124, -0.027, 0.043, 0.167, 0.232, 0.302, 0.365, 0.425, 0.415, 0.421]
- **PACF (lags 1-30):** [0.519, 0.263, 0.137, -0.035, 0.004, -0.095, -0.154, -0.107, -0.171, -0.077, -0.118, -0.08, -0.151, -0.169, -0.152, -0.016, -0.062, -0.159, -0.0, -0.075, -0.009, -0.017, -0.009, 0.056, 0.038, 0.054, 0.038, 0.107, -0.003, 0.055]
- **Distribution:** mean=5.023, std=2.092, skewness=0.156, kurtosis=-0.073, min=0.000, max=11.000

### `occupancy_rate`

- **Trend strength:** 0.765 (0=no trend, 1=fully trend-dominated)
- **Seasonality strength:** 0.021 (0=no seasonality, 1=fully seasonal)
- **Stationarity conclusion:** Both tests agree: series appears non-stationary (trend/seasonality likely present)
  - ADF: statistic=-0.863, p=0.8000
  - KPSS: statistic=1.836, p=0.0100
- **ACF (lags 1-30):** [0.756, 0.756, 0.761, 0.75, 0.739, 0.747, 0.744, 0.736, 0.73, 0.742, 0.735, 0.748, 0.733, 0.715, 0.738, 0.72, 0.722, 0.702, 0.72, 0.698, 0.688, 0.693, 0.673, 0.684, 0.683, 0.674, 0.667, 0.66, 0.657, 0.649]
- **PACF (lags 1-30):** [0.758, 0.436, 0.324, 0.216, 0.144, 0.163, 0.137, 0.099, 0.075, 0.122, 0.094, 0.144, 0.07, 0.001, 0.106, 0.036, 0.058, -0.032, 0.063, -0.018, -0.043, -0.017, -0.084, 0.002, -0.003, -0.013, -0.045, -0.05, -0.033, -0.043]
- **Distribution:** mean=0.600, std=0.121, skewness=-0.044, kurtosis=8.048, min=-0.200, max=1.400
