"""
Data Quality Engine.

Design rationale
-----------------
Quality is expressed as a weighted composite of five dimensions
(completeness, consistency, validity, uniqueness, timeliness) rather than
a single opaque number, so a low overall score is always traceable to a
specific weak dimension. Weights are configurable (`QualityConfig`) so
different deployments (e.g., a facility where timeliness matters more
than others) can tune emphasis without code changes.

"Accuracy" is intentionally excluded from the composite score by default:
true accuracy requires an external ground truth to compare against, which
this module does not assume it has. Where ground truth is available
downstream (e.g., comparing forecasts to actuals), that is scored
separately by the ML monitoring layer, not retrofitted here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

from src.utils.config import QualityConfig, SchemaConfig
from src.utils.logging_config import StageTimer, get_logger
from src.validation.validation import ValidationReport

logger = get_logger(__name__)


@dataclass
class QualityReport:
    overall_score: float
    subscores: dict[str, float]
    warnings: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "overall_score": round(self.overall_score, 4),
            "subscores": {k: round(v, 4) for k, v in self.subscores.items()},
            "warnings": self.warnings,
            "recommendations": self.recommendations,
        }

    def to_markdown(self) -> str:
        lines = [
            "# Data Quality Report",
            "",
            f"**Overall Data Quality Score: {self.overall_score:.1%}**",
            "",
            "## Subscores",
            "",
        ]
        for dim, score in self.subscores.items():
            lines.append(f"- {dim.capitalize()}: {score:.1%}")
        lines += ["", "## Warnings", ""]
        lines += [f"- {w}" for w in self.warnings] if self.warnings else ["None."]
        lines += ["", "## Recommendations", ""]
        lines += [f"- {r}" for r in self.recommendations] if self.recommendations else ["None."]
        return "\n".join(lines)


class DataQualityEngine:
    """
    Computes a composite Data Quality Score from a DataFrame plus its
    already-computed ValidationReport, across five weighted dimensions.
    """

    def __init__(self, schema_config: SchemaConfig, quality_config: QualityConfig):
        self.schema_config = schema_config
        self.config = quality_config

    def score(self, df: pd.DataFrame, validation_report: ValidationReport) -> QualityReport:
        with StageTimer(logger, "quality_scoring") as timer:
            completeness = self._completeness(df)
            consistency = self._consistency(validation_report)
            validity = self._validity(validation_report)
            uniqueness = self._uniqueness(df)
            timeliness = self._timeliness(df)

            subscores = {
                "completeness": completeness,
                "consistency": consistency,
                "validity": validity,
                "uniqueness": uniqueness,
                "timeliness": timeliness,
            }

            weights = {
                "completeness": self.config.completeness_weight,
                "consistency": self.config.consistency_weight,
                "validity": self.config.validity_weight,
                "uniqueness": self.config.uniqueness_weight,
                "timeliness": self.config.timeliness_weight,
            }
            total_weight = sum(weights.values()) or 1.0
            overall = sum(subscores[d] * weights[d] for d in subscores) / total_weight

            warnings, recommendations = self._warnings_and_recommendations(subscores, overall)

            report = QualityReport(
                overall_score=overall,
                subscores=subscores,
                warnings=warnings,
                recommendations=recommendations,
            )
            timer.rows_processed = len(df)

            if overall < self.config.min_acceptable_score:
                logger.warning(
                    f"Data quality score {overall:.2%} below minimum acceptable "
                    f"{self.config.min_acceptable_score:.2%}",
                    extra={"stage": "quality_scoring"},
                )

            return report

    # ------------------------------------------------------------------
    # Dimensions
    # ------------------------------------------------------------------

    def _completeness(self, df: pd.DataFrame) -> float:
        """1 - average null fraction across all columns."""
        if df.empty:
            return 0.0
        return float(1.0 - df.isna().mean().mean())

    def _consistency(self, report: ValidationReport) -> float:
        """
        Penalizes warning-level structural issues (chronological order,
        time gaps, unexpected categorical cardinality) — these reflect
        internal consistency of the dataset rather than outright invalid
        values (that's `validity`, below).
        """
        consistency_rules = {"chronological_order", "time_gaps", "unexpected_categoricals"}
        n_triggered = sum(1 for i in report.issues if i.rule in consistency_rules)
        return max(0.0, 1.0 - 0.2 * n_triggered)

    def _validity(self, report: ValidationReport) -> float:
        """Penalizes error-level rule violations (invalid dates, negative counts, out-of-bounds, type mismatches)."""
        validity_rules = {"invalid_dates", "negative_counts", "out_of_bounds", "column_type_mismatch", "missing_values"}
        n_errors = sum(
            1 for i in report.issues if i.rule in validity_rules and i.severity.value == "error"
        )
        return max(0.0, 1.0 - 0.15 * n_errors)

    def _uniqueness(self, df: pd.DataFrame) -> float:
        if df.empty:
            return 0.0
        dup_fraction = df.duplicated().mean()
        return float(1.0 - dup_fraction)

    def _timeliness(self, df: pd.DataFrame) -> float:
        """
        Approximated as the fraction of the expected daily date range that
        is actually present — a dataset with large gaps relative to its
        own span is less "timely"/complete as a time series, independent
        of whether individual values are missing.
        """
        date_col = self.schema_config.date_column
        if date_col not in df.columns:
            return 1.0
        parsed = pd.to_datetime(df[date_col], errors="coerce").dropna()
        if len(parsed) < 2:
            return 1.0
        expected_range = pd.date_range(parsed.min(), parsed.max(), freq="D")
        if len(expected_range) == 0:
            return 1.0
        coverage = len(parsed.unique()) / len(expected_range)
        return float(min(1.0, coverage))

    def _warnings_and_recommendations(
        self, subscores: dict[str, float], overall: float
    ) -> tuple[list[str], list[str]]:
        warnings: list[str] = []
        recommendations: list[str] = []

        if subscores["completeness"] < 0.9:
            warnings.append("Completeness below 90% — meaningful nulls present in the dataset")
            recommendations.append(
                "Review missing-value strategy in preprocessing; confirm nulls are not "
                "structurally missing before imputing"
            )
        if subscores["consistency"] < 0.9:
            warnings.append("Consistency issues detected (ordering, gaps, or categorical cardinality)")
            recommendations.append("Investigate chronological ordering and time-gap warnings before modeling")
        if subscores["validity"] < 0.9:
            warnings.append("Validity issues detected (invalid dates, negative counts, or type mismatches)")
            recommendations.append("Resolve validation errors at the source system before ingestion, if possible")
        if subscores["uniqueness"] < 0.95:
            warnings.append("Duplicate rows detected")
            recommendations.append("Confirm duplicate-handling strategy matches business expectations")
        if subscores["timeliness"] < 0.9:
            warnings.append("Notable date coverage gaps relative to the dataset's own time span")
            recommendations.append("Confirm whether missing dates reflect facility closures or reporting gaps")
        if overall < self.config.min_acceptable_score:
            recommendations.append(
                f"Overall score {overall:.1%} is below the configured minimum "
                f"({self.config.min_acceptable_score:.1%}) — do not promote this dataset "
                f"version for model training without review"
            )
        return warnings, recommendations
