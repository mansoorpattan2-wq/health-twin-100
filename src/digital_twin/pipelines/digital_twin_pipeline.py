"""Digital Twin Pipeline Orchestrator. Loads Phase 1/4/5/6 outputs once, builds a BaselineContext, then
simulates the baseline plus every requested scenario through the Simulation Engine (which itself reuses
every Phase 6 engine directly), and runs impact/comparison/cost/optimization/uncertainty/timeline/policy
analysis over the results before generating the executive report and visualizations."""
from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path
import pandas as pd
from src.benchmarking.model_registry.benchmark_registry import BenchmarkModelRegistry
from src.decision_engine.configuration.decision_config import DecisionConfig
from src.decision_engine.forecast_generator import ForecastGenerator
from src.digital_twin.comparison_engine.comparison_lab import ScenarioComparisonLab
from src.digital_twin.configuration.digital_twin_config import DigitalTwinConfig
from src.digital_twin.cost_engine.cost_engine import CostEfficiencyEngine
from src.digital_twin.executive_reporting.executive_report import ExecutiveReportGenerator, ExecutiveReportSections
from src.digital_twin.impact_engine.impact_analysis_engine import ImpactAnalysisEngine
from src.digital_twin.policy_simulator.policy_simulator import PolicySimulator
from src.digital_twin.recommendation_optimizer.recommendation_optimizer import RecommendationOptimizer
from src.digital_twin.resource_simulator.resource_simulator import ResourceSimulator
from src.digital_twin.scenario_builder.scenario_builder import Scenario, baseline_scenario
from src.digital_twin.simulation_engine.simulation_engine import BaselineContext, DigitalTwinSimulationEngine
from src.digital_twin.timeline_engine.timeline_lab import TimelineLab
from src.digital_twin.uncertainty_engine.uncertainty_engine import UncertaintyEngine
from src.digital_twin.visualization.digital_twin_visualization import DigitalTwinVisualizationStudio
from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)


@dataclass
class DigitalTwinPipelineResult:
    run_id: str
    best_scenario: str | None
    n_scenarios_simulated: int
    report_paths: dict[str, str]
    figure_paths: list[str]


