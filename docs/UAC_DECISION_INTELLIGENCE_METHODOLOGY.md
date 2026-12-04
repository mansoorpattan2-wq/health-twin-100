# HealthTwin AI — UAC Decision Intelligence Methodology (Phase 0.5)

**Module:** [`src/uac/decision_intelligence.py`](../src/uac/decision_intelligence.py)  
**Configuration:** [`configs/uac_decision_intelligence_config.yaml`](../configs/uac_decision_intelligence_config.yaml)  
**Pipeline Version:** `0.5.0-uac-decision`

---

## 1. Strict Epistemic Separation of Data Categories

Every payload produced by `UACDecisionIntelligenceEngine` explicitly separates:
1. **Historical Observations (`historical_context`):** Latest observed value/date (`2025-12-21`), trailing `5`-obs and `20`-obs means, `2025` regime mean/std, `p85`/`p95` historical percentiles, and total populated observations (`720`).
2. **Persisted Champion Forecasts (`output_type = "persisted_champion_forecast"`):** Unmodified point forecasts and rolling OOS conformal intervals served via `UACForecastServer` (`src/uac/serving.py`).
3. **Derived Operational Signals (`OperationalSignal`):** Rule-based directional, variance-deviation, uncertainty, and drift/degradation flags.
4. **Hypothetical Scenario Outputs (`output_type = "hypothetical_scenario_arithmetic"`):** Handled strictly in `src/uac/scenario_simulation.py` (`is_actual_forecast = False`).

---

## 2. Forecast Interpretation & Uncertainty Integration

For each `(target, horizon_type, horizon_value)` pair:
- Computes `change_from_latest_observed = point_forecast - latest_observed`, `pct_change_from_latest_observed` (explicit `None` if `latest == 0`), `change_from_trailing_20obs_mean`, and `z_score_vs_2025_regime`.
- Classifies `forecast_direction` (`stable` if `|pct_latest| < 0.5%`, else `increasing` or `decreasing`).
- Attaches the exact Phase 0.4 `(target, horizon_key)` reliability record (`reliability_indicator` 0–100, **`is_probability_of_correctness = False`**), `calibration_sample_size`, `evaluated_sample_size`, `small_sample_calibration_warning`, `locked_2025_mae`, raw calibrated bounds vs non-negative constrained display bounds (`applied = False` on signed `transfer_discharge_imbalance_proxy`), residual Ljung–Box checks, drift alerts, and ExplainX top drivers.
- **No Silent Fallback:** Missing champion manifests return `status = "unavailable"`; missing Phase 0.4 reliability JSON marks `uncertainty_context.status = "unavailable"` without guessing.

---

## 3. Operational Signal Detection Rules (12-Field Contract)

Across all `35` target × horizon pairs (`7` horizons × `5` targets), Phase 0.5 detected **`105` total operational signals** (`24 INFO`, `11 WATCH`, `70 WARNING`, `0 CRITICAL`):

| Signal Category | Trigger Rule (`configs/uac_decision_intelligence_config.yaml`) | Severity Mapping |
| :--- | :--- | :--- |
| `increasing_hhs_care_population` / `decreasing_hhs_care_population` | `\|pct_change_from_latest\|` vs `1.5%` / `4.0%` | `INFO` / `WATCH` / `WARNING` |
| `{flow}_increase` / `{flow}_decrease` (`hhs_discharges`, `cbp_custody_population`, `cbp_transfers`) | `\|pct_change_vs_20obs_mean\|` vs `20.0%` / `45.0%` | `INFO` / `WATCH` / `WARNING` |
| `imbalance_proxy_upward_pressure` / `imbalance_proxy_net_drawdown` | `\|forecast - trailing_20obs_mean\|` vs `10.0` / `25.0` | `INFO` / `WATCH` / `WARNING` |
| `historical_pattern_deviation` | `\|z_score_vs_2025_regime\| >= 1.5` (`WATCH`) / `2.5` (`WARNING`) | `WATCH` / `WARNING` |
| `significant_forecast_uncertainty` | `relative_width_80 >= 0.30` or `evaluated_sample_size < 15` | `WATCH` / `WARNING` (`rel_w >= 1.0`) |
| `model_or_data_degradation_alert` | `target_PSI >= 0.25` (`WARNING`/`CRITICAL`), `reliability_indicator < 60`, or Ljung–Box `p < 0.05` | `WATCH` / `WARNING` |

Every signal exposes: `signal_id`, `target`, `horizon_key`, `signal_category`, `severity`, `observed_value`, `forecast_value`, `historical_baseline`, `detection_rule`, `evidence`, `timestamp`, and `recommended_review_action`.

**Visuals:** `fig03_target_wise_forecast_changes_vs_latest.png`, `fig06_historical_vs_multih_forecast_trend.png`, `fig08_operational_signals_and_reliability_summary.png`.
