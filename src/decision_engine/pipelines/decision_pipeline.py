"""
Decision Intelligence Engine — Pipeline Orchestrator.

Design rationale
-----------------
Consumes Phase 1's processed dataset, Phase 4's champion model and
benchmark diagnostics, and Phase 5's trust/drift/explainability
diagnostics directly — no retraining, no re-benchmarking, no
re-explaining. The single new piece of computation this phase performs
is the forward-looking forecast itself (via `ForecastGenerator`), since
every prior phase only produced backtest evaluations, not live forecasts
for future dates — everything else is analysis and decision logic layered
on top of that forecast plus prior phases' already-computed diagnostics.

**Execution order mirrors the module numbering in the brief**: Capacity
first (needs only the forecast), Risk second (needs Capacity's health
score plus Phase 4/5 diagnostics), Resource Planning third (needs the
occupancy forecast), Early Warning fourth (needs Capacity + forecasts +
Phase 5 signals), Scenario Rules and Recommendations fifth/seventh (need
Risk + Capacity + Resource outputs), Priority sixth (needs
Recommendations), Confidence eighth (independent of the decision chain,
computed from forecast/trust/drift signals), Policy ninth (needs
Capacity + Confidence + Resource outputs), then Reporting, Dashboard API,
and Visualization last, since all three are pure presentation over
everything computed before them — the same "presentation never
recomputes" discipline used in every prior phase.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.benchmarking.model_registry.benchmark_registry import BenchmarkModelRegistry
from src.confidence_engine.confidence_engine import ConfidenceEngine
from src.capacity_engine.capacity_intelligence import CapacityIntelligenceEngine
from src.decision_engine.configuration.decision_config import DecisionConfig
from src.decision_engine.dashboard_api.dashboard_data_api import DashboardDataAPI
from src.decision_engine.forecast_generator import ForecastGenerator
from src.decision_engine.reporting.decision_report import DecisionReportGenerator, DecisionReportSections
from src.decision_engine.visualization.decision_visualization import DecisionVisualizationStudio
from src.alert_engine.early_warning_engine import EarlyWarningEngine
from src.policy_engine.policy_engine import PolicyContext, PolicyEngine, PolicyThresholds
from src.priority_engine.priority_engine import PriorityEngine
from src.recommendation_engine.recommendation_engine import RecommendationEngine
from src.resource_planner.resource_planning import ResourcePlanningEngine
from src.risk_engine.risk_engine import RiskEngine
from src.scenario_rules.scenario_rule_engine import ScenarioContext, ScenarioRuleEngine
from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)


@dataclass
class DecisionPipelineResult:
    run_id: str
    capacity_status: str
    overall_risk_level: str
    decision_confidence_score: float
    n_recommendations: int
    n_alerts: int
    report_paths: dict[str, str]
    dashboard_payload_path: str
    figure_paths: list[str]


class DecisionIntelligencePipeline:
    """Orchestrates the full Phase 6 Decision Intelligence flow, consuming Phase 1-5 outputs directly."""

    def __init__(self, config: DecisionConfig):
        self.config = config
        self.forecast_generator = ForecastGenerator(seasonal_period=7, confidence_level=0.80)
        self.capacity_engine = CapacityIntelligenceEngine(config.capacity)
        self.risk_engine = RiskEngine(config.risk)
        self.resource_engine = ResourcePlanningEngine(config.capacity, config.resources)
        self.alert_engine = EarlyWarningEngine(config.alerts)
        self.scenario_engine = ScenarioRuleEngine()
        self.recommendation_engine = RecommendationEngine()
        self.priority_engine = PriorityEngine(config.priority)
        self.confidence_engine = ConfidenceEngine(config.confidence)
        self.policy_engine = PolicyEngine(PolicyThresholds(
            capacity_stress_threshold=config.capacity.stress_warning_threshold,
            staffing_shortage_threshold=config.resources.shortage_buffer_pct,
        ))
        self.report_generator = DecisionReportGenerator()
        self.dashboard_api = DashboardDataAPI()
        self.visualization = DecisionVisualizationStudio(config.paths.figures_dir)

    def run(self) -> DecisionPipelineResult:
        run_id = bind_run_id()
        logger.info("Decision Intelligence Engine starting", extra={"run_id": run_id})

        df = pd.read_csv(self.config.paths.processed_data_path)
        date_col = self.config.schema.date_column
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df = df.dropna(subset=[date_col]).sort_values(date_col).reset_index(drop=True)

        benchmark_diagnostics = self._load_json(self.config.paths.benchmark_diagnostics_path)
        explainability_diagnostics = self._load_json(self.config.paths.explainability_diagnostics_path)
        research_diagnostics = self._load_json(self.config.paths.research_diagnostics_path)

        champion_name = benchmark_diagnostics["champion_selection"]["champion"]["model_name"]
        horizon = max(self.config.schema.forecast_horizons)

        registry = BenchmarkModelRegistry(self.config.paths.model_registry_dir)
        adm_col = self.config.schema.admissions_column
        dis_col = self.config.schema.discharges_column
        occ_col = self.config.schema.occupancy_column

        adm_df = df[[date_col, adm_col]].dropna()
        dis_df = df[[date_col, dis_col]].dropna()
        occ_df = df[[date_col, occ_col]].dropna()
        occupancy_series = occ_df[occ_col]
        dates = df[date_col]

        def _reg_args(metric_col: str) -> dict:
            rec = registry.find_latest_record(champion_name, target_column=metric_col)
            bundle = registry.load_latest_model(champion_name, target_column=metric_col)
            return {
                "model_params": rec.get("params") if rec else None,
                "fitted_model": bundle["model"] if bundle else None,
            }

        admissions_residual_std = self._residual_std(benchmark_diagnostics, champion_name)
        admissions_forecast = self.forecast_generator.generate(
            "admissions", adm_df[adm_col], adm_df[date_col], horizon, champion_name, admissions_residual_std, **_reg_args(adm_col)
        )
        discharges_forecast = self.forecast_generator.generate(
            "discharges", dis_df[dis_col], dis_df[date_col], horizon, champion_name, **_reg_args(dis_col)
        )
        occupancy_forecast = self.forecast_generator.generate(
            "occupancy_rate", occ_df[occ_col], occ_df[date_col], horizon, champion_name, **_reg_args(occ_col)
        )

        capacity_report = self.capacity_engine.analyze(occupancy_series, occupancy_forecast)

        resource_plan = self.resource_engine.plan(
            occupancy_forecast, self.config.resources.current_nurses,
            self.config.resources.current_case_workers, self.config.resources.current_support_staff,
        )

        trust_score = explainability_diagnostics.get("trust_report", {}).get("trust_score", 60.0)
        drift_severity = explainability_diagnostics.get("drift_report", {}).get("prediction_drift_severity", "moderate")
        n_significant_feature_drifts = sum(
            1 for f in explainability_diagnostics.get("drift_report", {}).get("feature_drift", []) if f["severity"] == "significant"
        )
        ranking_stability = explainability_diagnostics.get("global_explanation", {}).get("ranking_stability", 0.7)
        data_quality_score = research_diagnostics.get("dataset_intelligence", {}).get("dataset_health_score", 0.75)
        prediction_stability_cv = self._prediction_stability(benchmark_diagnostics, champion_name)

        interval_width_ratio = self._interval_width_ratio(admissions_forecast)

        risk_report = self.risk_engine.assess(
            capacity_health_score=capacity_report.capacity_health_score, forecast_interval_width_ratio=interval_width_ratio,
            drift_severity=drift_severity, prediction_stability_cv=prediction_stability_cv,
            staffing_shortfall_ratio=resource_plan.max_shortfall_ratio, resource_shortfall_ratio=resource_plan.max_shortfall_ratio,
        )

        scenario_context = ScenarioContext(
            admissions_forecast=admissions_forecast, discharges_forecast=discharges_forecast,
            capacity_status=capacity_report.capacity_status, capacity_buffer_pct=capacity_report.capacity_buffer_pct,
            resource_max_shortfall_ratio=resource_plan.max_shortfall_ratio, holiday_dates=set(),
        )
        triggered_scenarios = self.scenario_engine.evaluate(scenario_context)

        alerts = self.alert_engine.generate(
            admissions_forecast, discharges_forecast, capacity_report.capacity_status, capacity_report.expected_stress_days,
            trust_score, drift_severity, n_significant_feature_drifts, data_quality_score,
        )

        recommendations = self.recommendation_engine.generate(
            risk_report, capacity_report.capacity_status, resource_plan.max_shortfall_ratio, triggered_scenarios, trust_score,
        )
        reference_date = str(dates.iloc[-1].date())
        prioritized_recommendations = self.priority_engine.prioritize(recommendations, reference_date)

        confidence_report = self.confidence_engine.score(
            forecast_interval_width_ratio=interval_width_ratio, trust_score=trust_score,
            prediction_drift_severity=drift_severity, data_quality_score=data_quality_score,
            explanation_ranking_stability=ranking_stability,
        )

        policy_context = PolicyContext(
            capacity_utilization=capacity_report.current_occupancy_pct, decision_confidence_score=confidence_report.decision_confidence_score,
            prediction_drift_severity=drift_severity, staffing_shortfall_ratio=resource_plan.max_shortfall_ratio,
        )
        policy_evaluations = self.policy_engine.evaluate(policy_context)

        figure_paths = self._generate_visualizations(occupancy_forecast, admissions_forecast, risk_report, prioritized_recommendations, resource_plan, alerts, confidence_report)

        sections = self._build_report_sections(
            champion_name, admissions_forecast, occupancy_forecast, capacity_report, risk_report,
            prioritized_recommendations, confidence_report, resource_plan, alerts, policy_evaluations, trust_score,
        )
        report_paths = self.report_generator.save(sections, run_id, self.config.pipeline_version, self.config.paths.reports_dir)

        dashboard_payload = self.dashboard_api.build(
            run_id, admissions_forecast, occupancy_forecast, capacity_report, risk_report,
            prioritized_recommendations, alerts, confidence_report, resource_plan, triggered_scenarios, trust_score,
        )
        dashboard_path = self.dashboard_api.save(dashboard_payload, self.config.paths.dashboard_api_dir)

        self._persist_raw_artifacts(capacity_report, risk_report, resource_plan, alerts, prioritized_recommendations, confidence_report, policy_evaluations, triggered_scenarios)

        logger.info("Decision Intelligence Engine complete", extra={"run_id": run_id, "capacity_status": capacity_report.capacity_status})

        return DecisionPipelineResult(
            run_id=run_id, capacity_status=capacity_report.capacity_status, overall_risk_level=risk_report.overall_level.value,
            decision_confidence_score=confidence_report.decision_confidence_score, n_recommendations=len(prioritized_recommendations),
            n_alerts=len(alerts), report_paths=report_paths, dashboard_payload_path=dashboard_path, figure_paths=figure_paths,
        )

    # ------------------------------------------------------------------

    def _load_json(self, path: str) -> dict:
        p = Path(path)
        if not p.exists():
            raise HealthTwinError(f"Required upstream diagnostics file not found: {p}")
        return json.loads(p.read_text(encoding="utf-8"))

    def _residual_std(self, benchmark_diagnostics: dict, model_name: str) -> float | None:
        result = benchmark_diagnostics.get("validation_results", {}).get(model_name)
        if not result:
            return None
        horizons = result.get("horizon_results", {})
        if not horizons:
            return None
        first_horizon = sorted(horizons.keys(), key=lambda h: int(h))[0]
        return horizons[first_horizon]["metrics"].get("rmse")

    def _prediction_stability(self, benchmark_diagnostics: dict, model_name: str) -> float:
        result = benchmark_diagnostics.get("validation_results", {}).get(model_name)
        if not result:
            return 0.3
        horizons = result.get("horizon_results", {})
        if not horizons:
            return 0.3
        first_horizon = sorted(horizons.keys(), key=lambda h: int(h))[0]
        return horizons[first_horizon].get("prediction_stability_cv", 0.3)

    def _interval_width_ratio(self, forecast) -> float:
        avg_point = sum(abs(v) for v in forecast.point_forecast) / len(forecast.point_forecast)
        avg_width = sum(u - l for u, l in zip(forecast.upper_bound, forecast.lower_bound)) / len(forecast.point_forecast)
        return avg_width / (avg_point + 1e-6)

    def _generate_visualizations(self, occupancy_forecast, admissions_forecast, risk_report, prioritized_recommendations, resource_plan, alerts, confidence_report) -> list[str]:
        paths = [
            self.visualization.plot_capacity_trend(occupancy_forecast, self.config.capacity.stress_warning_threshold, self.config.capacity.stress_critical_threshold),
            self.visualization.plot_risk_timeline(risk_report),
            self.visualization.plot_resource_forecast(resource_plan),
            self.visualization.plot_alert_dashboard(alerts),
            self.visualization.plot_confidence_gauge(confidence_report),
            self.visualization.plot_decision_flow(),
            self.visualization.plot_operational_heatmap(occupancy_forecast, admissions_forecast),
        ]
        if prioritized_recommendations:
            paths.append(self.visualization.plot_recommendation_timeline(prioritized_recommendations))
            paths.append(self.visualization.plot_priority_matrix(prioritized_recommendations))
        return paths

    def _build_report_sections(
        self, champion_name, admissions_forecast, occupancy_forecast, capacity_report, risk_report,
        prioritized_recommendations, confidence_report, resource_plan, alerts, policy_evaluations, trust_score,
    ) -> DecisionReportSections:
        top_rec = prioritized_recommendations[0] if prioritized_recommendations else None
        executive_summary = (
            f"Capacity status: {capacity_report.capacity_status.upper()}. Overall risk: {risk_report.overall_level.value.upper()}. "
            f"Decision Confidence: {confidence_report.decision_confidence_score:.0f}/100 ({confidence_report.reliability_level}). "
            f"Top priority action: {top_rec.recommendation.action.value if top_rec else 'none'}. "
            f"Forecast generated using Phase 4 champion model `{champion_name}`, Trust Score {trust_score:.0f}/100 (Phase 5)."
        )
        forecast_summary = (
            f"Admissions forecast (next {len(admissions_forecast.dates)} days): "
            f"{admissions_forecast.point_forecast[0]:.1f} to {admissions_forecast.point_forecast[-1]:.1f}, "
            f"historical mean {admissions_forecast.historical_mean:.1f}. Confidence bands are approximate "
            f"(derived from historical residual spread; `{champion_name}` does not natively support intervals)."
        )
        triggered_policies = [p for p in policy_evaluations if p.triggered]
        policy_section = "\n".join(p.to_markdown() for p in policy_evaluations)
        if triggered_policies:
            policy_section = f"**{len(triggered_policies)} polic{'y' if len(triggered_policies)==1 else 'ies'} triggered.**\n\n" + policy_section

        return DecisionReportSections(
            executive_summary=executive_summary,
            forecast_summary=forecast_summary,
            capacity_overview=capacity_report.to_markdown(),
            risk_assessment=risk_report.to_markdown(),
            operational_recommendations="\n".join(r.recommendation.to_markdown() for r in prioritized_recommendations),
            priority_actions="\n".join(f"{i+1}. **{p.recommendation.action.value}** ({p.criticality.value}, score={p.priority_score:.0f}) — {p.execution_timeline}" for i, p in enumerate(prioritized_recommendations)),
            confidence_analysis=confidence_report.to_markdown(),
            resource_planning=resource_plan.to_markdown(),
            early_warnings="\n".join(a.to_markdown() for a in alerts) or "No alerts triggered this cycle.",
            policy_evaluation=policy_section,
            responsible_ai_notes=(
                "All recommendations in this report are decision-support only, generated by transparent, "
                "evidence-linked rules — not a black-box model. This system informs operational capacity "
                "and staffing planning; it must never be used for clinical or patient-level decisions. "
                "Every recommendation cites the specific evidence that triggered it (see Operational "
                "Recommendations above) and carries an explicit confidence level so a human reviewer can "
                "weigh how much to rely on it."
            ),
            future_monitoring_recommendations=(
                "- Re-run this pipeline whenever Phase 4 promotes a new champion or Phase 5's Trust Score changes materially.\n"
                "- Track Decision Confidence Score trend cycle-over-cycle; a sustained decline should trigger the same "
                "review the confidence_floor_policy would require in a single cycle.\n"
                "- Feed the dashboard payload from this run into Phase 7's Scenario Simulation Engine as the baseline "
                "against which simulated interventions are compared."
            ),
        )

    def _persist_raw_artifacts(self, capacity_report, risk_report, resource_plan, alerts, prioritized_recommendations, confidence_report, policy_evaluations, triggered_scenarios) -> None:
        reports_dir = Path(self.config.paths.reports_dir)
        reports_dir.mkdir(parents=True, exist_ok=True)
        artifacts = {
            "capacity_report": capacity_report.to_dict(), "risk_report": risk_report.to_dict(),
            "resource_plan": resource_plan.to_dict(), "alerts": [a.to_dict() for a in alerts],
            "prioritized_recommendations": [p.to_dict() for p in prioritized_recommendations],
            "confidence_report": confidence_report.to_dict(), "policy_evaluations": [p.to_dict() for p in policy_evaluations],
            "triggered_scenarios": [s.to_dict() for s in triggered_scenarios],
        }
        (reports_dir / "decision_engine_diagnostics.json").write_text(json.dumps(artifacts, indent=2, default=str), encoding="utf-8")


def run_decision_pipeline(config_path: str) -> DecisionPipelineResult:
    """Convenience entry point: load config from YAML and execute the Decision Intelligence Engine."""
    config = DecisionConfig.from_yaml(config_path)
    pipeline = DecisionIntelligencePipeline(config)
    return pipeline.run()
