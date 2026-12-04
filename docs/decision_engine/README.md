# HealthTwin AI — Phase 6: Decision Intelligence Engine

Converts forecasts into transparent, explainable, evidence-linked
operational recommendations. Consumes Phase 1's processed data, Phase
4's champion model and benchmark diagnostics, and Phase 5's trust/drift
diagnostics directly — no retraining, no re-benchmarking, no re-explaining.

## Platform Flow

```
Phase 1 data + Phase 4 champion/diagnostics + Phase 5 trust/drift
        |
        v
Forecast Generator (forward-looking forecast, approximate confidence bands)
        |
        v
Capacity Intelligence  ->  Resource Planning
        |                        |
        v                        v
Risk Engine  <-------------------+
        |
        v
Scenario Rules  ->  Early Warning Alerts  ->  Recommendation Engine  ->  Priority Engine
        |
        v
Confidence Engine  ->  Policy Engine
        |
        v
Decision Report  ->  Dashboard Data API  ->  Visualization Studio
```

## The New Computation This Phase Adds

Every prior phase (3 and 4) only produced *backtest* evaluations — how
well a model did on past folds — never a live forecast for future dates.
The `ForecastGenerator` bridges that gap: it refits Phase 4's actual
champion (`seasonal_naive`) on full history and produces a genuine
forward forecast. Confidence bands are **approximate by construction**
and labeled as such: `seasonal_naive` doesn't natively support intervals,
so bands are built from the champion's own historical residual spread
(Phase 4's stored RMSE), the same honest-approximation pattern used for
classical-model calibration in Phase 4's Reliability Center.

## Actual Results (this run)

- **Capacity status: NORMAL** (Health Score: 90.2%) — current occupancy 65.0%, peak forecast 72.7%
- **Overall risk: MODERATE** (score 0.27) — but `operational_risk` individually rated **CRITICAL** due to Phase 5's flagged significant prediction drift
- **Decision Confidence: 71.5/100** (Reliable)
- 3 alerts generated, 1 recommendation (`review_model`, urgent priority)
- **1 policy triggered**: `drift_review_policy` — "Suspend automated recommendation delivery pending model review"

This demonstrates genuine cross-phase integration: Phase 5's drift
finding flows through Risk -> Recommendation -> Policy and all three
agree with each other, which is exactly the coherence a "no black-box"
system requires and which two real bugs (below) initially broke.

## Bugs Encountered and Resolved During Validation

Both were **coherence bugs, not crashes** — the pipeline ran successfully
on the first execution, but produced internally contradictory output,
which is arguably worse for a system whose entire premise is
trustworthy, explainable decisions.

1. **Capacity Health Score contradicted Capacity Status.** A NORMAL
   status (65% occupancy) reported a 31.1% health score — because the
   original headroom formula (`1 - current/critical_threshold`) measured
   distance-to-critical from *zero* occupancy, so any occupancy most of
   the way to the critical threshold scored low "headroom" even at a
   perfectly ordinary level. Fixed by rescoring headroom relative to the
   buffer remaining before the *warning* line (the actually meaningful
   reference point), and by recentering the trend-stability subscore so
   a flat trend scores 1.0 instead of 0.5. After the fix: 90.2% health
   score for the same NORMAL status. A regression test
   (`test_capacity_engine_status_coherent_with_health_score`) pins this.

2. **Recommendation Engine contradicted Policy Engine.** Phase 5 flagged
   significant prediction drift; the Policy Engine correctly triggered
   `drift_review_policy` ("suspend automated recommendations pending
   review") — but the Recommendation Engine still output
   `maintain_current_operations`, because it only checked the *overall
   composite* risk level (MODERATE), and the individually CRITICAL
   `operational_risk` dimension was averaged away by five other low-risk
   dimensions. Fixed by adding an explicit check: any individually
   CRITICAL risk dimension now triggers a `review_model` recommendation
   regardless of the overall composite. A regression test
   (`test_recommendation_engine_critical_dimension_not_masked_by_moderate_overall`)
   pins this — the two engines' outputs now agree.

## Module Map

| Module | Path |
|---|---|
| 1. Capacity Intelligence | `capacity_engine/capacity_intelligence.py` |
| 2. Risk Engine | `risk_engine/risk_engine.py` |
| 3. Resource Planning | `resource_planner/resource_planning.py` |
| 4. Early Warning Engine | `alert_engine/early_warning_engine.py` |
| 5. Recommendation Engine | `recommendation_engine/recommendation_engine.py` |
| 6. Priority Engine | `priority_engine/priority_engine.py` |
| 7. Scenario Rule Engine | `scenario_rules/scenario_rule_engine.py` |
| 8. Confidence Engine | `confidence_engine/confidence_engine.py` |
| 9. Policy Engine | `policy_engine/policy_engine.py` |
| 10. Decision Report Generator | `decision_engine/reporting/decision_report.py` |
| 11. Dashboard Data API | `decision_engine/dashboard_api/dashboard_data_api.py` |
| 12. Visualization Studio | `decision_engine/visualization/decision_visualization.py` |
| Shared Forecast Generator | `decision_engine/forecast_generator.py` |
| Orchestrator | `decision_engine/pipelines/decision_pipeline.py` |

## Configuration Guide

All settings live in `configs/decision_engine_config.yaml`: paths (Phase
1/4/5 inputs, output dirs), schema (columns, horizons), capacity (bed
count, stress thresholds), risk (dimension weights, level thresholds),
resources (staffing ratios, current assumed staffing), alerts (surge/
slowdown/uncertainty thresholds), priority (five dimension weights),
confidence (six dimension weights). Every threshold that turns a number
into an operational judgment is here, not hardcoded — this is the
concrete meaning of "policies must be editable through configuration
files," generalized to every module in this phase.

## Running Tests

```bash
export PYTHONPATH=.
python -m pytest tests/decision_engine/
```

23 unit tests cover: forecast generation (horizon length, date
continuity), **both regression tests for the coherence bugs above**,
capacity status/health-score relationships at both normal and critical
occupancy, resource shortfall detection, every risk dimension carrying
evidence, alert generation (surge, trust decline), scenario triggering
(and non-triggering on a stable forecast), recommendation-priority
ranking (including urgency decay by date distance), and policy
evaluation (triggered and non-triggered cases).

## Integration Guide for Phase 7 (Scenario Simulation Engine)

- **Dashboard payload** (`dashboard_payload.json`) is the ready-made
  baseline state Phase 7 should simulate interventions against — it
  already contains forecast, capacity, risk, and resource numbers in one
  flat structure.
- **Scenario Rule Engine's triggered scenarios** are the natural seed
  list for Phase 7's "what-if" starting points (e.g., "simulate the
  unexpected_surge scenario resolving differently with +2 staff").
- **Resource Planning's shortfall ratios** give Phase 7 a direct lever to
  simulate against — "what current_nurses value would eliminate the
  projected shortfall" is a natural Phase 7 question this phase's data
  structure already supports answering.
- **Policy Engine's trigger conditions** should gate which simulated
  scenarios Phase 7 is even allowed to present as actionable — a
  simulation that would violate a triggered policy (e.g., proposing
  autonomous action while `confidence_floor_policy` is active) should be
  flagged, not silently presented as a viable option.
