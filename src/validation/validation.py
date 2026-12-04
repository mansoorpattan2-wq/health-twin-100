"""
Data Validation Layer.

Design rationale
-----------------
Validation NEVER mutates the data — it only observes and reports. Fixing
issues (imputation, deduplication, outlier handling) is explicitly the
preprocessing module's job (Section: Preprocessing). Keeping these
concerns separate means the validation report always reflects the true
condition of the raw input, which is essential for the Data Quality Engine
and for audit purposes — a report that "fixes as it goes" cannot be
trusted as a record of what the source data actually looked like.

Each rule is implemented as an independent method returning a list of
`ValidationIssue` objects, so new rules can be added without touching
existing ones, and any individual rule can be unit-tested in isolation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import pandas as pd

from src.utils.config import SchemaConfig, ValidationConfig
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class ValidationIssue:
    rule: str
    severity: Severity
    message: str
    affected_rows: int = 0
    affected_columns: list[str] = field(default_factory=list)


@dataclass
class ValidationReport:
    total_rows: int
    total_columns: int
    issues: list[ValidationIssue] = field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return any(i.severity == Severity.ERROR for i in self.issues)

    @property
    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == Severity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == Severity.WARNING)

    def to_markdown(self) -> str:
        lines = [
            "# Data Validation Report",
            "",
            f"- Total rows: {self.total_rows}",
            f"- Total columns: {self.total_columns}",
            f"- Errors: {self.error_count}",
            f"- Warnings: {self.warning_count}",
            "",
            "## Issues",
            "",
        ]
        if not self.issues:
            lines.append("No issues detected.")
        for issue in self.issues:
            lines.append(
                f"- **[{issue.severity.value.upper()}] {issue.rule}** — {issue.message} "
                f"(affected rows: {issue.affected_rows}"
                + (f", columns: {issue.affected_columns}" if issue.affected_columns else "")
                + ")"
            )
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "total_rows": self.total_rows,
            "total_columns": self.total_columns,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "issues": [
                {
                    "rule": i.rule,
                    "severity": i.severity.value,
                    "message": i.message,
                    "affected_rows": i.affected_rows,
                    "affected_columns": i.affected_columns,
                }
                for i in self.issues
            ],
        }


class DataValidator:
    """
    Runs a configurable suite of validation rules against a raw DataFrame
    and returns a `ValidationReport`. Never mutates the input DataFrame.
    """

    def __init__(self, schema_config: SchemaConfig, validation_config: ValidationConfig):
        self.schema_config = schema_config
        self.validation_config = validation_config

    def validate(self, df: pd.DataFrame) -> ValidationReport:
        with StageTimer(logger, "validation") as timer:
            issues: list[ValidationIssue] = []
            issues += self._check_missing_values(df)
            issues += self._check_duplicate_rows(df)
            issues += self._check_invalid_dates(df)
            issues += self._check_negative_counts(df)
            issues += self._check_rate_bounds(df)
            issues += self._check_unexpected_categoricals(df)
            issues += self._check_column_types(df)
            issues += self._check_chronological_order(df)
            issues += self._check_time_gaps(df)

            report = ValidationReport(
                total_rows=len(df), total_columns=len(df.columns), issues=issues
            )
            timer.rows_processed = len(df)

            for issue in issues:
                log_fn = logger.error if issue.severity == Severity.ERROR else logger.warning
                log_fn(
                    f"validation rule triggered: {issue.rule} — {issue.message}",
                    extra={"stage": "validation", "rule": issue.rule},
                )

            return report

    # ------------------------------------------------------------------
    # Individual rules
    # ------------------------------------------------------------------

    def _check_missing_values(self, df: pd.DataFrame) -> list[ValidationIssue]:
        issues = []
        for col in df.columns:
            null_pct = df[col].isna().mean()
            if null_pct > self.validation_config.max_null_percentage:
                issues.append(
                    ValidationIssue(
                        rule="missing_values",
                        severity=Severity.ERROR,
                        message=(
                            f"Column '{col}' has {null_pct:.1%} nulls, exceeding the "
                            f"{self.validation_config.max_null_percentage:.1%} threshold"
                        ),
                        affected_rows=int(df[col].isna().sum()),
                        affected_columns=[col],
                    )
                )
            elif null_pct > 0:
                issues.append(
                    ValidationIssue(
                        rule="missing_values",
                        severity=Severity.WARNING,
                        message=f"Column '{col}' has {null_pct:.1%} nulls",
                        affected_rows=int(df[col].isna().sum()),
                        affected_columns=[col],
                    )
                )
        return issues

    def _check_duplicate_rows(self, df: pd.DataFrame) -> list[ValidationIssue]:
        subset = self.validation_config.duplicate_check_columns or None
        n_dupes = int(df.duplicated(subset=subset).sum())
        if n_dupes == 0:
            return []
        return [
            ValidationIssue(
                rule="duplicate_rows",
                severity=Severity.WARNING,
                message=f"{n_dupes} duplicate row(s) found"
                + (f" based on columns {subset}" if subset else ""),
                affected_rows=n_dupes,
            )
        ]

    def _check_invalid_dates(self, df: pd.DataFrame) -> list[ValidationIssue]:
        date_col = self.schema_config.date_column
        if date_col not in df.columns:
            return []
        parsed = pd.to_datetime(df[date_col], errors="coerce")
        n_invalid = int(parsed.isna().sum() - df[date_col].isna().sum())
        if n_invalid <= 0:
            return []
        return [
            ValidationIssue(
                rule="invalid_dates",
                severity=Severity.ERROR,
                message=f"{n_invalid} value(s) in '{date_col}' could not be parsed as dates",
                affected_rows=n_invalid,
                affected_columns=[date_col],
            )
        ]

    def _check_negative_counts(self, df: pd.DataFrame) -> list[ValidationIssue]:
        if self.validation_config.allow_negative_counts:
            return []
        issues = []
        for col in self.schema_config.target_columns:
            if col not in df.columns:
                continue
            numeric = pd.to_numeric(df[col], errors="coerce")
            n_negative = int((numeric < 0).sum())
            if n_negative > 0:
                issues.append(
                    ValidationIssue(
                        rule="negative_counts",
                        severity=Severity.ERROR,
                        message=f"Column '{col}' contains {n_negative} negative value(s), "
                        f"which is invalid for an operational count metric",
                        affected_rows=n_negative,
                        affected_columns=[col],
                    )
                )
        return issues

    def _check_rate_bounds(self, df: pd.DataFrame) -> list[ValidationIssue]:
        issues = []
        for col, bounds in self.validation_config.rate_bounds.items():
            if col not in df.columns or len(bounds) != 2:
                continue
            low, high = bounds
            numeric = pd.to_numeric(df[col], errors="coerce")
            mask = (numeric < low) | (numeric > high)
            n_bad = int(mask.sum())
            if n_bad > 0:
                issues.append(
                    ValidationIssue(
                        rule="out_of_bounds",
                        severity=Severity.ERROR,
                        message=(
                            f"Column '{col}' contains {n_bad} value(s) outside valid bounds "
                            f"[{low}, {high}]"
                        ),
                        affected_rows=n_bad,
                        affected_columns=[col],
                    )
                )
        return issues

    def _check_unexpected_categoricals(self, df: pd.DataFrame) -> list[ValidationIssue]:
        issues = []
        for col in self.schema_config.categorical_columns:
            if col not in df.columns:
                continue
            n_unique = df[col].nunique(dropna=True)
            if n_unique > 50:
                issues.append(
                    ValidationIssue(
                        rule="unexpected_categoricals",
                        severity=Severity.WARNING,
                        message=(
                            f"Column '{col}' flagged as categorical has {n_unique} unique "
                            f"values — unusually high cardinality for a categorical field, "
                            f"verify this is not a misclassified free-text or ID column"
                        ),
                        affected_columns=[col],
                    )
                )
        return issues

    def _check_column_types(self, df: pd.DataFrame) -> list[ValidationIssue]:
        issues = []
        for col in self.schema_config.target_columns:
            if col not in df.columns:
                continue
            non_numeric = pd.to_numeric(df[col], errors="coerce").isna() & df[col].notna()
            n_bad = int(non_numeric.sum())
            if n_bad > 0:
                issues.append(
                    ValidationIssue(
                        rule="column_type_mismatch",
                        severity=Severity.ERROR,
                        message=f"Column '{col}' expected numeric, found {n_bad} non-numeric value(s)",
                        affected_rows=n_bad,
                        affected_columns=[col],
                    )
                )
        return issues

    def _check_chronological_order(self, df: pd.DataFrame) -> list[ValidationIssue]:
        date_col = self.schema_config.date_column
        if date_col not in df.columns:
            return []
        parsed = pd.to_datetime(df[date_col], errors="coerce")
        is_sorted = parsed.is_monotonic_increasing
        if is_sorted:
            return []
        return [
            ValidationIssue(
                rule="chronological_order",
                severity=Severity.WARNING,
                message=f"'{date_col}' is not sorted in strictly increasing order; "
                f"preprocessing will sort before feature engineering",
                affected_columns=[date_col],
            )
        ]

    def _check_time_gaps(self, df: pd.DataFrame) -> list[ValidationIssue]:
        date_col = self.schema_config.date_column
        if date_col not in df.columns:
            return []
        parsed = pd.to_datetime(df[date_col], errors="coerce").dropna().sort_values()
        if len(parsed) < 2:
            return []
        gaps = parsed.diff().dt.days.dropna()
        max_gap = int(gaps.max())
        threshold = self.validation_config.max_allowed_time_gap_days
        if max_gap <= threshold:
            return []
        n_large_gaps = int((gaps > threshold).sum())
        return [
            ValidationIssue(
                rule="time_gaps",
                severity=Severity.WARNING,
                message=(
                    f"{n_large_gaps} gap(s) in '{date_col}' exceed the "
                    f"{threshold}-day threshold (largest gap: {max_gap} days)"
                ),
                affected_rows=n_large_gaps,
                affected_columns=[date_col],
            )
        ]
