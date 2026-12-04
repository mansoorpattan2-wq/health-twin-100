# HealthTwin AI — Forecast Reliability Methodology & Composite Indicator (Phase 0.4)

## 1. Composite `reliability_indicator` Definition (0–100)

Implemented in `src/uac/reliability.py` and configured in `configs/uac_explainability_config.yaml`.

> [!IMPORTANT]
> **`reliability_indicator` is strictly an operational confidence composite index on a 0–100 scale (`operational_reliability_indicator_0_to_100_not_probability`), NEVER a statistical probability that a forecast will fall within any threshold.**

### Weighted Sub-Dimensions

| Component | Weight | Operational Meaning |
| :--- | :---: | :--- |
| `accuracy_efficiency` | **0.30** | Scale-free combination of MAE skill ratio over simple baselines (`best_baseline_mae / champion_mae`) and normalized MAE (`MAE / target_std`). |
| `stability_consistency` | **0.25** | Penalizes pre-2025 vs post-2025 error amplitude divergence (`max(mae24, mae25) / min(mae24, mae25)`) and accounts for walk-forward fold completion rate. |
| `bias_control` | **0.15** | Exponential penalty on systematic directional error relative to MAE (`|bias| / mae`) and target dispersion (`|bias| / target_std`). |
| `interval_calibration` | **0.15** | Measures proximity of empirical 80% & 95% out-of-sample conformal coverage to nominal targets, discounted when `evaluated_sample_size < 15`. |
| `freshness_and_readiness` | **0.15** | Verifies persisted model artifact existence, metadata provenance, and Phase 0.3 `selected` champion status. |

**Score Bands:** `HIGH` (`>= 80`), `MODERATE` (`60–79.99`), `ELEVATED_CAUTION` (`40–59.99`), `LOW` (`< 40`).

---

## 2. Target-Level Summary Across 35 Champions

From `reports/uac_explainability/uac_reliability_report.json`:

| Target | Mean Score | Min Score | Max Score | Observed Operational Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| `hhs_care_population` | **71.75** | 63.43 (`obs_3`) | 76.49 (`cal_30d`) | Consistently `MODERATE`; strong baseline skill and tight bias control offset by 2024-vs-2025 error contraction ratio (`~2.2–6.4x` MAE change) and `n=8–9` small-sample CI discount. |
| `cbp_transfers` | **67.49** | 61.27 (`obs_2`) | 75.67 (`obs_6`) | Consistently `MODERATE`; ML and MA champions track contracted 2025 flow cleanly. |
| `hhs_discharges` | **62.61** | 56.56 (`obs_3`) | 72.29 (`obs_1`) | `MODERATE` at short/long horizons (`obs_1, obs_2, cal_14d, cal_30d`); `ELEVATED_CAUTION` at mid-horizons where pre/post-2025 MAE dropped >4x (`seasonal_naive`, `random_forest`, `catboost`). |
| `cbp_custody_population` | **61.72** | 59.06 (`cal_7d`) | 64.52 (`obs_6`) | Mix of `MODERATE` and `ELEVATED_CAUTION`; sharper custody level shifts create wider regime volatility ratios. |
| `transfer_discharge_imbalance_proxy` | **61.00** | 52.01 (`obs_3`) | 73.22 (`obs_2`) | Highest noise-to-signal ratio as a signed net spread (`obs_1, obs_3, obs_6, cal_7d, cal_30d` sit in `ELEVATED_CAUTION`). |

---

## 3. Empirical Validation Against Locked 2025 Error

Across all `35` `(target, horizon)` champions (`uac_reliability_report.json -> empirical_validation`):
- **Spearman rank correlation** vs locked 2025 normalized MAE (`locked_2025_mae / target_std`): **`-0.1874`** (`p = 0.2810`)
- **Pearson correlation** vs locked 2025 normalized MAE: **`-0.1222`** (`p = 0.4845`)

While directionally negative (higher reliability scores associate with lower locked 2025 normalized error), the weak magnitude reflects two documented structural facts: (a) 2025 absolute MAE shrunk markedly during the caseload volume contraction even for pairs whose 2024-vs-2025 amplitude gap lowered `stability_consistency`, and (b) small `n=8–9` conformal sample counts constrain statistical separation.

**Figures:** `fig01_reliability_heatmap_targets_x_horizons.png`, `fig02_reliability_component_breakdown.png`.
