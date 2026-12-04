# UAC Forecasting Readiness Report (Phase 0.2)

## 1. Composite & Per-Target Readiness Scores (`Run ID: 33b4f9cc8858`)
- **Composite Readiness Score:** **`69.8%` (`0.6978`, moderate)**
- **Effective Historical Sample Size:** `720` populated observations across `1,075` calendar days

| Target | Readiness Score | Confidence | Obs-5 Seasonality | Stationarity (ADF / KPSS) | Change Points | Anomalies | Primary Caveat |
|---|---:|---|---:|---|---:|---:|---|
| `hhs_discharges` | **73.29%** | `moderate` | 0.4454 | `False` / `False` | 4 | 36 | High-frequency regime trend + weekly reporting-day effect |
| `hhs_care_population` | **70.83%** | `moderate` | 0.2322 | `False` / `False` | 4 | 36 | Non-stationary persistent stock (`acf1=0.9977`); differencing / lag-anchor needed |
| `transfer_discharge_imbalance_proxy` | **69.67%** | `moderate` | 0.3004 | `True` / `False` | 4 | 36 | Proxy (`cbp_transfers - hhs_discharges`); does not satisfy exact HHS accounting balance (`1-day corr=0.217`) |
| `cbp_transfers` | **68.49%** | `moderate` | 0.1285 | `False` / `False` | 5 | 36 | Non-stationary flow + upstream CBP policy shifts |
| `cbp_custody_population` | **66.62%** | `moderate` | 0.0017 | `False` / `False` | 5 | 35 | Weak cyclic regularity (`0.0017`); driven by intake shocks & structural breaks |

## 2. Recommended Model Families for Phase 0.3 (via `ForecastStrategyEngine`)
- **Recommended:**
  - `Seasonal Naive / Moving Average (baseline)` — mandatory floor adapted for observation-step `period=5`.
  - `Gradient Boosting (XGBoost / LightGBM)` (and tree/linear challengers) — supported by `268` engineered lagged/cadence features (`653` post-warmup complete observations).
- **Not Recommended Yet:**
  - `Deep Learning` (`LSTM / neural`): `720` populated observations falls below the `730`-observation gate (`DeepLearningGate`), and irregular Fri/Sat gaps further disfavor unregularized sequence networks.
  - Pure stationary `Linear Regression` / naive fixed-period `SARIMA` must be empirically tested against tree models with differencing & regime features given `0%` joint ADF+KPSS stationarity across targets.
