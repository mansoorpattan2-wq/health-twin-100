# HealthTwin AI — Future Dashboard Data Contracts (Phase 0.5)

**Artifact Path:** [`reports/uac_decision_engine/uac_decision_dashboard_contracts.json`](../reports/uac_decision_engine/uac_decision_dashboard_contracts.json)  
**Scope Notice:** **No Streamlit UI was built in Phase 0.5.** These 8 contracts provide strictly validated schemas for future Phase 0.6/Streamlit integration using actual observed UAC outputs (`cal_7d` origin `2025-12-21`).

---

## 1. Screen Contract Catalog (8 Screens)

| Contract ID | Target Screen | Schema Name | Source Endpoint / Artifact | Missing Data Behavior |
| :--- | :--- | :--- | :--- | :--- |
| `1_executive_decision_summary` | Executive Decision Summary | `UACDecisionSummaryResponse` | `GET /api/v1/uac/decision-summary` | Marks target `status='unavailable'` cleanly; never interpolates missing champions. |
| `2_forecast_interpretation` | Forecast Interpretation | `UACForecastInterpretation` | `GET /api/v1/uac/decision-insights/{target}` | Returns `status='unavailable'`, preserves `historical_context`. |
| `3_operational_signal_monitoring` | Operational Signal Monitoring | `list[OperationalSignal]` | `GET /api/v1/uac/decision-insights/{target}` | Returns `[]` cleanly when forecast is missing. |
| `4_scenario_simulator` | What-If Scenario Simulator | `UACScenarioResponse` | `POST /api/v1/uac/scenarios` | Rejects execution with HTTP `404`/`422` when baseline forecast unavailable. |
| `5_scenario_comparison` | Multi-Scenario Comparison | `UACScenarioComparisonResponse` | `POST /api/v1/uac/scenarios/compare` | Sets `same_target_and_horizon=False` and `difference_b_minus_a=None` across mismatched pairs. |
| `6_decision_support_recommendations` | Decision-Support Recommendations | `list[ReviewRecommendation]` | `GET /api/v1/uac/decision-insights/{target}` | Emits explicit champion restoration warning if unavailable. |
| `7_uncertainty_and_reliability_context` | Uncertainty & Reliability Context | `UncertaintyContext` | Phase 0.4 `uac_reliability_report.json` | Sets `uncertainty_context.status='unavailable'` rather than guessing; `is_probability_of_correctness=False` always. |
| `8_historical_trend_analysis` | Historical Trend Analysis | `UACHistoricalContextAndSeries` | `uac_processed_latest.csv` / `GET /uac/history/{metric}` | Preserves irregular Sun–Thu cadence without synthetic daily gap-fill. |

Each entry inside `uac_decision_dashboard_contracts.json` provides exact `schema`, `field_descriptions`, `data_types`, verified `example_response`, `missing_data_behavior`, `provenance`, and `validation_rules`.
