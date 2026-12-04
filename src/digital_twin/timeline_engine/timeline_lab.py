"""Timeline Lab (Module 10) - builds day-by-day comparison series across scenarios for forecast/risk/capacity/confidence, reusing already-computed SimulationResults."""
from __future__ import annotations
from dataclasses import dataclass
from src.digital_twin.simulation_engine.simulation_engine import SimulationResult
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class TimelineComparison:
    dates: list[str]
    admissions_by_scenario: dict[str, list[float]]
    occupancy_by_scenario: dict[str, list[float]]
    risk_by_scenario: dict[str, float]
    confidence_by_scenario: dict[str, float]

    def to_dict(self) -> dict:
        return {
            "dates": self.dates, "admissions_by_scenario": self.admissions_by_scenario,
            "occupancy_by_scenario": self.occupancy_by_scenario, "risk_by_scenario": self.risk_by_scenario,
            "confidence_by_scenario": self.confidence_by_scenario,
        }


class TimelineLab:
    def build(self, results: list[SimulationResult]) -> TimelineComparison:
        if not results:
            raise ValueError("TimelineLab requires at least one simulation result")
        dates = results[0].admissions_forecast.dates
        return TimelineComparison(
            dates=dates,
            admissions_by_scenario={r.scenario.name: r.admissions_forecast.point_forecast for r in results},
            occupancy_by_scenario={r.scenario.name: r.occupancy_forecast.point_forecast for r in results},
            risk_by_scenario={r.scenario.name: r.risk_report.overall_score for r in results},
            confidence_by_scenario={r.scenario.name: r.confidence_report.decision_confidence_score for r in results},
        )
