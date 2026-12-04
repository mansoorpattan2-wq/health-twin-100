"""
Feature Validation Engine (Engine 5).

Design rationale
-----------------
Feature validation is a distinct concern from raw-data validation
(Phase 1): raw data validation asks "is the source data trustworthy?";
feature validation asks "are the *engineered* columns themselves usable
by a model?" A feature can be computed successfully from perfectly clean
raw data and still be useless (constant, near-duplicate of another
feature, mostly missing at the start of the series due to lag/rolling
windows) — this engine catches that class of problem specifically.

The data-leakage check is the most safety-critical rule here: it looks
for suspiciously high correlation between an engineered feature and the
*current-day* target, which is exactly the signature of a rolling/lag
computation that accidentally included today's value. Every generator in
this platform is written to shift before computing (see generator
docstrings), so a healthy pipeline should trigger this rule rarely if
ever — its purpose is to catch a future regression, not routine operation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import numpy as np
import pandas as pd

from src.feature_engineering.fe_config import ValidationThresholds
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


class FeatureIssueSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


@dataclass
class FeatureIssue:
    rule: str
    severity: FeatureIssueSeverity
    feature: str
    message: str


@dataclass
class FeatureValidationReport:
    total_features: int
    issues: list[FeatureIssue] = field(default_factory=list)

    @property
    def error_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == FeatureIssueSeverity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for i in self.issues if i.severity == FeatureIssueSeverity.WARNING)

    def to_markdown(self) -> str:
        lines = [
            "# Feature Validation Report",
            "",
            f"- Total features checked: {self.total_features}",
            f"- Errors: {self.error_count}",
            f"- Warnings: {self.warning_count}",
            "",
            "## Issues",
            "",
        ]
        if not self.issues:
            lines.append("No issues detected.")
        for issue in self.issues:
            lines.append(f"- **[{issue.severity.value.upper()}] {issue.rule}** (`{issue.feature}`) — {issue.message}")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {
            "total_features": self.total_features,
            "error_count": self.error_count,
            "warning_count": self.warning_count,
            "issues": [
                {"rule": i.rule, "severity": i.severity.value, "feature": i.feature, "message": i.message}
                for i in self.issues
            ],
        }


class FeatureValidator:
    """Validates a feature-engineered DataFrame's engineered columns against configurable thresholds."""

    def __init__(self, thresholds: ValidationThresholds):
        self.thresholds = thresholds

    def validate(
        self,
        df: pd.DataFrame,
        feature_columns: list[str],
        target_columns: list[str] | None = None,
    ) -> FeatureValidationReport:
        with StageTimer(logger, "feature_validation") as timer:
            issues: list[FeatureIssue] = []
            issues += self._check_missing(df, feature_columns)
            issues += self._check_infinite(df, feature_columns)
            issues += self._check_constant(df, feature_columns)
            issues += self._check_near_constant(df, feature_columns)
            issues += self._check_duplicate_features(df, feature_columns)
            issues += self._check_correlation_threshold(df, feature_columns)
            issues += self._check_variance_threshold(df, feature_columns)
            if target_columns:
                issues += self._check_leakage_risk(df, feature_columns, target_columns)

            report = FeatureValidationReport(total_features=len(feature_columns), issues=issues)
            timer.rows_processed = len(df)
            for issue in issues:
                log_fn = logger.error if issue.severity == FeatureIssueSeverity.ERROR else logger.warning
                log_fn(f"feature validation: {issue.rule} on {issue.feature}", extra={"stage": "feature_validation"})
            return report

    # ------------------------------------------------------------------

    def _check_missing(self, df: pd.DataFrame, cols: list[str]) -> list[FeatureIssue]:
        issues = []
        for col in cols:
            pct = df[col].isna().mean()
            if pct > self.thresholds.max_missing_percentage:
                issues.append(
                    FeatureIssue(
                        "missing_values", FeatureIssueSeverity.WARNING, col,
                        f"{pct:.1%} missing, exceeds {self.thresholds.max_missing_percentage:.1%} threshold "
                        f"(expected for early rows given lag/rolling windows — verify it doesn't extend beyond warm-up)",
                    )
                )
        return issues

    def _check_infinite(self, df: pd.DataFrame, cols: list[str]) -> list[FeatureIssue]:
        issues = []
        for col in cols:
            if not pd.api.types.is_numeric_dtype(df[col]):
                continue
            n_inf = int(np.isinf(df[col]).sum())
            if n_inf > 0:
                issues.append(
                    FeatureIssue(
                        "infinite_values", FeatureIssueSeverity.ERROR, col,
                        f"{n_inf} infinite value(s) found — likely a division by zero in a ratio/growth-rate feature",
                    )
                )
        return issues

    def _check_constant(self, df: pd.DataFrame, cols: list[str]) -> list[FeatureIssue]:
        issues = []
        for col in cols:
            if df[col].nunique(dropna=True) <= 1:
                issues.append(
                    FeatureIssue(
                        "constant_feature", FeatureIssueSeverity.WARNING, col,
                        "Feature has a single unique value — carries no information for a model",
                    )
                )
        return issues

    def _check_near_constant(self, df: pd.DataFrame, cols: list[str]) -> list[FeatureIssue]:
        issues = []
        for col in cols:
            if not pd.api.types.is_numeric_dtype(df[col]):
                continue
            variance = df[col].var()
            if pd.notna(variance) and 0 < variance < self.thresholds.near_constant_variance_threshold:
                issues.append(
                    FeatureIssue(
                        "near_constant_feature", FeatureIssueSeverity.WARNING, col,
                        f"Variance {variance:.2e} is below the near-constant threshold "
                        f"({self.thresholds.near_constant_variance_threshold:.2e})",
                    )
                )
        return issues

    def _check_duplicate_features(self, df: pd.DataFrame, cols: list[str]) -> list[FeatureIssue]:
        issues = []
        numeric_cols = [c for c in cols if pd.api.types.is_numeric_dtype(df[c])]
        seen: dict[tuple, str] = {}
        for col in numeric_cols:
            fingerprint = tuple(df[col].fillna(np.nan).round(6).tolist())
            if fingerprint in seen:
                issues.append(
                    FeatureIssue(
                        "duplicate_feature", FeatureIssueSeverity.WARNING, col,
                        f"Identical values to already-registered feature '{seen[fingerprint]}' — redundant",
                    )
                )
            else:
                seen[fingerprint] = col
        return issues

    def _check_correlation_threshold(self, df: pd.DataFrame, cols: list[str]) -> list[FeatureIssue]:
        numeric_cols = [c for c in cols if pd.api.types.is_numeric_dtype(df[c])]
        if len(numeric_cols) < 2:
            return []
        issues = []
        corr = df[numeric_cols].corr(numeric_only=True).abs()
        reported: set[frozenset] = set()
        for col_a in numeric_cols:
            for col_b in numeric_cols:
                if col_a == col_b:
                    continue
                pair = frozenset({col_a, col_b})
                if pair in reported:
                    continue
                value = corr.loc[col_a, col_b]
                if pd.notna(value) and value >= self.thresholds.correlation_threshold:
                    issues.append(
                        FeatureIssue(
                            "high_correlation", FeatureIssueSeverity.INFO, col_a,
                            f"Correlation {value:.3f} with '{col_b}' exceeds threshold "
                            f"{self.thresholds.correlation_threshold:.2f} — candidate for redundancy removal",
                        )
                    )
                    reported.add(pair)
        return issues

    def _check_variance_threshold(self, df: pd.DataFrame, cols: list[str]) -> list[FeatureIssue]:
        issues = []
        for col in cols:
            if not pd.api.types.is_numeric_dtype(df[col]):
                continue
            variance = df[col].var()
            if pd.notna(variance) and variance < self.thresholds.variance_threshold:
                issues.append(
                    FeatureIssue(
                        "variance_threshold", FeatureIssueSeverity.INFO, col,
                        f"Variance {variance:.2e} is below the configured minimum "
                        f"({self.thresholds.variance_threshold:.2e}) — a candidate for removal by the selector",
                    )
                )
        return issues

    def _check_leakage_risk(
        self, df: pd.DataFrame, feature_cols: list[str], target_cols: list[str]
    ) -> list[FeatureIssue]:
        issues = []
        for target in target_cols:
            if target not in df.columns or not pd.api.types.is_numeric_dtype(df[target]):
                continue
            for col in feature_cols:
                if not pd.api.types.is_numeric_dtype(df[col]):
                    continue
                corr = df[[col, target]].corr(numeric_only=True).iloc[0, 1]
                if pd.notna(corr) and abs(corr) > 0.995:
                    issues.append(
                        FeatureIssue(
                            "data_leakage_risk", FeatureIssueSeverity.ERROR, col,
                            f"Correlation {corr:.4f} with current-day target '{target}' is suspiciously "
                            f"high — verify this feature is shifted and does not include same-day information",
                        )
                    )
        return issues
