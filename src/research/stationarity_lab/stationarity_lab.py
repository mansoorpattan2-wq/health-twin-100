"""
Stationarity Lab (Module 4).

Design rationale
-----------------
ADF and KPSS are run together (never just one) because they test
complementary null hypotheses — ADF's null is "unit root present"
(non-stationary), KPSS's null is "series is stationary." Agreement
between the two is a much stronger basis for a transformation
recommendation than either test alone. A rolling-window variance
stability check is added as a third, independent signal: a series can
pass both stationarity tests on its mean while still having
heteroscedastic variance (common in count data, where variance tends to
scale with the level — a Poisson-like relationship), which a Box-Cox or
log transform specifically addresses and ADF/KPSS do not detect.

The recommendation logic is written as an explicit decision tree with a
stated reason for every branch, so a modeler can see *why* a
transformation was suggested, not just *that* one was — this is the
"explain the statistical reasoning" requirement made concrete.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller, kpss

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class StationarityDiagnostics:
    column: str
    adf_statistic: float
    adf_p_value: float
    adf_stationary: bool
    kpss_statistic: float
    kpss_p_value: float
    kpss_stationary: bool
    variance_stability_ratio: float  # ratio of max-to-min rolling variance across the series
    variance_is_stable: bool
    recommended_transformation: str
    reasoning: str

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "adf_statistic": round(self.adf_statistic, 4),
            "adf_p_value": round(self.adf_p_value, 5),
            "adf_stationary": self.adf_stationary,
            "kpss_statistic": round(self.kpss_statistic, 4) if not np.isnan(self.kpss_statistic) else None,
            "kpss_p_value": round(self.kpss_p_value, 5) if not np.isnan(self.kpss_p_value) else None,
            "kpss_stationary": self.kpss_stationary,
            "variance_stability_ratio": round(self.variance_stability_ratio, 3),
            "variance_is_stable": self.variance_is_stable,
            "recommended_transformation": self.recommended_transformation,
            "reasoning": self.reasoning,
        }

    def to_markdown(self) -> str:
        return "\n".join([
            f"### `{self.column}`",
            "",
            f"- **ADF:** statistic={self.adf_statistic:.3f}, p={self.adf_p_value:.4f} -> "
            f"{'stationary' if self.adf_stationary else 'non-stationary'}",
            f"- **KPSS:** statistic={self.kpss_statistic:.3f}, p={self.kpss_p_value:.4f} -> "
            f"{'stationary' if self.kpss_stationary else 'non-stationary'}"
            if not np.isnan(self.kpss_statistic) else "- **KPSS:** could not be computed",
            f"- **Variance stability ratio:** {self.variance_stability_ratio:.2f} "
            f"({'stable' if self.variance_is_stable else 'unstable'})",
            f"- **Recommended transformation:** {self.recommended_transformation}",
            f"- **Reasoning:** {self.reasoning}",
            "",
        ])


class StationarityLab:
    """Runs ADF, KPSS, and variance-stability diagnostics, then recommends a transformation."""

    def __init__(self, alpha: float = 0.05, seasonal_period: int = 7):
        self.alpha = alpha
        self.seasonal_period = seasonal_period

    def analyze(self, df: pd.DataFrame, target_columns: list[str]) -> dict[str, StationarityDiagnostics]:
        with StageTimer(logger, "stationarity_lab") as timer:
            results = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"stationarity_lab: column '{col}' not present, skipping", extra={"stage": "stationarity_lab"})
                    continue
                series = df[col].dropna()
                if len(series) < 20:
                    logger.warning(f"stationarity_lab: '{col}' too short for reliable tests", extra={"stage": "stationarity_lab"})
                    continue
                results[col] = self._analyze_series(col, series)
            timer.rows_processed = len(df)
            return results

    def _analyze_series(self, col: str, series: pd.Series) -> StationarityDiagnostics:
        adf_stat, adf_p, *_ = adfuller(series, autolag="AIC")
        adf_stationary = adf_p < self.alpha

        try:
            kpss_stat, kpss_p, *_ = kpss(series, regression="c", nlags="auto")
            kpss_stationary = kpss_p > self.alpha
        except Exception:  # noqa: BLE001
            kpss_stat, kpss_p, kpss_stationary = float("nan"), float("nan"), False

        variance_ratio, variance_stable = self._variance_stability(series)

        recommendation, reasoning = self._recommend(adf_stationary, kpss_stationary, variance_stable, series)

        return StationarityDiagnostics(
            column=col, adf_statistic=float(adf_stat), adf_p_value=float(adf_p), adf_stationary=adf_stationary,
            kpss_statistic=float(kpss_stat) if not np.isnan(kpss_stat) else float("nan"),
            kpss_p_value=float(kpss_p) if not np.isnan(kpss_p) else float("nan"),
            kpss_stationary=kpss_stationary,
            variance_stability_ratio=variance_ratio, variance_is_stable=variance_stable,
            recommended_transformation=recommendation, reasoning=reasoning,
        )

    def _variance_stability(self, series: pd.Series) -> tuple[float, bool]:
        window = max(7, self.seasonal_period)
        rolling_var = series.rolling(window=window, min_periods=window // 2).var().dropna()
        if rolling_var.empty or rolling_var.min() <= 0:
            return float("inf"), False
        ratio = float(rolling_var.max() / rolling_var.min())
        return ratio, ratio < 4.0  # heuristic: less than 4x spread in local variance is "stable enough"

    def _recommend(self, adf_stationary: bool, kpss_stationary: bool, variance_stable: bool, series: pd.Series) -> tuple[str, str]:
        has_negative_or_zero = (series <= 0).any()

        if adf_stationary and kpss_stationary and variance_stable:
            return (
                "none",
                "Both ADF and KPSS agree the series is stationary, and rolling variance is stable — "
                "no transformation is statistically indicated.",
            )

        if not variance_stable and not has_negative_or_zero:
            transform = "log transform" if not (series == 0).any() else "Box-Cox (log undefined at zero values present)"
            return (
                transform,
                "Rolling variance shows meaningful instability (variance scales with level), which a log or "
                "Box-Cox transform directly addresses by stabilizing variance across the series' range.",
            )

        if not adf_stationary and not kpss_stationary:
            return (
                "first differencing",
                "Both ADF and KPSS agree the series is non-stationary — first-order differencing "
                "(y[t] - y[t-1]) is the standard remedy for a stochastic trend before applying models "
                "that assume stationarity (e.g., ARIMA's 'I' term).",
            )

        if adf_stationary != kpss_stationary:
            return (
                "seasonal differencing (evaluate empirically)",
                "ADF and KPSS disagree, which often indicates trend-stationarity (stationary around a "
                "deterministic trend/seasonal pattern) rather than a unit root — seasonal differencing "
                "(y[t] - y[t-period]) is worth testing empirically rather than assuming first differencing is needed.",
            )

        return (
            "none (borderline — inspect visually)",
            "Test results are mixed and do not clearly indicate a single transformation; visual inspection "
            "of the series and its rolling statistics is recommended before deciding.",
        )
