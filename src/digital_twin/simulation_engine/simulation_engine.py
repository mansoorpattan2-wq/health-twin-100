"""
Digital Twin Engine / Simulation Engine (Module 2).

Design rationale
-----------------
This module deliberately contains **zero decision logic of its own** —
it imports and drives Phase 6's actual engines (Capacity, Risk, Resource
Planning, Recommendation, Priority, Confidence, Policy, Early Warning,
Scenario Rules) directly, exactly as instructed ("never duplicate
previous functionality"). A Digital Twin is not a new decision system;
it is the *same* decision system run against a hypothetical instead of
the observed present. If this module re-implemented capacity or risk
scoring, "what if" answers could silently drift from what the real
Decision Engine would say about the same numbers — reuse is what
guarantees the twin and the live system never disagree by construction.

**The forecast-recalculation formula is stated explicitly, not hidden**:
a scenario's admissions/discharges multipliers adjust the net bed-flow
by `admissions_multiplier / discharges_multiplier`; `occupancy_delta` is
then applied as a flat additive shift (representing an external one-off
occupancy change not explained by admissions/discharges alone, e.g. a
policy change in observation-status classification); the result is
re-expressed as a fraction of the scenario's own (possibly
`bed_capacity_delta`-adjusted) bed capacity. This is a transparent,
auditable operational model, not a learned one — consistent with every
other formula in this project being inspectable rather than a black box.

The **baseline scenario is not a special code path** — it is simply the
neutral `Scenario()` (all multipliers=1.0, all deltas=0) run through the
identical `simulate()` method, which is what guarantees baseline and
scenario outputs are always computed the same way and are safe to diff
in the Impact Analysis Engine (Module 3).
"""

from __future__ import annotations

import copy
from dataclasses import dataclass, field

from src.alert_engine.early_warning_engine import Alert, EarlyWarningEngine
from src.capacity_engine.capacity_intelligence import CapacityIntelligenceEngine, CapacityReport
from src.confidence_engine.confidence_engine import ConfidenceEngine, DecisionConfidenceReport
from src.decision_engine.configuration.decision_config import DecisionConfig
from src.decision_engine.forecast_generator import MetricForecast
from src.digital_twin.configuration.digital_twin_config import UncertaintySettings
from src.digital_twin.scenario_builder.scenario_builder import Scenario
from src.policy_engine.policy_engine import PolicyContext, PolicyEngine, PolicyEvaluation, PolicyThresholds
from src.priority_engine.priority_engine import PrioritizedRecommendation, PriorityEngine
from src.recommendation_engine.recommendation_engine import RecommendationEngine
from src.resource_planner.resource_planning import ResourcePlanningEngine, ResourcePlanReport
from src.risk_engine.risk_engine import RiskEngine, RiskReport
from src.scenario_rules.scenario_rule_engine import ScenarioContext, ScenarioRuleEngine, TriggeredScenario
from src.utils.exceptions import SimulationError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class BaselineContext:
    """Everything the Simulation Engine needs, loaded once and reused for every scenario run."""

    admissions_forecast: MetricForecast
    discharges_forecast: MetricForecast
    occupancy_series: object
    occupancy_forecast: MetricForecast
    decision_config: DecisionConfig
    trust_score: float
    drift_severity: str
    n_significant_feature_drifts: int
    ranking_stability: float
    data_quality_score: float
    prediction_stability_cv: float
    reference_date: str


@dataclass
class SimulationResult:
    scenario: Scenario
    admissions_forecast: MetricForecast
    discharges_forecast: MetricForecast
    occupancy_forecast: MetricForecast
    effective_bed_capacity: int
    capacity_report: CapacityReport
    risk_report: RiskReport
    resource_plan: ResourcePlanReport
    triggered_scenarios: list[TriggeredScenario]
    alerts: list[Alert]
    prioritized_recommendations: list[PrioritizedRecommendation]
    confidence_report: DecisionConfidenceReport
    policy_evaluations: list[PolicyEvaluation]

    def to_dict(self) -> dict:
        return {
            "scenario": self.scenario.to_dict(),
            "admissions_forecast": self.admissions_forecast.to_dict(),
            "discharges_forecast": self.discharges_forecast.to_dict(),
            "occupancy_forecast": self.occupancy_forecast.to_dict(),
            "effective_bed_capacity": self.effective_bed_capacity,
            "capacity_report": self.capacity_report.to_dict(),
            "risk_report": self.risk_report.to_dict(),
            "resource_plan": self.resource_plan.to_dict(),
            "triggered_scenarios": [s.to_dict() for s in self.triggered_scenarios],
            "alerts": [a.to_dict() for a in self.alerts],
            "prioritized_recommendations": [p.to_dict() for p in self.prioritized_recommendations],
            "confidence_report": self.confidence_report.to_dict(),
            "policy_evaluations": [p.to_dict() for p in self.policy_evaluations],
        }


