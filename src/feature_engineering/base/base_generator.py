"""
Base abstractions for the Feature Intelligence Platform.

Design rationale
-----------------
Every generator (lag, rolling, EWMA, trend/momentum, calendar) implements
the same `BaseFeatureGenerator` interface: it declares the feature
definitions it will produce *before* computing anything (`describe()`),
and computes them against a DataFrame (`generate()`). This split matters:

- The Feature Registry (Engine 1) can populate itself by calling
  `describe()` on every generator without touching any data — a dry-run
  that lets the registry, docs, and lineage graph be built independently
  of whether a dataset is even loaded yet.
- `generate()` returns both the new columns AND the list of
  `FeatureDefinition` objects actually produced (some generators skip a
  feature if a dependency column is absent), so the registry is populated
  from ground truth, not from a static declaration that might drift from
  what the code actually does.

This is the same "declare an interface, keep implementations swappable"
pattern used for the ML engines in Phase 1 / Master Prompt 1 — a new
generator is a new class implementing this interface, never a change to
an existing one (open/closed principle).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum

import pandas as pd


class FeatureCategory(str, Enum):
    LAG = "lag"
    ROLLING_STATISTIC = "rolling_statistic"
    EWMA = "ewma"
    TREND = "trend"
    GROWTH = "growth"
    ACCELERATION = "acceleration"
    MOMENTUM = "momentum"
    VOLATILITY = "volatility"
    RATE_OF_CHANGE = "rate_of_change"
    ROLLING_ZSCORE = "rolling_zscore"
    CUMULATIVE = "cumulative"
    DIFFERENCE = "difference"
    CALENDAR = "calendar"
    CYCLICAL_ENCODING = "cyclical_encoding"


@dataclass
class FeatureDefinition:
    """
    The full metadata contract every feature must satisfy (per the Feature
    Registry requirements). Instantiated once per output column, either by
    a generator's `describe()` (declared, pre-computation) or `generate()`
    (actual, post-computation).
    """

    name: str
    description: str
    formula: str
    business_meaning: str
    category: FeatureCategory
    data_type: str
    dependencies: list[str]
    input_columns: list[str]
    output_column: str
    expected_range: tuple[float | None, float | None] | None
    version: str
    author: str
    forecast_horizon_relevance: list[str]
    tags: list[str]
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def to_dict(self) -> dict:
        d = self.__dict__.copy()
        d["category"] = self.category.value
        d["expected_range"] = list(self.expected_range) if self.expected_range else None
        return d


@dataclass
class GenerationResult:
    """Output of a single generator's `generate()` call."""

    dataframe: pd.DataFrame
    definitions: list[FeatureDefinition]
    warnings: list[str] = field(default_factory=list)


class BaseFeatureGenerator(ABC):
    """
    Abstract interface every feature generator must implement. Subclasses
    own exactly one conceptual family of features (lags, rolling stats,
    calendar features, etc.) so that adding a new family never requires
    touching an existing generator's code.
    """

    #: Human-readable generator name, used in logs, registry, and lineage.
    name: str = "base_generator"
    #: Author string surfaced in every FeatureDefinition this generator produces.
    author: str = "HealthTwin AI Feature Engineering Platform"
    #: Semantic version of this generator's logic — bump when formula/behavior changes.
    version: str = "1.0.0"

    @abstractmethod
    def generate(self, df: pd.DataFrame) -> GenerationResult:
        """Compute this generator's features against `df` and return them with definitions."""
        raise NotImplementedError

    def _missing_input_warning(self, column: str) -> str:
        return (
            f"[{self.name}] input column '{column}' not present in the DataFrame — "
            f"skipping features that depend on it"
        )
