"""
Feature Documentation Generator (Engine 10).

Design rationale
-----------------
Documentation is generated from the same `FeatureDefinition` objects that
drive the registry and lineage graph — never hand-written separately —
so it cannot drift out of sync with what the code actually computes.
Two fields per feature (`usage_notes` and `expected_behavior`) are not
present on `FeatureDefinition` itself, since they are properties of a
feature *category* (e.g., "all rolling features are undefined for the
first N rows of a series") rather than of each individual feature
instance; they are templated once per category here and reused across
every feature in that category, rather than repeated ad hoc per feature.
"""

from __future__ import annotations

from pathlib import Path

from src.feature_engineering.base.base_generator import FeatureCategory, FeatureDefinition
from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)

_USAGE_NOTES: dict[FeatureCategory, str] = {
    FeatureCategory.LAG: "Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.",
    FeatureCategory.ROLLING_STATISTIC: "Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.",
    FeatureCategory.EWMA: "Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.",
    FeatureCategory.TREND: "Requires at least a handful of non-null points within the trend window to fit a slope; returns NaN otherwise.",
    FeatureCategory.GROWTH: "Undefined if the denominator (value 8 days prior) is zero or missing — check for NaN/inf before use in ratio-sensitive models.",
    FeatureCategory.ACCELERATION: "Depends on the growth-rate feature; inherits its NaN pattern plus one additional row from differencing.",
    FeatureCategory.MOMENTUM: "In the metric's raw units, not normalized — do not compare momentum values directly across facilities of different scale.",
    FeatureCategory.VOLATILITY: "Undefined or unstable when the rolling mean is near zero (division amplifies noise) — inspect for extreme values.",
    FeatureCategory.RATE_OF_CHANGE: "Expressed as a percentage; same zero-denominator caveat as growth rate applies.",
    FeatureCategory.ROLLING_ZSCORE: "Undefined when rolling std is zero (a locally constant window) — treat resulting NaN/inf as 'no meaningful deviation to measure,' not missing data.",
    FeatureCategory.CUMULATIVE: "Monotonically non-decreasing for non-negative metrics; naturally correlates strongly with time itself, so pair cautiously with a trend feature to avoid redundancy.",
    FeatureCategory.DIFFERENCE: "In raw units; first `period` rows are undefined.",
    FeatureCategory.CALENDAR: "Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.",
    FeatureCategory.CYCLICAL_ENCODING: "Bounded in [-1, 1] by construction; always used as a sin/cos pair together, never individually.",
}

_EXPECTED_BEHAVIOR: dict[FeatureCategory, str] = {
    FeatureCategory.LAG: "Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.",
    FeatureCategory.ROLLING_STATISTIC: "Smoother than the raw series; larger windows should show visibly less day-to-day noise.",
    FeatureCategory.EWMA: "Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.",
    FeatureCategory.TREND: "Near zero during stable periods; consistently signed during sustained rises/falls.",
    FeatureCategory.GROWTH: "Centered near zero for a stable series; consistently positive/negative during sustained growth/decline.",
    FeatureCategory.ACCELERATION: "Near zero most of the time; spikes at genuine inflection points.",
    FeatureCategory.MOMENTUM: "Same sign as the recent trend direction; magnitude scales with the metric's own units.",
    FeatureCategory.VOLATILITY: "Higher during irregular/surge periods, lower during steady operations.",
    FeatureCategory.RATE_OF_CHANGE: "Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.",
    FeatureCategory.ROLLING_ZSCORE: "Centered near zero; |value| > ~2-3 flags an unusual recent observation relative to its own history.",
    FeatureCategory.CUMULATIVE: "Strictly non-decreasing for non-negative metrics; slope mirrors the underlying daily level.",
    FeatureCategory.DIFFERENCE: "Centered near zero for a stable series.",
    FeatureCategory.CALENDAR: "Deterministic given the date; identical across any dataset with the same date range.",
    FeatureCategory.CYCLICAL_ENCODING: "Traces a smooth unit circle across the calendar cycle when sin/cos are plotted against each other.",
}


class FeatureDocumentationGenerator:
    """Generates professional per-feature documentation from registered FeatureDefinitions."""

    def generate(self, definitions: list[FeatureDefinition]) -> str:
        lines = ["# Feature Documentation", ""]
        by_category: dict[str, list[FeatureDefinition]] = {}
        for d in definitions:
            by_category.setdefault(d.category.value, []).append(d)

        for category_value, defs in sorted(by_category.items()):
            category = FeatureCategory(category_value)
            lines.append(f"## {category_value.replace('_', ' ').title()}")
            lines.append("")
            for d in sorted(defs, key=lambda x: x.name):
                lines.append(f"### `{d.name}`")
                lines.append("")
                lines.append(f"**Purpose:** {d.description}")
                lines.append("")
                lines.append(f"**Business Interpretation:** {d.business_meaning}")
                lines.append("")
                lines.append(f"**Mathematical Formula:** `{d.formula}`")
                lines.append("")
                lines.append(f"**Dependencies:** {', '.join(d.dependencies) or 'none'}")
                lines.append("")
                lines.append(f"**Usage Notes:** {_USAGE_NOTES.get(category, 'No category-specific notes recorded.')}")
                lines.append("")
                lines.append(f"**Forecast Horizon Suitability:** {', '.join(d.forecast_horizon_relevance)}")
                lines.append("")
                lines.append(f"**Expected Behaviour:** {_EXPECTED_BEHAVIOR.get(category, 'Not documented for this category.')}")
                lines.append("")
        return "\n".join(lines)

    def save(self, definitions: list[FeatureDefinition], path: str | Path) -> Path:
        path = Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(self.generate(definitions), encoding="utf-8")
        except OSError as exc:
            raise HealthTwinError(f"Failed to write feature documentation to {path}: {exc}") from exc
        return path
