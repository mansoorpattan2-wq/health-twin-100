"""Scenario Library (Module 11) - built-in scenario templates. Users can add custom ones via ScenarioBuilder.build()."""
from __future__ import annotations
from src.digital_twin.scenario_builder.scenario_builder import Scenario


def get_builtin_templates() -> list[Scenario]:
    return [
        Scenario(name="holiday", description="Holiday period - reduced elective admissions, slower discharges.",
                 admissions_multiplier=0.85, discharges_multiplier=0.75),
        Scenario(name="festival", description="Local festival - moderate admissions increase from injuries/incidents.",
                 admissions_multiplier=1.15, discharges_multiplier=1.0),
        Scenario(name="flu_season", description="Seasonal flu surge - sustained admissions increase.",
                 admissions_multiplier=1.30, discharges_multiplier=0.95),
        Scenario(name="heat_wave", description="Heat wave - admissions spike from heat-related illness.",
                 admissions_multiplier=1.25, discharges_multiplier=1.0, occupancy_delta=0.03),
        Scenario(name="emergency_surge", description="Sudden emergency surge event.",
                 admissions_multiplier=1.6, discharges_multiplier=0.9, emergency_event=True),
        Scenario(name="pandemic_surge", description="Sustained pandemic-level surge with severe capacity strain.",
                 admissions_multiplier=2.0, discharges_multiplier=0.7, emergency_event=True, occupancy_delta=0.10),
        Scenario(name="resource_expansion", description="Facility expands bed capacity and staffing.",
                 bed_capacity_delta=15, nurse_delta=4.0, case_worker_delta=2.0, support_staff_delta=2.0),
        Scenario(name="budget_reduction", description="Budget cuts reduce available staffing.",
                 nurse_delta=-3.0, case_worker_delta=-1.0, budget_ceiling=8000.0),
        Scenario(name="staff_shortage", description="Unplanned staff shortage (illness, attrition).",
                 nurse_delta=-4.0, support_staff_delta=-2.0),
        Scenario(name="weekend_operations", description="Weekend operations - lower elective admissions and discharges.",
                 admissions_multiplier=0.9, discharges_multiplier=0.8),
    ]


def get_template(name: str) -> Scenario:
    for s in get_builtin_templates():
        if s.name == name:
            return s
    raise ValueError(f"No built-in scenario template named '{name}'")
