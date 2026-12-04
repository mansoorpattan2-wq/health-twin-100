"""
Statistical Diagnostics Engine (Engine 4).

Design rationale
-----------------
These diagnostics exist to *inform* feature engineering decisions (which
lags matter, whether a rolling window should be short or long, whether
the series needs differencing before certain models), not to gate the
pipeline the way validation does. They are computed on the raw target
series (post Phase-1 preprocessing, pre feature-generation) since
computing ACF on an already-lagged/rolled derived feature would just
reflect the smoothing already applied, not the series' own properties.

ADF and KPSS are both run for stationarity (never just one) because they
test complementary null hypotheses — ADF's null is "the series has a unit
root" (non-stationary), KPSS's null is "the series is stationary." Running
both and comparing conclusions is standard practice specifically to avoid
over-trusting a single test's assumptions.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf, adfuller, kpss, pacf

from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class StationarityResult:
    adf_statistic: float
    adf_p_value: float
    adf_is_stationary: bool
    kpss_statistic: float
    kpss_p_value: float
    kpss_is_stationary: bool
    conclusion: str


@dataclass
class SeriesDiagnostics:
    column: str
    acf_values: list[float]
    pacf_values: list[float]
    trend_strength: float
    seasonality_strength: float
    stationarity: StationarityResult
    distribution_summary: dict[str, float]

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "acf_values": self.acf_values,
            "pacf_values": self.pacf_values,
            "trend_strength": self.trend_strength,
            "seasonality_strength": self.seasonality_strength,
            "stationarity": {
                "adf_statistic": self.stationarity.adf_statistic,
                "adf_p_value": self.stationarity.adf_p_value,
                "adf_is_stationary": self.stationarity.adf_is_stationary,
                "kpss_statistic": self.stationarity.kpss_statistic,
                "kpss_p_value": self.stationarity.kpss_p_value,
                "kpss_is_stationary": self.stationarity.kpss_is_stationary,
                "conclusion": self.stationarity.conclusion,
            },
            "distribution_summary": self.distribution_summary,
        }

    def to_markdown(self) -> str:
        lines = [
            f"### `{self.column}`",
            "",
            f"- **Trend strength:** {self.trend_strength:.3f} (0=no trend, 1=fully trend-dominated)",
            f"- **Seasonality strength:** {self.seasonality_strength:.3f} (0=no seasonality, 1=fully seasonal)",
            f"- **Stationarity conclusion:** {self.stationarity.conclusion}",
            f"  - ADF: statistic={self.stationarity.adf_statistic:.3f}, p={self.stationarity.adf_p_value:.4f}",
            f"  - KPSS: statistic={self.stationarity.kpss_statistic:.3f}, p={self.stationarity.kpss_p_value:.4f}",
            f"- **ACF (lags 1-{len(self.acf_values) - 1}):** {[round(v, 3) for v in self.acf_values[1:]]}",
            f"- **PACF (lags 1-{len(self.pacf_values) - 1}):** {[round(v, 3) for v in self.pacf_values[1:]]}",
            "- **Distribution:** "
            + ", ".join(f"{k}={v:.3f}" for k, v in self.distribution_summary.items()),
            "",
        ]
        return "\n".join(lines)


class StatisticalDiagnosticsEngine:
    """Computes ACF/PACF, trend/seasonality strength, stationarity tests, and distribution summaries."""

    def __init__(self, max_lags: int = 30, seasonal_period: int = 7):
        self.max_lags = max_lags
        self.seasonal_period = seasonal_period

    def diagnose(self, df: pd.DataFrame, target_columns: list[str]) -> dict[str, SeriesDiagnostics]:
        with StageTimer(logger, "statistical_diagnostics") as timer:
            results: dict[str, SeriesDiagnostics] = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"diagnostics: column '{col}' not present, skipping", extra={"stage": "diagnostics"})
                    continue
                series = df[col].dropna()
                if len(series) < self.seasonal_period * 3:
                    logger.warning(
                        f"diagnostics: '{col}' has too few observations for reliable STL/ACF, skipping",
                        extra={"stage": "diagnostics"},
                    )
                    continue
                results[col] = self._diagnose_series(col, series)
            timer.rows_processed = len(df)
            return results

    def _diagnose_series(self, col: str, series: pd.Series) -> SeriesDiagnostics:
        n_lags = min(self.max_lags, len(series) // 2 - 1)
        acf_values = acf(series, nlags=n_lags, fft=True).tolist()
        pacf_values = pacf(series, nlags=n_lags).tolist()

        trend_strength, seasonality_strength = self._decomposition_strength(series)
        stationarity = self._stationarity(series)
        distribution_summary = self._distribution_summary(series)

        return SeriesDiagnostics(
            column=col,
            acf_values=acf_values,
            pacf_values=pacf_values,
            trend_strength=trend_strength,
            seasonality_strength=seasonality_strength,
            stationarity=stationarity,
            distribution_summary=distribution_summary,
        )

    def _decomposition_strength(self, series: pd.Series) -> tuple[float, float]:
        """
        Trend/seasonality strength per Hyndman & Athanasopoulos: 1 minus the
        ratio of residual variance to (trend/seasonal + residual) variance,
        clipped to [0, 1]. Computed via STL decomposition.
        """
        try:
            stl = STL(series, period=self.seasonal_period, robust=True).fit()
            resid_var = np.var(stl.resid)
            trend_strength = max(0.0, 1 - resid_var / np.var(stl.trend + stl.resid)) if np.var(stl.trend + stl.resid) > 0 else 0.0
            seasonal_strength = max(0.0, 1 - resid_var / np.var(stl.seasonal + stl.resid)) if np.var(stl.seasonal + stl.resid) > 0 else 0.0
            return float(min(1.0, trend_strength)), float(min(1.0, seasonal_strength))
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"STL decomposition failed: {exc}", extra={"stage": "diagnostics"})
            return 0.0, 0.0

    def _stationarity(self, series: pd.Series) -> StationarityResult:
        adf_stat, adf_p, *_ = adfuller(series, autolag="AIC")
        try:
            kpss_stat, kpss_p, *_ = kpss(series, regression="c", nlags="auto")
        except Exception:  # noqa: BLE001 — kpss can warn/fail on edge-case series
            kpss_stat, kpss_p = float("nan"), float("nan")

        adf_is_stationary = adf_p < 0.05  # reject unit-root null => stationary
        kpss_is_stationary = (kpss_p > 0.05) if not np.isnan(kpss_p) else False  # fail to reject stationary null

        if adf_is_stationary and kpss_is_stationary:
            conclusion = "Both tests agree: series appears stationary"
        elif not adf_is_stationary and not kpss_is_stationary:
            conclusion = "Both tests agree: series appears non-stationary (trend/seasonality likely present)"
        else:
            conclusion = (
                "Tests disagree — series may be trend-stationary or have structural breaks; "
                "inspect visually before assuming either conclusion"
            )

        return StationarityResult(
            adf_statistic=float(adf_stat),
            adf_p_value=float(adf_p),
            adf_is_stationary=adf_is_stationary,
            kpss_statistic=float(kpss_stat) if not np.isnan(kpss_stat) else float("nan"),
            kpss_p_value=float(kpss_p) if not np.isnan(kpss_p) else float("nan"),
            kpss_is_stationary=kpss_is_stationary,
            conclusion=conclusion,
        )

    def _distribution_summary(self, series: pd.Series) -> dict[str, float]:
        return {
            "mean": float(series.mean()),
            "std": float(series.std()),
            "skewness": float(series.skew()),
            "kurtosis": float(series.kurtosis()),
            "min": float(series.min()),
            "max": float(series.max()),
        }