class DigitalTwinPipeline:
    def __init__(self, config: DigitalTwinConfig, decision_config: DecisionConfig):
        self.config = config
        self.decision_config = decision_config
        self.forecast_generator = ForecastGenerator(seasonal_period=7, confidence_level=0.80)
        self.simulation_engine = DigitalTwinSimulationEngine(config.uncertainty)
        self.impact_engine = ImpactAnalysisEngine()
        self.comparison_lab = ScenarioComparisonLab()
        self.cost_engine = CostEfficiencyEngine(config.cost)
        self.resource_simulator = ResourceSimulator()
        self.optimizer = RecommendationOptimizer(config.optimization)
        self.uncertainty_engine = UncertaintyEngine(config.uncertainty)
        self.timeline_lab = TimelineLab()
        self.policy_simulator = PolicySimulator()
        self.report_generator = ExecutiveReportGenerator()
        self.visualization = DigitalTwinVisualizationStudio(config.paths.figures_dir)

    def _load_json(self, path: str) -> dict:
        p = Path(path)
        if not p.exists():
            raise HealthTwinError(f"Required upstream diagnostics file not found: {p}")
        return json.loads(p.read_text(encoding="utf-8"))

    def _build_baseline_context(self) -> BaselineContext:
        df = pd.read_csv(self.config.paths.processed_data_path)
        date_col = self.decision_config.schema.date_column
        df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
        df = df.dropna(subset=[date_col]).sort_values(date_col).reset_index(drop=True)

        benchmark_diag = self._load_json(self.config.paths.benchmark_diagnostics_path)
        explain_diag = self._load_json(self.config.paths.explainability_diagnostics_path)
        research_diag = self._load_json(self.config.paths.research_diagnostics_path)

        champion_name = benchmark_diag["champion_selection"]["champion"]["model_name"]
        horizon = max(self.decision_config.schema.forecast_horizons)

        registry = BenchmarkModelRegistry(self.decision_config.paths.model_registry_dir)
        adm_col = self.decision_config.schema.admissions_column
        dis_col = self.decision_config.schema.discharges_column
        occ_col = self.decision_config.schema.occupancy_column

        adm_df = df[[date_col, adm_col]].dropna()
        dis_df = df[[date_col, dis_col]].dropna()
        occ_df = df[[date_col, occ_col]].dropna()
        occupancy_series = occ_df[occ_col]
        dates = df[date_col]

        result = benchmark_diag.get("validation_results", {}).get(champion_name, {})
        horizons = result.get("horizon_results", {})
        residual_std = None
        prediction_stability_cv = 0.3
        if horizons:
            first_h = sorted(horizons.keys(), key=lambda h: int(h))[0]
            residual_std = horizons[first_h]["metrics"].get("rmse")
            prediction_stability_cv = horizons[first_h].get("prediction_stability_cv", 0.3)

        def _reg_args(metric_col: str) -> dict:
            rec = registry.find_latest_record(champion_name, target_column=metric_col)
            bundle = registry.load_latest_model(champion_name, target_column=metric_col)
            return {
                "model_params": rec.get("params") if rec else None,
                "fitted_model": bundle["model"] if bundle else None,
            }

        admissions_forecast = self.forecast_generator.generate(
            "admissions", adm_df[adm_col], adm_df[date_col], horizon, champion_name, residual_std, **_reg_args(adm_col)
        )
        discharges_forecast = self.forecast_generator.generate(
            "discharges", dis_df[dis_col], dis_df[date_col], horizon, champion_name, **_reg_args(dis_col)
        )
        occupancy_forecast = self.forecast_generator.generate(
            "occupancy_rate", occ_df[occ_col], occ_df[date_col], horizon, champion_name, **_reg_args(occ_col)
        )

        trust_score = explain_diag.get("trust_report", {}).get("trust_score", 60.0)
        drift_severity = explain_diag.get("drift_report", {}).get("prediction_drift_severity", "moderate")
        n_sig_drift = sum(1 for f in explain_diag.get("drift_report", {}).get("feature_drift", []) if f["severity"] == "significant")
        ranking_stability = explain_diag.get("global_explanation", {}).get("ranking_stability", 0.7)
        data_quality_score = research_diag.get("dataset_intelligence", {}).get("dataset_health_score", 0.75)

        return BaselineContext(
            admissions_forecast=admissions_forecast, discharges_forecast=discharges_forecast,
            occupancy_series=occupancy_series, occupancy_forecast=occupancy_forecast,
            decision_config=self.decision_config, trust_score=trust_score, drift_severity=drift_severity,
            n_significant_feature_drifts=n_sig_drift, ranking_stability=ranking_stability,
            data_quality_score=data_quality_score, prediction_stability_cv=prediction_stability_cv,
            reference_date=str(dates.iloc[-1].date()),
        )

    def run(self, scenarios: list[Scenario]) -> DigitalTwinPipelineResult:
        run_id = bind_run_id()
        logger.info("Digital Twin pipeline starting", extra={"run_id": run_id, "n_scenarios": len(scenarios)})

        ctx = self._build_baseline_context()
        all_scenarios = [baseline_scenario()] + scenarios

        results = [self.simulation_engine.simulate(s, ctx) for s in all_scenarios]
        costs = [self.cost_engine.compute(r) for r in results]
        results_and_costs = list(zip(results, costs))

        baseline_result, baseline_cost = results_and_costs[0]
        impacts = [
            self.impact_engine.analyze(baseline_result, r, baseline_cost, c) for r, c in results_and_costs[1:]
        ]
        comparison_table = self.comparison_lab.compare(results_and_costs)
        resource_sims = [self.resource_simulator.simulate(r.scenario.name, r.resource_plan) for r in results]
        optimization_report = self.optimizer.optimize(results_and_costs)
        uncertainty_reports = [self.uncertainty_engine.quantify(r, optimization_report) for r in results]
        timeline = self.timeline_lab.build(results)
        policy_report = self.policy_simulator.simulate(results)

        figure_paths = self._generate_visualizations(comparison_table, timeline, optimization_report, results)

        sections = self._build_report_sections(all_scenarios, results_and_costs, impacts, comparison_table, optimization_report, policy_report, resource_sims)
        report_paths = self.report_generator.save(sections, run_id, self.config.pipeline_version, self.config.paths.reports_dir)

        self._persist_raw_artifacts(results, costs, impacts, comparison_table, optimization_report, uncertainty_reports, policy_report, resource_sims)

        logger.info("Digital Twin pipeline complete", extra={"run_id": run_id, "best": optimization_report.best.scenario_name if optimization_report.best else None})

        return DigitalTwinPipelineResult(
            run_id=run_id, best_scenario=optimization_report.best.scenario_name if optimization_report.best else None,
            n_scenarios_simulated=len(all_scenarios), report_paths=report_paths, figure_paths=figure_paths,
        )

    def _generate_visualizations(self, comparison_table, timeline, optimization_report, results) -> list[str]:
        return [
            self.visualization.plot_scenario_comparison_dashboard(comparison_table),
            self.visualization.plot_risk_heatmap(comparison_table),
            self.visualization.plot_forecast_timeline(timeline),
            self.visualization.plot_capacity_timeline(timeline),
            self.visualization.plot_confidence_timeline(timeline),
            self.visualization.plot_cost_comparison(comparison_table),
            self.visualization.plot_radar(comparison_table),
            self.visualization.plot_scenario_ranking(optimization_report),
            self.visualization.plot_decision_flow(),
            self.visualization.plot_resource_allocation(comparison_table, results),
        ]

    def _build_report_sections(self, all_scenarios, results_and_costs, impacts, comparison_table, optimization_report, policy_report, resource_sims) -> ExecutiveReportSections:
        best = optimization_report.best
        executive_summary = (
            f"Simulated {len(all_scenarios)} scenario(s) (including baseline). "
            f"Best scenario: **{best.scenario_name if best else 'none viable'}** "
            + (f"(composite score {best.composite_score:.3f})." if best else ".")
        )
        scenario_description = "\n".join(f"- `{s.name}`: {s.description}" for s in all_scenarios)
        methodology = (
            "Every scenario is propagated through the identical Phase 6 decision chain (Capacity -> Risk -> "
            "Resource Planning -> Recommendations -> Priority -> Confidence -> Policy), reusing those engines "
            "directly rather than reimplementing decision logic. Baseline is scenario zero, computed via the "
            "same code path as every other scenario."
        )
        forecast_comparison = comparison_table.to_markdown()
        risk_comparison = "\n".join(f"- `{r.scenario_name}`: {r.risk_level} (score={r.risk_score:.3f})" for r in comparison_table.rows)
        capacity_analysis = "\n".join(f"- `{r.scenario_name}`: {r.capacity_status} (health={r.capacity_health_score:.1%})" for r in comparison_table.rows)
        resource_analysis = "\n".join(rs.to_markdown() for rs in resource_sims)
        cost_analysis = "\n".join(c.to_markdown() for _, c in results_and_costs)
        recommendation_comparison = "\n".join(i.to_markdown() for i in impacts) or "No non-baseline scenarios simulated."
        best_scenario_section = optimization_report.to_markdown()
        decision_confidence = "\n".join(f"- `{r.scenario_name}`: {r.confidence_score:.0f}/100" for r in comparison_table.rows)
        responsible_ai_notes = (
            "This Digital Twin is decision-support only. All scenario outputs are transparent, formula-based "
            "recalculations of Phase 6's real engines — never a new black-box model. It must never be used "
            "to justify clinical or patient-level decisions, only operational capacity/resource planning."
        )
        limitations = (
            "- Forecast recalculation under scenarios uses a documented, transparent net-flow multiplier model, "
            "not a re-trained forecasting model — extreme multipliers push it outside the range it was designed for.\n"
            "- Cost figures are illustrative unit-cost x quantity estimates, not a certified financial model.\n"
            + policy_report.to_markdown()
        )
        future_monitoring = "- Re-run this pipeline whenever Phase 6's baseline forecast or Trust Score changes materially.\n- Feed the best scenario back into Phase 6 as a candidate policy update for Phase 8 review."

        return ExecutiveReportSections(
            executive_summary=executive_summary, scenario_description=scenario_description, simulation_methodology=methodology,
            forecast_comparison=forecast_comparison, risk_comparison=risk_comparison, capacity_analysis=capacity_analysis,
            resource_analysis=resource_analysis, cost_analysis=cost_analysis, recommendation_comparison=recommendation_comparison,
            best_scenario=best_scenario_section, decision_confidence=decision_confidence, responsible_ai_notes=responsible_ai_notes,
            limitations=limitations, future_monitoring=future_monitoring,
        )

    def _persist_raw_artifacts(self, results, costs, impacts, comparison_table, optimization_report, uncertainty_reports, policy_report, resource_sims) -> None:
        reports_dir = Path(self.config.paths.reports_dir)
        reports_dir.mkdir(parents=True, exist_ok=True)
        artifacts = {
            "simulation_results": {r.scenario.name: r.to_dict() for r in results},
            "costs": {c.scenario_name: c.to_dict() for c in costs},
            "impacts": [i.to_dict() for i in impacts],
            "comparison_table": comparison_table.to_dict(),
            "optimization_report": optimization_report.to_dict(),
            "uncertainty_reports": [u.to_dict() for u in uncertainty_reports],
            "policy_report": policy_report.to_dict(),
            "resource_simulations": [rs.to_dict() for rs in resource_sims],
        }
        (reports_dir / "digital_twin_diagnostics.json").write_text(json.dumps(artifacts, indent=2, default=str), encoding="utf-8")


def run_digital_twin_pipeline(config_path: str, scenarios: list[Scenario]) -> DigitalTwinPipelineResult:
    config = DigitalTwinConfig.from_yaml(config_path)
    decision_config = DecisionConfig.from_yaml(config.paths.decision_engine_config_path)
    pipeline = DigitalTwinPipeline(config, decision_config)
    return pipeline.run(scenarios)
