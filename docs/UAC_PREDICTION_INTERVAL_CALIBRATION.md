# UAC Prediction Interval Calibration & Uncertainty Report (`src/uac/calibration.py`)

## 1. Epistemic Distinction: Confidence Intervals vs Prediction Intervals
- **Confidence Intervals (Estimators):** Quantify parameter uncertainty around estimated regression coefficients or mean trajectories.
- **Prediction Intervals (Served Forecasts):** Quantify uncertainty around **unobserved future observations** $y_{t+h}$, combining estimation error and stochastic future disturbance. HealthTwin AI exposes strictly out-of-sample **Prediction Intervals** (`lower_bound_80`, `upper_bound_80`, `lower_bound_95`, `upper_bound_95`).

## 2. Out-of-Sample Calibration Design
All interval methods are evaluated on genuinely out-of-sample walk-forward residuals (`min_calib = 6` prior OOS folds -> `8–9` sequentially held-out evaluation origins):
1. **Rolling Out-of-Sample Split-Conformal (`rolling_oos_conformal`, Primary Serving Method):** Finite-sample quantile $q_{1-\alpha}(|\hat{y} - y|_{0..i-1})$ at level $\lceil (n+1)(1-\alpha) \rceil / n$, strictly using residuals observed **before** origin `i`.
2. **Rolling Empirical Signed Quantiles (`rolling_empirical_quantile`):** Asymmetric quantiles $(q_{\alpha/2}, q_{1-\alpha/2})$ of signed residuals $y - \hat{y}$.
3. **Statistical Native Parametric Intervals (`statistical_native_parametric`):** Gaussian state-space bands from `ARIMA` / `SARIMA`.

## 3. Empirical Calibration Findings (80% & 95% Nominal Coverage)

| Target / Horizon (Model) | Conformal 80% Emp. Cov. | Conformal 80% Width | Conformal Winkler Score | Empirical Q80 Cov. (Width) | Native 80% Cov. (Width) |
|---|---:|---:|---:|---|---|
| `hhs_care_population obs_1` (`sarima`) | **0.8889** | 162.58 | 164.91 | 0.7778 (106.91) | 1.0000 (338.02) |
| `hhs_care_population obs_1` (`arima`) | 1.0000 | 259.16 | 259.16 | 0.6667 (186.57) | 1.0000 (402.26) |
| `hhs_care_population obs_6` (`sarima`) | **1.0000** | 771.90 | 771.90 | 0.8889 (497.85) | 1.0000 (957.25) |
| `hhs_care_population cal_14d` (`sarima`) | **1.0000** | 912.70 | 912.70 | 0.7778 (603.07) | 1.0000 (1497.60) |
| `hhs_discharges obs_1` (`arima`) | **0.8889** | 98.55 | 112.59 | 0.7778 (65.41) | 1.0000 (123.81) |
| `hhs_discharges cal_14d` (`sarima`) | 1.0000 | 134.07 | 134.07 | 0.4444 (48.55) | 1.0000 (150.95) |

## 4. Documented Uncertainty Limitations
1. **Regime Conservatism (2024 Shocks -> 2025 Low-Volume Era):** Across the `35` selected champions, rolling conformal empirical 80% coverage sits at `0.875–1.000` (and 95% sits at `0.875–1.000` due to finite-sample quantile clamping on `9` OOS calibration steps). Because earlier 2024 folds experienced much higher variance than late 2025, unadapted symmetric intervals are conservative (wider than strictly required in calm regimes — e.g. `hhs_discharges cal_14d` produces `[-38.93, +66.28]` around `13.67` because past high-volume errors exceed current low-volume count magnitude).
2. **Non-Negativity Caveat:** Lower conformal bounds on zero-bounded count targets (`hhs_discharges`, `cbp_transfers`) can extend negative when symmetric global error radii exceed low 2025 baseline levels. Future Phase 0.4/dashboard layers should consider normalizing/scaling conformal residuals or displaying a non-negative domain floor (`max(0, lower)`) explicitly while preserving raw interval diagnostics.
3. **Sample Size:** With `15` walk-forward origins and `min_calib = 6`, calibration evaluation rests on `8–9` OOS evaluation points per horizon; denser walk-forward spacing or adaptive rolling-window conformalization can tighten widths in Phase 0.4/monitoring.
