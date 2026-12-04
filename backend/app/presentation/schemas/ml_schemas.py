from __future__ import annotations
from pydantic import BaseModel, Field


class ForecastRequest(BaseModel):
    metric: str = Field(..., description="One of: admissions, discharges, transfers, occupancy_rate")
    horizon: int = Field(default=7, ge=1, le=90, description="Forecast horizon in days")


class ScenarioRunRequest(BaseModel):
    name: str
    description: str = ""
    admissions_multiplier: float = Field(default=1.0, ge=0)
    discharges_multiplier: float = Field(default=1.0, ge=0)
    occupancy_delta: float = 0.0
    bed_capacity_delta: int = 0
    nurse_delta: float = 0.0
    case_worker_delta: float = 0.0
    support_staff_delta: float = 0.0
    budget_ceiling: float | None = None
    emergency_event: bool = False
    holiday_dates: list[str] = Field(default_factory=list)
    policy_overrides: dict = Field(default_factory=dict)


class ScenarioCompareRequest(BaseModel):
    template_names: list[str] = Field(..., min_length=1, description="Built-in scenario template names to compare against baseline")
