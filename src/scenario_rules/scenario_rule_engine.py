"""
Scenario Rule Engine (Module 7).

Design rationale
-----------------
Every scenario is a named, independently configurable rule with an
explicit trigger condition — implemented as small `ScenarioRule` records
with a Python callable predicate rather than a hardcoded if/elif chain,
so a new scenario is a new entry in `_default_rules()` (or a YAML-driven
override, per "every rule must be configurable"), never a code change to
a monolithic branch of logic. Each rule receives the same `ScenarioContext`
snapshot (forecasts, capacity, risk, calendar info) so every rule reasons
over identical, consistent inputs.

Multiple scenarios can trigger simultaneously (e.g., "admissions increase"
and "holiday period" in the same week) — this is intentional: operational
reality often layers several conditions at once, and the Recommendation
Engine (Module 5) is what synthesizes triggered scenarios into a coherent
action, not this module.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from src.decision_engine.forecast_generator import MetricForecast
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ScenarioContext:
    admissions_forecast: MetricForecast
    discharges_forecast: MetricForecast
    capacity_status: str
    capacity_buffer_pct: float
    resource_max_shortfall_ratio: float
    holiday_dates: set[str]


@dataclass
class TriggeredScenario:
    scenario_name: str
    description: str
    evidence: dict

    def to_dict(self) -> dict:
        return {"scenario_name": self.scenario_name, "description": self.description, "evidence": self.evidence}


@dataclass
class ScenarioRule:
    name: str
    description_template: str
    predicate: Callable[[ScenarioContext], tuple[bool, dict]]


class ScenarioRuleEngine:
    """Evaluates a configurable set of named operational scenarios against the current forecast context."""

    def __init__(self, rules: list[ScenarioRule] | None = None):
        self.rules = rules if rules is not None else self._default_rules()

    def evaluate(self, context: ScenarioContext) -> list[TriggeredScenario]:
        with StageTimer(logger, "scenario_rule_engine") as timer:
            triggered = []
            for rule in self.rules:
                is_triggered, evidence = rule.predicate(context)
                if is_triggered:
                    triggered.append(
                        TriggeredScenario(scenario_name=rule.name, description=rule.description_template.format(**evidence), evidence=evidence)
                    )
            timer.rows_processed = len(triggered)
            return triggered

    def _default_rules(self) -> list[ScenarioRule]:
        def admissions_increase(ctx: ScenarioContext) -> tuple[bool, dict]:
            change = (ctx.admissions_forecast.point_forecast[-1] - ctx.admissions_forecast.historical_mean) / (ctx.admissions_forecast.historical_mean + 1e-6)
            return change > 0.15, {"relative_change": round(change, 4)}

        def admissions_decrease(ctx: ScenarioContext) -> tuple[bool, dict]:
            change = (ctx.admissions_forecast.point_forecast[-1] - ctx.admissions_forecast.historical_mean) / (ctx.admissions_forecast.historical_mean + 1e-6)
            return change < -0.15, {"relative_change": round(change, 4)}

        def discharge_delays(ctx: ScenarioContext) -> tuple[bool, dict]:
            change = (ctx.discharges_forecast.point_forecast[0] - ctx.discharges_forecast.historical_mean) / (ctx.discharges_forecast.historical_mean + 1e-6)
            return change < -0.15, {"relative_change": round(change, 4)}

        def resource_shortage(ctx: ScenarioContext) -> tuple[bool, dict]:
            return ctx.resource_max_shortfall_ratio > 0.10, {"max_shortfall_ratio": round(ctx.resource_max_shortfall_ratio, 4)}

        def unexpected_surge(ctx: ScenarioContext) -> tuple[bool, dict]:
            peak = max(ctx.admissions_forecast.point_forecast)
            change = (peak - ctx.admissions_forecast.historical_mean) / (ctx.admissions_forecast.historical_mean + 1e-6)
            return change > 0.30, {"peak_relative_change": round(change, 4)}

        def reduced_capacity(ctx: ScenarioContext) -> tuple[bool, dict]:
            return ctx.capacity_buffer_pct < 0.10, {"capacity_buffer_pct": round(ctx.capacity_buffer_pct, 4)}

        def holiday_period(ctx: ScenarioContext) -> tuple[bool, dict]:
            overlap = set(ctx.admissions_forecast.dates) & ctx.holiday_dates
            return bool(overlap), {"holiday_dates_in_window": sorted(overlap)}

        return [
            ScenarioRule("admissions_increase", "Admissions are trending {relative_change:+.1%} above historical average.", admissions_increase),
            ScenarioRule("admissions_decrease", "Admissions are trending {relative_change:+.1%} below historical average.", admissions_decrease),
            ScenarioRule("discharge_delays", "Discharges are trending {relative_change:+.1%} below historical average, suggesting delays.", discharge_delays),
            ScenarioRule("resource_shortage", "Projected resource shortfall of {max_shortfall_ratio:+.1%} detected.", resource_shortage),
            ScenarioRule("unexpected_surge", "Forecast peak admissions are {peak_relative_change:+.1%} above historical average — a significant surge.", unexpected_surge),
            ScenarioRule("reduced_capacity", "Capacity buffer has fallen to {capacity_buffer_pct:.1%}.", reduced_capacity),
            ScenarioRule("holiday_period", "Forecast window overlaps configured holiday date(s): {holiday_dates_in_window}.", holiday_period),
        ]
