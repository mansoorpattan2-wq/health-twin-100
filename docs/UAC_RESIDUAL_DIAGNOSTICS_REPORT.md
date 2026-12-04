# HealthTwin AI — Out-of-Sample Residual Diagnostics Report (Phase 0.4)

Diagnostics computed strictly on out-of-sample walk-forward traces (`n = 14–15` origins per champion) in `src/uac/diagnostics_drift.py` (`reports/uac_explainability/uac_residual_diagnostics.json`).

---

## 1. Aggregate Findings Across 35 Champions

- **Total Champions Diagnosed:** **35 / 35** (`status = ready`)
- **Ljung–Box Significant Autocorrelation (`p < 0.05`):** **`1 / 35`** (`cbp_transfers:cal_7d`, `p = 0.0116`, indicating mild serial error clustering at multi-day calendar horizon). The remaining 34 champions show `p >= 0.05`, subject to small-sample power caveats (`n = 15` walk-forward origins).
- **Total Residual Outliers (`|z| > 2.0`):** **`37`** across all `525` (`35 × 15`) champion trace observations (`~7.0%`, concentrated during 2024 operational spikes prior to the 2025 volume contraction).

---

## 2. Representative Target Residual Profiles (`uac_reliability_summary.csv`)

| Target | Horizon | Champion | Residual Mean Bias | Ljung–Box `p` | Pre-2025 MAE | Post-2025 MAE | Interpretation |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `hhs_care_population` | `obs_1` | `sarima` | -2.25 | 0.5588 | 44.39 | 20.36 | Well-centered short-step residuals; 2025 error amplitude halved as care stock declined. |
| `hhs_care_population` | `cal_30d` | `sarima` | -63.80 | 0.7954 | 423.61 | 321.72 | Mild negative mean bias (~30-day multi-step drift during sustained decline) without significant serial correlation. |
| `hhs_discharges` | `cal_7d` | `catboost` | -6.17 | 0.6813 | 34.83 | 3.27 | Pronounced variance contraction from 2024 high-flow regime into 2025 low-flow regime. |
| `cbp_custody_population` | `obs_1` | `lightgbm` | -12.86 | 0.1247 | 30.72 | 10.26 | Slight over-prediction bias dominated by 2024 transition spikes. |
| `cbp_transfers` | `cal_7d` | `lightgbm` | -1.31 | **0.0116** | 23.78 | 4.47 | Near-zero bias, but significant lag-1/lag-k residual clustering flagged for Phase 0.5 feature refresh. |
| `transfer_discharge_imbalance_proxy` | `obs_1` | `linear_regression` | +8.83 | 0.9391 | 42.08 | 9.15 | Clean white-noise residual profile despite level shift in underlying proxy mean (`+3.44 -> -12.36`). |

---

## 3. Methodological Limitations

With `n = 14–15` OOS residuals per `(target, horizon)` pair, portmanteau tests (`Ljung–Box`), Shapiro–Wilk normality tests, and Spearman heteroscedasticity probes (`|residual|` vs level/time) have modest statistical power. Absence of `p < 0.05` indicates no large detectable violation rather than mathematical proof of i.i.d. Gaussian noise.

**Figure:** `reports/uac_explainability/figures/fig10_residual_diagnostics_summary_grid.png`.
