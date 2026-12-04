"""
Distribution Lab (Module 9).

Design rationale
-----------------
Skewness, kurtosis, and a formal normality test (Shapiro-Wilk for small
samples, D'Agostino-Pearson for larger ones — Shapiro-Wilk's power
degrades and its assumptions get less reliable well past a few thousand
points, so this lab switches tests based on sample size rather than
applying one blindly) tell us whether count-style operational data
actually behaves close to Gaussian, which several downstream modeling
choices implicitly assume (e.g., ordinary least squares residual
assumptions, some prediction-interval constructions). Distribution shift
is tested by comparing the first half of the series against the second
half (Kolmogorov-Smirnov two-sample test) — a simple, transparent way to
flag "does this metric behave like a different distribution now than it
used to," distinct from a change point in the *mean* (Module 6), since a
distribution can shift in spread/shape without a clear mean-level break.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import stats

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class DistributionDiagnostics:
    column: str
    skewness: float
    kurtosis: float
    normality_test_name: str
    normality_p_value: float
    is_approximately_normal: bool
    outlier_count_iqr: int
    outlier_percentage: float
    distribution_shift_detected: bool
    shift_p_value: float
    interpretation: str

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "skewness": round(self.skewness, 4),
            "kurtosis": round(self.kurtosis, 4),
            "normality_test_name": self.normality_test_name,
            "normality_p_value": round(self.normality_p_value, 5),
            "is_approximately_normal": self.is_approximately_normal,
            "outlier_count_iqr": self.outlier_count_iqr,
            "outlier_percentage": round(self.outlier_percentage, 4),
            "distribution_shift_detected": self.distribution_shift_detected,
            "shift_p_value": round(self.shift_p_value, 5),
            "interpretation": self.interpretation,
        }

    def to_markdown(self) -> str:
        return "\n".join([
            f"### `{self.column}`",
            "",
            f"- **Skewness:** {self.skewness:.3f} | **Kurtosis:** {self.kurtosis:.3f}",
            f"- **Normality ({self.normality_test_name}):** p={self.normality_p_value:.4f} -> "
            f"{'approximately normal' if self.is_approximately_normal else 'not normal'}",
            f"- **Outliers (IQR method):** {self.outlier_count_iqr} ({self.outlier_percentage:.1%})",
            f"- **Distribution shift (first half vs. second half, KS test):** p={self.shift_p_value:.4f} -> "
            f"{'shift detected' if self.distribution_shift_detected else 'no shift detected'}",
            f"- **Interpretation:** {self.interpretation}",
            "",
        ])


class DistributionLab:
    """Studies the marginal distribution of target columns: shape, normality, outliers, and shift over time."""

    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha

    def analyze(self, df: pd.DataFrame, target_columns: list[str]) -> dict[str, DistributionDiagnostics]:
        with StageTimer(logger, "distribution_lab") as timer:
            results = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"distribution_lab: column '{col}' not present, skipping", extra={"stage": "distribution_lab"})
                    continue
                series = df[col].dropna()
                if len(series) < 8:
                    logger.warning(f"distribution_lab: '{col}' too short for distribution diagnostics", extra={"stage": "distribution_lab"})
                    continue
                results[col] = self._analyze_series(col, series)
            timer.rows_processed = len(df)
            return results

    def _analyze_series(self, col: str, series: pd.Series) -> DistributionDiagnostics:
        skewness = float(series.skew())
        kurtosis = float(series.kurtosis())

        test_name, p_value = self._normality_test(series)
        is_normal = p_value > self.alpha

        q1, q3 = series.quantile(0.25), series.quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        outlier_mask = (series < lower) | (series > upper)
        outlier_count = int(outlier_mask.sum())
        outlier_pct = outlier_count / len(series)

        shift_detected, shift_p = self._distribution_shift(series)

        interpretation = self._interpret(skewness, kurtosis, is_normal, outlier_pct, shift_detected)

        return DistributionDiagnostics(
            column=col, skewness=skewness, kurtosis=kurtosis,
            normality_test_name=test_name, normality_p_value=p_value, is_approximately_normal=is_normal,
            outlier_count_iqr=outlier_count, outlier_percentage=outlier_pct,
            distribution_shift_detected=shift_detected, shift_p_value=shift_p,
            interpretation=interpretation,
        )

    def _normality_test(self, series: pd.Series) -> tuple[str, float]:
        if len(series) <= 5000:
            stat, p_value = stats.shapiro(series)
            return "Shapiro-Wilk", float(p_value)
        stat, p_value = stats.normaltest(series)
        return "D'Agostino-Pearson", float(p_value)

    def _distribution_shift(self, series: pd.Series) -> tuple[bool, float]:
        midpoint = len(series) // 2
        first_half, second_half = series.iloc[:midpoint], series.iloc[midpoint:]
        if len(first_half) < 5 or len(second_half) < 5:
            return False, float("nan")
        stat, p_value = stats.ks_2samp(first_half, second_half)
        return p_value < self.alpha, float(p_value)

    def _interpret(self, skewness: float, kurtosis: float, is_normal: bool, outlier_pct: float, shift_detected: bool) -> str:
        skew_desc = "right-skewed" if skewness > 0.5 else "left-skewed" if skewness < -0.5 else "roughly symmetric"
        tail_desc = "heavy-tailed" if kurtosis > 1 else "light-tailed" if kurtosis < -1 else "moderate-tailed"
        shift_note = (
            " A distribution shift was detected between the first and second half of the series — "
            "treat early-period statistics with caution when used to inform current operations."
            if shift_detected else ""
        )
        outlier_note = f" {outlier_pct:.1%} of observations are IQR outliers." if outlier_pct > 0.02 else ""
        normality_note = (
            "close to normal, supporting models/intervals that assume Gaussian errors"
            if is_normal else
            "not well-approximated by a normal distribution — prefer models/metrics robust to non-normality "
            "(e.g., tree-based models, quantile-based intervals) over methods assuming Gaussian residuals"
        )
        return f"The distribution is {skew_desc} and {tail_desc}; it is {normality_note}.{outlier_note}{shift_note}"
