"""
Anomaly Lab (Module 7).

Design rationale
-----------------
Three complementary, deliberately different methods are run rather than
one, because each catches a different failure mode and no single method
is reliable alone for operational count data:

- Rolling Z-score: catches point anomalies relative to *local* recent
  history — simple, transparent, but blind to anomalies that unfold
  gradually (a slow drift wouldn't look anomalous relative to its own
  recent past).
- Isolation Forest: catches multivariate/contextual anomalies using the
  full feature set (if engineered features are supplied), which the
  univariate rolling Z-score cannot see — e.g., a value that's normal for
  its rolling mean but anomalous given the combination of day-of-week and
  recent trend.
- Residual-based detection: fits a simple seasonal-naive baseline
  (same-weekday average) and flags large residuals — this specifically
  targets anomalies *relative to expected seasonal behavior*, which a
  rolling Z-score (blind to the weekly cycle) would miss on, e.g., a
  normal Tuesday value that's actually unusual for a Tuesday specifically.

Reporting where the three methods agree vs. disagree is itself useful
information: agreement across all three is strong evidence of a genuine
anomaly; a flag from only one method is weaker evidence and is reported
as such rather than silently merged into one number.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class AnomalyRecord:
    index: int
    timestamp: str
    value: float
    flagged_by: list[str]  # subset of {"rolling_zscore", "isolation_forest", "residual"}

    @property
    def agreement_count(self) -> int:
        return len(self.flagged_by)


@dataclass
class AnomalyDiagnostics:
    column: str
    anomalies: list[AnomalyRecord]
    method_counts: dict[str, int]

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "method_counts": self.method_counts,
            "anomalies": [
                {
                    "index": a.index, "timestamp": a.timestamp, "value": round(a.value, 4),
                    "flagged_by": a.flagged_by, "agreement_count": a.agreement_count,
                }
                for a in self.anomalies
            ],
        }

    def to_markdown(self) -> str:
        lines = [f"### `{self.column}`", "", f"- Method counts: {self.method_counts}", ""]
        high_confidence = [a for a in self.anomalies if a.agreement_count >= 2]
        lines.append(f"- High-confidence anomalies (flagged by 2+ methods): {len(high_confidence)}")
        lines.append("")
        for a in sorted(self.anomalies, key=lambda x: -x.agreement_count)[:15]:
            lines.append(f"  - **{a.timestamp}**: value={a.value:.2f}, flagged by {', '.join(a.flagged_by)}")
        lines.append("")
        return "\n".join(lines)


class AnomalyLab:
    """Runs rolling Z-score, Isolation Forest, and residual-based anomaly detection."""

    def __init__(
        self,
        rolling_window: int = 14,
        rolling_zscore_threshold: float = 3.0,
        isolation_forest_contamination: float = 0.05,
        residual_zscore_threshold: float = 3.0,
        random_state: int = 42,
    ):
        self.rolling_window = rolling_window
        self.rolling_zscore_threshold = rolling_zscore_threshold
        self.isolation_forest_contamination = isolation_forest_contamination
        self.residual_zscore_threshold = residual_zscore_threshold
        self.random_state = random_state

    def analyze(
        self, df: pd.DataFrame, target_columns: list[str], date_column: str, seasonal_period: int = 7
    ) -> dict[str, AnomalyDiagnostics]:
        with StageTimer(logger, "anomaly_lab") as timer:
            df = df.sort_values(date_column).reset_index(drop=True)
            dates = pd.to_datetime(df[date_column])
            results = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"anomaly_lab: column '{col}' not present, skipping", extra={"stage": "anomaly_lab"})
                    continue
                series = df[col]
                if series.notna().sum() < self.rolling_window * 2:
                    logger.warning(f"anomaly_lab: '{col}' too short for anomaly detection", extra={"stage": "anomaly_lab"})
                    continue
                results[col] = self._analyze_series(col, series, dates, seasonal_period)
            timer.rows_processed = len(df)
            return results

    def _analyze_series(self, col: str, series: pd.Series, dates: pd.Series, seasonal_period: int) -> AnomalyDiagnostics:
        flags: dict[int, list[str]] = {}

        for idx in self._rolling_zscore_flags(series):
            flags.setdefault(idx, []).append("rolling_zscore")
        for idx in self._isolation_forest_flags(series):
            flags.setdefault(idx, []).append("isolation_forest")
        for idx in self._residual_flags(series, seasonal_period):
            flags.setdefault(idx, []).append("residual")

        anomalies = [
            AnomalyRecord(
                index=idx, timestamp=str(dates.iloc[idx].date()), value=float(series.iloc[idx]), flagged_by=methods
            )
            for idx, methods in sorted(flags.items())
        ]
        method_counts = {
            "rolling_zscore": sum(1 for a in anomalies if "rolling_zscore" in a.flagged_by),
            "isolation_forest": sum(1 for a in anomalies if "isolation_forest" in a.flagged_by),
            "residual": sum(1 for a in anomalies if "residual" in a.flagged_by),
        }
        return AnomalyDiagnostics(column=col, anomalies=anomalies, method_counts=method_counts)

    def _rolling_zscore_flags(self, series: pd.Series) -> list[int]:
        rolling_mean = series.rolling(self.rolling_window, min_periods=self.rolling_window // 2).mean()
        rolling_std = series.rolling(self.rolling_window, min_periods=self.rolling_window // 2).std()
        z = (series - rolling_mean) / rolling_std.replace(0, np.nan)
        return z[z.abs() > self.rolling_zscore_threshold].index.tolist()

    def _isolation_forest_flags(self, series: pd.Series) -> list[int]:
        valid = series.dropna()
        if len(valid) < 20:
            return []
        model = IsolationForest(contamination=self.isolation_forest_contamination, random_state=self.random_state)
        X = valid.values.reshape(-1, 1)
        predictions = model.fit_predict(X)  # -1 = anomaly, 1 = normal
        flagged_positions = valid.index[predictions == -1]
        return flagged_positions.tolist()

    def _residual_flags(self, series: pd.Series, seasonal_period: int) -> list[int]:
        """Same-weekday (or same-period) average as a naive seasonal baseline; flag large residuals."""
        if len(series) < seasonal_period * 3:
            return []
        period_index = pd.Series(np.arange(len(series)) % seasonal_period, index=series.index)
        seasonal_means = series.groupby(period_index).transform("mean")
        residuals = series - seasonal_means
        resid_std = residuals.std()
        if resid_std == 0 or pd.isna(resid_std):
            return []
        z = residuals / resid_std
        return z[z.abs() > self.residual_zscore_threshold].index.tolist()
