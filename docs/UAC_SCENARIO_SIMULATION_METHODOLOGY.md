# HealthTwin AI — UAC Scenario Simulation Methodology (Phase 0.5)

**Module:** [`src/uac/scenario_simulation.py`](../src/uac/scenario_simulation.py) (`UACScenarioSimulator`, `ScenarioRequestSpec`)

---

## 1. Scenario Types & Mathematical Formulas

All scenarios execute deterministic, auditable arithmetic directly on persisted Phase 0.3 champion baselines (`is_actual_forecast = False`, `output_type = "hypothetical_scenario_arithmetic"`). Zero models are retrained or modified.

| `scenario_type` | Target(s) | Exact Formula |
| :--- | :--- | :--- |
| `transfer_increase` (`pct > 0` or `abs > 0`) | `cbp_transfers` | `scenario_value = baseline_value * (1 + pct / 100)` or `baseline_value + abs_delta` |
| `transfer_decrease` (`pct < 0` or `abs < 0`) | `cbp_transfers` | Identical linear transform with downward constraint check |
| `discharge_increase` (`pct > 0` or `abs > 0`) | `hhs_discharges` | Identical linear transform (`>= 0`) |
| `discharge_decrease` (`pct < 0` or `abs < 0`) | `hhs_discharges` | Identical linear transform (`>= 0`) |
| `combined_transfer_discharge` | `cbp_transfers`, `hhs_discharges` -> derived `transfer_discharge_imbalance_proxy` | `hyp_tr = tr_base * (1 + tr_pct/100)` (or abs); `hyp_dis = dis_base * (1 + dis_pct/100)` (or abs); **`hyp_proxy = hyp_tr - hyp_dis`** |
| `custom_percentage` | Any of 5 `UAC_TARGET_NAMES` | `scenario_value = baseline_value * (1 + pct / 100)` |
| `custom_absolute` | Any of 5 `UAC_TARGET_NAMES` | `scenario_value = baseline_value + abs_delta` |

### Combined Proxy Non-Identity Policy
1. `transfer_discharge_imbalance_proxy = cbp_transfers - hhs_discharges` is **NOT** a closed HHS census balance (`cbp_transfers` do not necessarily all enter HHS care, and non-discharge exits are absent).
2. Combined scenario results report BOTH the component-derived baseline (`cbp_transfers_forecast - hhs_discharges_forecast = -10.4613` at `cal_7d`) AND the independently modeled `transfer_discharge_imbalance_proxy` champion (`-0.80` at `cal_7d`), NEVER claiming that adjusting `cbp_transfers` determines `hhs_care_population`.

---

## 2. Reference Benchmark Results (`cal_7d`, Origin `2025-12-21`)

From [`reports/uac_decision_engine/uac_scenario_benchmark_suite.json`](../reports/uac_decision_engine/uac_scenario_benchmark_suite.json):

| Scenario Name | Target | Baseline Forecast | Hypothetical Output | Absolute Diff | % Diff |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `Transfers +25% (cal_7d)` | `cbp_transfers` | 8.0475 | **10.0594** | +2.0119 | +25.0% |
| `Transfers -25% (cal_7d)` | `cbp_transfers` | 8.0475 | **6.0356** | -2.0119 | -25.0% |
| `Discharges +30% (cal_7d)` | `hhs_discharges` | 18.5088 | **24.0614** | +5.5526 | +30.0% |
| `Discharges -30% (cal_7d)` | `hhs_discharges` | 18.5088 | **12.9562** | -5.5526 | -30.0% |
| `Combined Tightening (+25% Tr / -20% Dis)` | `transfer_discharge_imbalance_proxy` | -10.4613 | **-4.7476** | +5.7137 | +54.62% |
| `Combined Easing (-20% Tr / +30% Dis)` | `transfer_discharge_imbalance_proxy` | -10.4613 | **-17.6234** | -7.1621 | -68.46% |
| `HHS Care Population +10% Custom` | `hhs_care_population` | 2491.9143 | **2741.1057** | +249.1914 | +10.0% |

---

## 3. Scenario Comparison & No-Objective-Ranking Policy

`compare_scenarios()` outputs `baseline_vs_scenario` deltas, `scenario_to_scenario_comparison` pairwise differences (marking `same_target_and_horizon = False` and `diff = None` across mismatched targets/horizons), assumption summaries, and **`objective_ranking_omitted = True`** because no cost/capacity objective exists in the official UAC dataset.

**Visuals:** `fig01_baseline_vs_hypothetical_scenarios.png`, `fig02_percentage_scenario_sensitivity_grid.png`, `fig04_horizon_wise_scenario_differences.png`, `fig05_scenario_comparison_matrix_chart.png`, `fig07_uncertainty_aware_scenario_comparison.png`.
