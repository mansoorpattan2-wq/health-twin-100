"""Uncertainty Engine (Module 9). Separates prediction-interval, scenario-assumption, decision, and
recommendation-margin uncertainty into four distinct numbers rather than one blended score, since each
implies a different response (widen intervals, question assumptions, get human review, or treat a close
ranking as fragile)."""

from __future__ import annotations

from dataclasses import dataclass

from src.digital_twin.configuration.digital_twin_config import UncertaintySettings
from src.digital_twin.recommendation_optimizer.recommendation_optimizer import OptimizationReport
from src.digital_twin.simulation_engine.simulation_engine import SimulationResult
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class UncertaintyReport:
    scenario_name: str
    prediction_interval_uncertainty: float
    scenario_assumption_uncertainty: float
    decision_uncertainty: float
    recommendation_margin: float | None
    narrative: str

    def to_dict(self) -> dict:
        return {
            "scenario_name": self.scenario_name, "prediction_interval_uncertainty": round(self.prediction_interval_uncertainty, 4),
            "scenario_assumption_uncertainty": round(self.scenario_assumption_uncertainty, 4),
            "decision_uncertainty": round(self.decision_uncertainty, 4),
            "recommendation_margin": round(self.recommendation_margin, 4) if self.recommendation_margin is not None else None,
            "narrative": self.narrative,
        }

    def to_markdown(self) -> str:
        lines = [
            f"### Uncertainty — `{self.scenario_name}`", "",
            f"- Prediction interval uncertainty: {self.prediction_interval_uncertainty:.1%}",
            f"- Scenario assumption uncertainty: {self.scenario_assumption_uncertainty:.1%}",
            f"- Decision uncertainty: {self.decision_uncertainty:.1%}",
        ]
        if self.recommendation_margin is not None:
            lines.append(f"- Recommendation margin over runner-up: {self.recommendation_margin:.3f}")
        lines += ["", self.narrative, ""]
        return "\n".join(lines)


class UncertaintyEngine:
    def __init__(self, settings: UncertaintySettings):
        self.settings = settings

    def quantify(self, result: SimulationResult, optimization_report: OptimizationReport | None = None) -> UncertaintyReport:
        with StageTimer(logger, "uncertainty_engine", extra={"scenario": result.scenario.name}):
            avg_point = sum(abs(v) for v in result.admissions_forecast.point_forecast) / len(result.admissions_forecast.point_forecast)
            avg_width = sum(u - l for u, l in zip(result.admissions_forecast.upper_bound, result.admissions_forecast.lower_bound)) / len(result.admissions_forecast.point_forecast)
            prediction_uncertainty = avg_width / (avg_point + 1e-6)

            deviation = abs(result.scenario.admissions_multiplier - 1.0) + abs(result.scenario.discharges_multiplier - 1.0)
            scenario_uncertainty = deviation * self.settings.per_multiplier_uncertainty_gain
            if result.scenario.emergency_event:
                scenario_uncertainty *= self.settings.emergency_event_uncertainty_multiplier

            decision_uncertainty = 1.0 - result.confidence_report.decision_confidence_score / 100

            margin = self._recommendation_margin(result.scenario.name, optimization_report)
            narrative = self._narrative(prediction_uncertainty, scenario_uncertainty, decision_uncertainty, margin)

            return UncertaintyReport(
                scenario_name=result.scenario.name, prediction_interval_uncertainty=prediction_uncertainty,
                scenario_assumption_uncertainty=scenario_uncertainty, decision_uncertainty=decision_uncertainty,
                recommendation_margin=margin, narrative=narrative,
            )

    def _recommendation_margin(self, scenario_name: str, optimization_report: OptimizationReport | None) -> float | None:
        if optimization_report is None or optimization_report.best is None or optimization_report.best.scenario_name != scenario_name:
            return None
        if not optimization_report.runners_up:
            return 1.0
        return optimization_report.best.composite_score - optimization_report.runners_up[0].composite_score

    def _narrative(self, prediction_unc, scenario_unc, decision_unc, margin) -> str:
        dominant = max([("prediction interval", prediction_unc), ("scenario assumptions", scenario_unc), ("decision confidence", decision_unc)], key=lambda kv: kv[1])
        margin_note = (
            f" This scenario is the top-ranked recommendation with a margin of {margin:.3f} over the runner-up — "
            f"{'a robust lead' if margin > 0.1 else 'a narrow lead, worth treating as a close call'}."
            if margin is not None else ""
        )
        return f"The dominant source of uncertainty is {dominant[0]} ({dominant[1]:.1%}).{margin_note}"
