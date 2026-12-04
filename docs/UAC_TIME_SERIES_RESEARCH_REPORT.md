# UAC Time-Series Research Report (`src/uac/research.py`)

## 1. Execution Summary
- **Run ID:** `33b4f9cc8858`
- **Artifacts:** `reports/uac_forecast_lab/uac_research_diagnostics.json`, `reports/uac_forecast_lab/uac_research_report.md`, and `28` PNG figures in `reports/uac_forecast_lab/figures/`.
- **Effective Sample Size:** `720` populated reporting dates spanning `1,075` calendar days (`2023-01-12` to `2025-12-21`).

## 2. Stationarity, Variance Stability & Recommended Transformations
| Series | ADF p-value | ADF Stationary | KPSS p-value | KPSS Stationary | Variance Stability Ratio | Recommended Transformation |
|---|---:|---|---:|---|---:|---|
| `hhs_care_population` | 0.74325 | `False` | 0.01000 | `False` | 48947.985 | `log transform` |
| `hhs_discharges` | 0.84505 | `False` | 0.01000 | `False` | 14918.346 | `first differencing` |
| `cbp_custody_population` | 0.17461 | `False` | 0.01000 | `False` | 4764.912 | `log transform` |
| `cbp_transfers` | 0.33422 | `False` | 0.01000 | `False` | 14865.500 | `first differencing` |
| `transfer_discharge_imbalance_proxy` | 0.03770 | `True` | 0.01000 | `False` | 2364.281 | `seasonal differencing (evaluate empirically)` |
| `cbp_apprehensions` | 0.27521 | `False` | 0.01000 | `False` | 17242.429 | `first differencing` |

## 3. Autocorrelation & Cross-Series Lead-Lag Findings
- **Strong Serial Persistence (ACF lags 1–3):**
  - `hhs_care_population`: `[0.9977, 0.9950, 0.9922]`
  - `cbp_custody_population`: `[0.9361, 0.9070, 0.8877]`
  - `cbp_transfers`: `[0.9164, 0.8890, 0.8853]`
  - `hhs_discharges`: `[0.8967, 0.8078, 0.8178]`
  - `cbp_apprehensions`: `[0.8123, 0.8236, 0.8127]`
  - `transfer_discharge_imbalance_proxy`: `[0.7530, 0.6049, 0.6246]`
- **Methodological Finding in Phase 3 `AutocorrelationLab`:** `AutocorrelationLab` reported `significant_lags=[]` / `memory_length=0` across all UAC series because `confint[lag][0] - acf_values[lag]` subtracts out the estimate, making Bartlett's interval always bracket `0` under high persistence. Plots (`acf_pacf_*.png`) and raw ACF arrays preserve exact serial persistence.
- **Cross-Series Lead-Lag Correlations (Upstream -> Downstream):**
  - `cbp_transfers` shows strong lagged correlation with `hhs_care_population` (`lag0=0.7139`, `lag1=0.7162`, `lag3=0.7222`, `lag5=0.7271`) and `hhs_discharges` (`lag0=0.6573`, `lag1=0.6611`, `lag5=0.6621`).
  - `cbp_apprehensions` correlates with `hhs_care_population` (`lag0=0.6913` rising to `lag5=0.7086`) and `hhs_discharges` (`lag3=0.6416`).
  - Both upstream drivers exhibit much weaker linear correlation with `transfer_discharge_imbalance_proxy` (`0.01`–`0.18`), reflecting higher volatility in the net difference proxy.

## 4. Observation-Step (`period=5`) Seasonality & Regime Shifts
- Because reporting runs ~5 days/week (Sun–Thu), observation-indexed STL (`period=5`) reveals:
  - `hhs_discharges`: `0.4454` (strong reporting-week rhythm)
  - `transfer_discharge_imbalance_proxy`: `0.3004`
  - `hhs_care_population`: `0.2322`
  - `cbp_transfers`: `0.1285`
  - `cbp_custody_population`: `0.0017`
- Structural change points detected via PELT (`4`–`5` breaks per target) and variance stability ratios (>2,300 across all targets) reflect multi-year macro-level regime changes from 2023–2024 peak loads down to lower 2025 custody/care volumes (`hhs_care_population` max `11,516` down toward `~2,484` in late 2025).
