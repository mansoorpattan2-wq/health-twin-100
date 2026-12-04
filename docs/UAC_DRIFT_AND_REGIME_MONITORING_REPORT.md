# HealthTwin AI — Drift & Regime-Shift Monitoring Report (Phase 0.4)

Reference window: **`2024-01-01` to `2024-12-31`** (`n = 251` populated observations).  
Current window: **`2025-01-01` to `2025-12-31`** (`n = 239` populated observations).

---

## 1. Multi-Signal Drift Alerts Summary

From `reports/uac_explainability/uac_drift_monitoring.json`:

| Severity | Count | Signals Triggered |
| :--- | :---: | :--- |
| **`INFO`** | **1** | Agency reporting cadence stability (`mean_gap_days`: `1.466d` in 2024 vs `1.490d` in 2025; `KS p = 1.00`) |
| **`WATCH`** | **5** | Post-2025 residual error amplitude contraction across all 5 targets (2025 MAE <= `0.50x` of 2024 MAE, causing overly wide 2024-calibrated intervals) |
| **`WARNING`** | **0** | — |
| **`CRITICAL`** | **14** | Structural target distribution shift on all `5` UAC targets (PSI `3.57`–`12.77`) + `9` origin-feature PSI shifts (`3.72`–`12.77`) |
| **Total** | **20** | Structured monitoring alerts (heuristic operational signals, NOT proof of immediate model failure) |

---

## 2. Target Distribution & PELT Change-Point Summary

| Target | 2024 Mean | 2025 Mean | PSI (`2024 vs 2025`) | Phase 0.2 PELT Breaks | Operational Interpretation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `hhs_care_population` | 7,042.96 | 2,542.84 | **12.1593** | 4 | Sharp sustained care-load contraction into 2025. |
| `hhs_discharges` | 205.93 | 28.95 | **9.4256** | 4 | Lower intake/care stock drove proportionally smaller daily discharge volume. |
| `cbp_custody_population` | 276.90 | 32.91 | **12.7729** | 5 | Steep border custody drop from 2024 peaks to low 2025 steady-state. |
| `cbp_transfers` | 209.37 | 16.59 | **11.5033** | 5 | Parallel contraction in CBP-to-HHS transfer volume. |
| `transfer_discharge_imbalance_proxy` | +3.44 | -12.36 | **3.5695** | 4 | Net flow shifted negative on average in 2025 (net care-load drawdown). |

---

## 3. Model Ranking Stability Across Regimes (`2024` vs `2025`)

From `reports/uac_explainability/uac_regime_analysis.json`:
- **Evaluated `(target, horizon)` Pairs:** `35`
- **Pairs Where Best-MAE Model Changed (`2024` vs `2025`):** **`27 / 35`**
- **Pairs Where Pooled Walk-Forward Champion Was Also 2025 Best:** **`10 / 35`**
- **Mean Spearman MAE Rank Correlation (`2024` vs `2025` across candidate models):** **`0.1297`**

**Key Implication:** Although short-horizon delta-anchored and ARIMA/SARIMA models remained accurate in 2025 (with lower absolute MAE than 2024), candidate model rankings reorder noticeably between high-volume (`2024`) and contracted (`2025`) regimes. Regular rolling re-benchmarking is essential in future Phase 0.5/production refreshes.

**Figures:** `fig11_drift_psi_and_ks_heatmap.png`, `fig12_regime_shift_2024_vs_2025_rank_stability.png`.
