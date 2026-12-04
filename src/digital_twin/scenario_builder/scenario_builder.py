"""
Scenario Builder (Module 1).

Design rationale
-----------------
A scenario is expressed as a small set of *transformations* applied to
the baseline forecast and operational assumptions — multipliers on
admissions/discharges, an additive occupancy delta, bed/staff deltas, an
optional budget ceiling, an emergency-event flag, policy threshold
overrides, and holiday dates — rather than a free-form "describe what
happens" text field. This is a deliberate constraint: every field maps
directly to a concrete adjustment the Simulation Engine (Module 2) knows
how to apply, which is what makes "every scenario must be serializable"
and "every change must propagate through the entire system" both
actually true rather than aspirational. A scenario with no engine that
knows how to interpret it cannot be simulated, so the schema *is* the
contract between what a user can ask for and what the twin can compute.

Every field has a neutral default (multiplier=1.0, delta=0) so a
"baseline" scenario is just an empty override set — this is what lets
the Simulation Engine treat the baseline as scenario zero rather than a
structurally different code path (see Module 2's docstring).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from src.utils.exceptions import ScenarioDefinitionError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class Scenario:
    name: str
    description: str = ""
    admissions_multiplier: float = 1.0
    discharges_multiplier: float = 1.0
    occupancy_delta: float = 0.0
    bed_capacity_delta: int = 0
    nurse_delta: float = 0.0
    case_worker_delta: float = 0.0
    support_staff_delta: float = 0.0
    budget_ceiling: float | None = None
    emergency_event: bool = False
    holiday_dates: list[str] = field(default_factory=list)
    policy_overrides: dict = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Scenario":
        known_fields = {f for f in cls.__dataclass_fields__}
        filtered = {k: v for k, v in data.items() if k in known_fields}
        return cls(**filtered)

    def validate(self) -> None:
        if not self.name or not self.name.strip():
            raise ScenarioDefinitionError("Scenario must have a non-empty name")
        if self.admissions_multiplier < 0 or self.discharges_multiplier < 0:
            raise ScenarioDefinitionError(f"Scenario '{self.name}': multipliers cannot be negative")
        if self.budget_ceiling is not None and self.budget_ceiling < 0:
            raise ScenarioDefinitionError(f"Scenario '{self.name}': budget_ceiling cannot be negative")


class ScenarioBuilder:
    """Constructs, validates, and persists/loads Scenario definitions as JSON."""

    def __init__(self, scenarios_dir: str | Path):
        self.scenarios_dir = Path(scenarios_dir)
        self.scenarios_dir.mkdir(parents=True, exist_ok=True)

    def build(self, **kwargs) -> Scenario:
        scenario = Scenario(**kwargs)
        scenario.validate()
        return scenario

    def save(self, scenario: Scenario) -> Path:
        scenario.validate()
        path = self.scenarios_dir / f"{self._slug(scenario.name)}.json"
        try:
            path.write_text(json.dumps(scenario.to_dict(), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise ScenarioDefinitionError(f"Failed to save scenario '{scenario.name}': {exc}") from exc
        return path

    def load(self, name: str) -> Scenario:
        path = self.scenarios_dir / f"{self._slug(name)}.json"
        if not path.exists():
            raise ScenarioDefinitionError(f"Scenario '{name}' not found at {path}")
        data = json.loads(path.read_text(encoding="utf-8"))
        scenario = Scenario.from_dict(data)
        scenario.validate()
        return scenario

    def list_saved(self) -> list[str]:
        return sorted(p.stem for p in self.scenarios_dir.glob("*.json"))

    def _slug(self, name: str) -> str:
        return name.strip().lower().replace(" ", "_")


def baseline_scenario() -> Scenario:
    """The neutral, no-change scenario — every field at its default (identity transformation)."""
    return Scenario(name="baseline", description="No changes applied — current operational trajectory.")
