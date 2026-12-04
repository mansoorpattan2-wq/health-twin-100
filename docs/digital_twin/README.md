# Phase 7: Digital Twin Decision Intelligence Platform

Simulates operational "what-if" futures by reusing every Phase 6 engine directly (Capacity, Risk, Resource, Recommendation, Priority, Confidence, Policy) against scenario-adjusted forecasts, instead of the observed present. Zero decision logic is duplicated — the Simulation Engine is a thin driver over Phase 6's real engines.

## Flow
Scenario Builder -> Simulation Engine (reuses Phase 6 chain) -> Impact Analysis -> Comparison Lab -> Cost Engine -> Resource Simulator -> Recommendation Optimizer -> Uncertainty Engine -> Timeline Lab -> Policy Simulator -> Executive Report + Visualizations

## Bug found and fixed during validation
**Confidence unchanged despite higher risk** (explicitly one of the inconsistency classes the brief warned about): a `staff_shortage` scenario (36% resource shortfall, elevated risk) reported an **identical** Decision Confidence score to baseline, because the Confidence Engine only consumed forecast-interval width, trust, drift, and data quality — never resource/staffing risk. Fixed by inflating the same uncertainty signal that feeds Confidence by the scenario's unresolved shortfall ratio. Regression test: `test_confidence_reflects_resource_shortfall_not_just_forecast_interval`.

After the fix: baseline confidence 71.55 -> staff_shortage 67.35 -> emergency_surge 52.17, correctly ordered by severity.

## Modules
scenario_builder, simulation_engine, impact_engine, comparison_engine, cost_engine, resource_simulator, recommendation_optimizer, policy_simulator, uncertainty_engine, timeline_engine, scenario_library (10 built-in templates: holiday, festival, flu_season, heat_wave, emergency_surge, pandemic_surge, resource_expansion, budget_reduction, staff_shortage, weekend_operations), executive_reporting, visualization.

## Run
```
export PYTHONPATH=.
python -m pytest tests/digital_twin/
python -c "
from src.digital_twin.pipelines.digital_twin_pipeline import run_digital_twin_pipeline
from src.digital_twin.scenario_library.scenario_library import get_builtin_templates
result = run_digital_twin_pipeline('configs/digital_twin_config.yaml', get_builtin_templates()[:4])
print(result)
"
```

## Phase 8 integration guide
- `digital_twin_diagnostics.json` -> `optimization_report.best` is the recommended scenario, ready for Phase 8 policy-change proposals.
- Every `SimulationResult` already contains full Phase 6-shaped output (capacity/risk/resource/policy) so Phase 8 can diff against it without recomputation.
- Scenario Library templates are the natural seed set for Phase 8's automated what-if monitoring.
