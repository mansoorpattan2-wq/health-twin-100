from __future__ import annotations
from app.infrastructure.integrations import (
    diagnostics_loader as dl,
    forecast_integration as fi,
    simulation_integration as si,
)

_VALID_METRICS = {"admissions", "discharges", "transfers", "occupancy_rate"}


class ServiceError(Exception):
    pass


class ForecastService:
    def generate(self, metric: str, horizon: int) -> dict:
        if metric not in _VALID_METRICS:
            raise ServiceError(f"Unknown metric '{metric}'. Valid: {sorted(_VALID_METRICS)}")
        if not (1 <= horizon <= 90):
            raise ServiceError("horizon must be between 1 and 90 days")
        return fi.generate_forecast(metric, horizon)

    def champion_metadata(self) -> dict:
        return fi.get_champion_metadata()

    def history(self, metric: str, limit: int) -> dict:
        if metric not in _VALID_METRICS:
            raise ServiceError(f"Unknown metric '{metric}'. Valid: {sorted(_VALID_METRICS)}")
        return fi.get_prediction_history(metric, limit)


class ExplainabilityService:
    def global_explanation(self) -> dict:
        return dl.load_explainability_diagnostics()["global_explanation"]

    def local_explanations(self) -> list[dict]:
        return dl.load_explainability_diagnostics()["local_explanations"]

    def trust_report(self) -> dict:
        return dl.load_explainability_diagnostics()["trust_report"]

    def drift_report(self) -> dict:
        return dl.load_explainability_diagnostics()["drift_report"]

    def sensitivity_report(self) -> dict:
        return dl.load_explainability_diagnostics()["sensitivity_report"]

    def responsible_ai_report(self) -> dict:
        return dl.load_explainability_diagnostics()["responsible_ai_report"]


class DecisionService:
    def capacity(self) -> dict:
        return dl.load_decision_diagnostics()["capacity_report"]

    def risk(self) -> dict:
        return dl.load_decision_diagnostics()["risk_report"]

    def recommendations(self) -> list[dict]:
        return dl.load_decision_diagnostics()["prioritized_recommendations"]

    def alerts(self) -> list[dict]:
        return dl.load_decision_diagnostics()["alerts"]

    def policies(self) -> list[dict]:
        return dl.load_decision_diagnostics()["policy_evaluations"]

    def confidence(self) -> dict:
        return dl.load_decision_diagnostics()["confidence_report"]


class SimulationService:
    def list_templates(self) -> list[dict]:
        return si.list_templates()

    def run_template(self, template_name: str) -> dict:
        from src.digital_twin.scenario_library.scenario_library import get_template
        try:
            scenario = get_template(template_name)
        except ValueError as exc:
            raise ServiceError(str(exc)) from exc
        return si.run_scenario(scenario)

    def run_custom(self, scenario_dict: dict) -> dict:
        from src.digital_twin.scenario_builder.scenario_builder import Scenario
        try:
            scenario = Scenario.from_dict(scenario_dict)
            scenario.validate()
        except Exception as exc:
            raise ServiceError(f"Invalid scenario: {exc}") from exc
        return si.run_scenario(scenario)

    def compare(self, template_names: list[str]) -> dict:
        return si.compare_scenarios(template_names)


class ReportService:
    def executive_report(self) -> dict:
        return dl.load_digital_twin_diagnostics()

    def decision_report(self) -> dict:
        return dl.load_decision_diagnostics()

    def forecast_report(self) -> dict:
        return dl.load_benchmark_diagnostics()


class HealthService:
    def check_models_status(self) -> dict:
        statuses = {}
        for name, loader in [
            ("benchmark", dl.load_benchmark_diagnostics), ("explainability", dl.load_explainability_diagnostics),
            ("research", dl.load_research_diagnostics), ("decision", dl.load_decision_diagnostics),
            ("digital_twin", dl.load_digital_twin_diagnostics),
        ]:
            try:
                loader()
                statuses[name] = "available"
            except Exception:
                statuses[name] = "unavailable"
        return statuses
