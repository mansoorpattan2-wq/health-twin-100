# HealthTwin AI — Prediction Interval Audit Report (Phase 0.4)

## 1. Small-Sample Coverage & Binomial Uncertainty

Across all **35 persisted champions**, rolling out-of-sample split-conformal intervals (`min_calib = 6`) are evaluated on **`8` or `9` out-of-sample walk-forward origins** (`< 15` threshold). Consequently:
- **`35 / 35` champions carry `small_sample_calibration_warning = True`.**
- An observed **`100%` (`9/9`) empirical coverage rate has an exact 95% Binomial Wilson confidence interval of `[70.08%, 100.00%]`**.
- An observed **`88.89%` (`8/9`) coverage rate has a 95% Wilson CI of `[56.50%, 98.01%]`**.
- **Governance Rule:** Observed 100% small-sample empirical coverage reflects conservative 2024 residual widths applied to contracted 2025 caseloads and **MUST NOT** be presented to operators as guaranteeing 100% future coverage.

---

## 2. Raw Calibrated Bounds vs Non-Negative Operational Presentation

To preserve calibration integrity without violating physical plausibility:
- **`raw_latest_calibrated_bounds` (`[raw_lower, raw_upper]`):** Kept 100% symmetric and unclipped for mathematical conformal auditability.
- **`constrained_presentation`:** Clamps `lower_bound_non_negative = max(0.0, raw_lower)` **strictly on the four physical non-negative count targets** (`hhs_care_population`, `hhs_discharges`, `cbp_custody_population`, `cbp_transfers`).
- **Signed Proxy Exclusion:** On **`transfer_discharge_imbalance_proxy`**, `constrained_presentation.applied = False` and `lower_bound_non_negative = None` because negative net transfer-minus-discharge values are mathematically and operationally valid.

---

## 3. Adaptive Volatility-Scaled Conformal Comparison (`cal_7d` Sample)

`src/uac/reliability.py` benchmarks a strictly causal trailing-volatility-scaled conformal interval (`rolling_adaptive_scaled_conformal`, `local_window = 4`) on identical OOS indices against Phase 0.3 `rolling_oos_conformal`:

| Target (`cal_7d` 80% Interval) | `n_eval` | Rolling Conformal Cov | Rolling Conformal Winkler | Adaptive Scaled Winkler | Better Method at `cal_7d` |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `hhs_care_population` | 9 | 1.0000 (`[0.701, 1.000]`) | 523.64 | **447.18** | Adaptive (tighter 2025 band) |
| `hhs_discharges` | 9 | 0.8889 (`[0.565, 0.980]`) | 150.97 | **94.86** | Adaptive |
| `cbp_custody_population` | 9 | 0.8889 (`[0.565, 0.980]`) | 216.55 | **154.07** | Adaptive |
| `cbp_transfers` | 9 | 1.0000 (`[0.701, 1.000]`) | **88.26** | 343.69 | Rolling Conformal (adaptive overshot on spike) |
| `transfer_discharge_imbalance_proxy` | 9 | 1.0000 (`[0.701, 1.000]`) | **102.44** | 117.53 | Rolling Conformal |

**Aggregate Result Across All 35 Champions:**
- Adaptive scaled conformal improves 80% Winkler score on **`17 / 35`** champions (`16 / 35` at 95%).
- **Decision:** Retain persisted Phase 0.3 `rolling_oos_conformal` bounds for reproducibility and small-sample safety until post-deployment monitoring accumulates **`>= 20` OOS origins** per horizon.

**Figures:** `fig07_interval_coverage_vs_nominal_with_wilson_ci.png`, `fig08_raw_vs_non_negative_constrained_intervals.png`, `fig09_rolling_vs_adaptive_conformal_winkler.png`.
