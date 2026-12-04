"""Pydantic request and response validation schemas for Phase 0.5 UAC Decision Intelligence API."""

from __future__ import annotations

import math
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class UACScenarioCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_type: str = Field(
        ...,
        description="One of: transfer_increase, transfer_decrease, discharge_increase, discharge_decrease, combined_transfer_discharge, custom_percentage, custom_absolute",
    )
    name: str = Field(..., min_length=1, max_length=255)
    baseline_target: str = Field(default="hhs_care_population", max_length=128)
    horizon_type: str = Field(default="obs", pattern="^(obs|cal)$")
    horizon_value: int = Field(default=1, ge=1, le=30)
    adjustment_percentage: float | None = Field(default=None)
    absolute_adjustment: float | None = Field(default=None)
    transfer_adjustment_percentage: float | None = Field(default=None)
    transfer_absolute_adjustment: float | None = Field(default=None)
    discharge_adjustment_percentage: float | None = Field(default=None)
    discharge_absolute_adjustment: float | None = Field(default=None)
    duration_obs: int = Field(default=1, ge=1, le=30)
    description: str = Field(default="", max_length=1000)

    @field_validator(
        "adjustment_percentage",
        "absolute_adjustment",
        "transfer_adjustment_percentage",
        "transfer_absolute_adjustment",
        "discharge_adjustment_percentage",
        "discharge_absolute_adjustment",
    )
    @classmethod
    def check_finite_numbers(cls, v: float | None) -> float | None:
        if v is not None and not math.isfinite(v):
            raise ValueError("Adjustment value must be a finite number.")
        return v


class UACScenarioCompareRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    scenario_ids: list[str] | None = Field(
        default=None,
        description="List of persisted scenario_ids to compare against baseline.",
    )
    scenarios: list[UACScenarioCreateRequest] | None = Field(
        default=None,
        description="Inline hypothetical scenario definitions to compute & compare cleanly.",
    )

    @model_validator(mode="after")
    def validate_source(self) -> "UACScenarioCompareRequest":
        if not self.scenario_ids and not self.scenarios:
            raise ValueError("Provide either non-empty 'scenario_ids' or inline 'scenarios'.")
        return self


class UACDecisionSummaryResponse(BaseModel):
    pipeline_version: str
    generated_at_utc: str
    horizon_key: str
    signal_counts_by_severity: dict[str, int]
    total_signals: int
    total_recommendations: int
    targets_overview: dict[str, Any]
    top_recommendations: list[dict[str, Any]]
    domain_guardrails: dict[str, Any]
    non_causal_boundary: str