class DigitalTwinSimulationEngine:
    """Propagates a Scenario through the entire Phase 6 decision chain, reusing every engine directly."""

    def __init__(self, uncertainty: UncertaintySettings):
        self.uncertainty = uncertainty

    def simulate(self, scenario: Scenario, ctx: BaselineContext) -> SimulationResult:
        with StageTimer(logger, "digital_twin_simulation", extra={"scenario": scenario.name}) as timer:
            try:
                admissions_forecast, discharges_forecast, occupancy_forecast, effective_capacity = self._recalculate_forecasts(scenario, ctx)

                capacity_settings = copy.deepcopy(ctx.decision_config.capacity)
                capacity_settings.total_bed_capacity = effective_capacity
                capacity_engine = CapacityIntelligenceEngine(capacity_settings)
                capacity_report = capacity_engine.analyze(ctx.occupancy_series, occupancy_forecast)

                resource_settings = copy.deepcopy(ctx.decision_config.resources)
                resource_settings.current_nurses = max(0.0, resource_settings.current_nurses + scenario.nurse_delta)
                resource_settings.current_case_workers = max(0.0, resource_settings.current_case_workers + scenario.case_worker_delta)
                resource_settings.current_support_staff = max(0.0, resource_settings.current_support_staff + scenario.support_staff_delta)
                resource_engine = ResourcePlanningEngine(capacity_settings, resource_settings)
                resource_plan = resource_engine.plan(
                    occupancy_forecast, resource_settings.current_nurses,
                    resource_settings.current_case_workers, resource_settings.current_support_staff,
                )

                interval_width_ratio = self._interval_width_ratio(admissions_forecast)
                interval_width_ratio *= self._uncertainty_multiplier(scenario)
                # An unresolved resource/staffing shortfall makes executing on the forecast more
                # uncertain even when the forecast's own interval is unchanged -- without this, a
                # scenario with a severe staff shortage could report identical Decision Confidence to
                # baseline (a real inconsistency caught during validation: "confidence unchanged despite
                # materially higher risk"). Only a shortfall (positive ratio) inflates uncertainty; a
                # surplus should not artificially manufacture confidence.
                interval_width_ratio *= 1.0 + max(0.0, resource_plan.max_shortfall_ratio)

                risk_engine = RiskEngine(ctx.decision_config.risk)
                risk_report = risk_engine.assess(
                    capacity_health_score=capacity_report.capacity_health_score, forecast_interval_width_ratio=interval_width_ratio,
                    drift_severity=ctx.drift_severity, prediction_stability_cv=ctx.prediction_stability_cv,
                    staffing_shortfall_ratio=resource_plan.max_shortfall_ratio, resource_shortfall_ratio=resource_plan.max_shortfall_ratio,
                )

                scenario_engine = ScenarioRuleEngine()
                scenario_context = ScenarioContext(
                    admissions_forecast=admissions_forecast, discharges_forecast=discharges_forecast,
                    capacity_status=capacity_report.capacity_status, capacity_buffer_pct=capacity_report.capacity_buffer_pct,
                    resource_max_shortfall_ratio=resource_plan.max_shortfall_ratio, holiday_dates=set(scenario.holiday_dates),
                )
                triggered_scenarios = scenario_engine.evaluate(scenario_context)

                alert_engine = EarlyWarningEngine(ctx.decision_config.alerts)
                alerts = alert_engine.generate(
                    admissions_forecast, discharges_forecast, capacity_report.capacity_status, capacity_report.expected_stress_days,
                    ctx.trust_score, ctx.drift_severity, ctx.n_significant_feature_drifts, ctx.data_quality_score,
                )
                if scenario.emergency_event:
                    alerts.append(self._emergency_alert(scenario))

                recommendation_engine = RecommendationEngine()
                recommendations = recommendation_engine.generate(
                    risk_report, capacity_report.capacity_status, resource_plan.max_shortfall_ratio, triggered_scenarios, ctx.trust_score,
                )
                priority_engine = PriorityEngine(ctx.decision_config.priority)
                prioritized_recommendations = priority_engine.prioritize(recommendations, ctx.reference_date)

                confidence_engine = ConfidenceEngine(ctx.decision_config.confidence)
                confidence_report = confidence_engine.score(
                    forecast_interval_width_ratio=interval_width_ratio, trust_score=ctx.trust_score,
                    prediction_drift_severity=ctx.drift_severity, data_quality_score=ctx.data_quality_score,
                    explanation_ranking_stability=ctx.ranking_stability,
                )

                policy_thresholds = PolicyThresholds(
                    capacity_stress_threshold=ctx.decision_config.capacity.stress_warning_threshold,
                    staffing_shortage_threshold=ctx.decision_config.resources.shortage_buffer_pct,
                )
                for key, value in scenario.policy_overrides.items():
                    if hasattr(policy_thresholds, key):
                        setattr(policy_thresholds, key, value)
                policy_engine = PolicyEngine(policy_thresholds)
                policy_context = PolicyContext(
                    capacity_utilization=capacity_report.current_occupancy_pct, decision_confidence_score=confidence_report.decision_confidence_score,
                    prediction_drift_severity=ctx.drift_severity, staffing_shortfall_ratio=resource_plan.max_shortfall_ratio,
                )
                policy_evaluations = policy_engine.evaluate(policy_context)

                timer.rows_processed = len(prioritized_recommendations)
                return SimulationResult(
                    scenario=scenario, admissions_forecast=admissions_forecast, discharges_forecast=discharges_forecast,
                    occupancy_forecast=occupancy_forecast, effective_bed_capacity=effective_capacity,
                    capacity_report=capacity_report, risk_report=risk_report, resource_plan=resource_plan,
                    triggered_scenarios=triggered_scenarios, alerts=alerts, prioritized_recommendations=prioritized_recommendations,
                    confidence_report=confidence_report, policy_evaluations=policy_evaluations,
                )
            except Exception as exc:  # noqa: BLE001
                raise SimulationError(f"Simulation failed for scenario '{scenario.name}': {exc}") from exc

    def _recalculate_forecasts(self, scenario: Scenario, ctx: BaselineContext) -> tuple[MetricForecast, MetricForecast, MetricForecast, int]:
        admissions_forecast = self._scale_forecast(ctx.admissions_forecast, scenario.admissions_multiplier)
        discharges_forecast = self._scale_forecast(ctx.discharges_forecast, scenario.discharges_multiplier)

        effective_capacity = max(1, ctx.decision_config.capacity.total_bed_capacity + scenario.bed_capacity_delta)
        net_flow_multiplier = scenario.admissions_multiplier / max(1e-6, scenario.discharges_multiplier)

        base_capacity = ctx.decision_config.capacity.total_bed_capacity
        new_points, new_lower, new_upper = [], [], []
        for point, lower, upper in zip(ctx.occupancy_forecast.point_forecast, ctx.occupancy_forecast.lower_bound, ctx.occupancy_forecast.upper_bound):
            occupied_beds_baseline = point * base_capacity
            occupied_beds_scenario = occupied_beds_baseline * net_flow_multiplier + scenario.occupancy_delta * base_capacity
            occupied_beds_scenario = max(0.0, occupied_beds_scenario)
            new_points.append(occupied_beds_scenario / effective_capacity)
            new_lower.append(max(0.0, (lower * base_capacity * net_flow_multiplier + scenario.occupancy_delta * base_capacity)) / effective_capacity)
            new_upper.append((upper * base_capacity * net_flow_multiplier + scenario.occupancy_delta * base_capacity) / effective_capacity)

        occupancy_forecast = MetricForecast(
            metric=ctx.occupancy_forecast.metric, model_name=ctx.occupancy_forecast.model_name, dates=list(ctx.occupancy_forecast.dates),
            point_forecast=new_points, lower_bound=new_lower, upper_bound=new_upper,
            interval_is_approximate=True, historical_mean=ctx.occupancy_forecast.historical_mean, historical_std=ctx.occupancy_forecast.historical_std,
        )
        return admissions_forecast, discharges_forecast, occupancy_forecast, effective_capacity

    def _scale_forecast(self, forecast: MetricForecast, multiplier: float) -> MetricForecast:
        return MetricForecast(
            metric=forecast.metric, model_name=forecast.model_name, dates=list(forecast.dates),
            point_forecast=[v * multiplier for v in forecast.point_forecast],
            lower_bound=[v * multiplier for v in forecast.lower_bound],
            upper_bound=[v * multiplier for v in forecast.upper_bound],
            interval_is_approximate=forecast.interval_is_approximate,
            historical_mean=forecast.historical_mean, historical_std=forecast.historical_std,
        )

    def _interval_width_ratio(self, forecast: MetricForecast) -> float:
        avg_point = sum(abs(v) for v in forecast.point_forecast) / len(forecast.point_forecast)
        avg_width = sum(u - l for u, l in zip(forecast.upper_bound, forecast.lower_bound)) / len(forecast.point_forecast)
        return avg_width / (avg_point + 1e-6)

    def _uncertainty_multiplier(self, scenario: Scenario) -> float:
        multiplier = 1.0
        if scenario.emergency_event:
            multiplier *= self.uncertainty.emergency_event_uncertainty_multiplier
        deviation = abs(scenario.admissions_multiplier - 1.0) + abs(scenario.discharges_multiplier - 1.0)
        multiplier *= 1.0 + deviation * self.uncertainty.per_multiplier_uncertainty_gain
        return multiplier

    def _emergency_alert(self, scenario: Scenario) -> Alert:
        from src.alert_engine.early_warning_engine import AlertSeverity
        return Alert(
            alert_type="emergency_event_simulated", severity=AlertSeverity.CRITICAL,
            message=f"Scenario '{scenario.name}' simulates an active emergency event.",
            evidence={"scenario": scenario.name}, recommended_action="Activate emergency response protocol and reassess staffing immediately.",
        )
