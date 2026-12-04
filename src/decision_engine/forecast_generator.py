"""
Forecast Generator (shared infrastructure).

Design rationale
-----------------
Every module in this phase needs an actual *forward-looking* forecast
(what will admissions be next week?), which is different from what Phase
4 stored: Phase 4's benchmark results are backtest metrics (how well did
this model do on past folds), not a live forecast for future dates. This
module bridges that gap: it refits the Phase 4 champion model on the
full available history and produces a genuine forward forecast for each
configured horizon.

**Confidence bands are approximate by construction and labeled as such**:
`seasonal_naive` (Phase 4's actual champion) does not natively support
confidence intervals, so bands are built from the champion's own
historical residual spread (pooled MAE/std across Phase 4's walk-forward
folds, already computed and stored in `benchmark_suite_diagnostics.json`)
rather than fabricated — this mirrors the same approximation, and the
same explicit "this is approximate" disclosure, used in Phase 4's
Forecast Reliability Center for classical models' calibration checks.

This module is deliberately reused by every engine below rather than
each engine re-forecasting independently, so a capacity number and a
risk number are guaranteed to be looking at the identical forecast, not
two independently-computed approximations that could silently disagree.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

from src.benchmarking.base_forecaster import BaseForecaster
from src.benchmarking.model_registry.benchmark_registry import build_forecaster
from src.utils.exceptions import HealthTwinError, ModelPredictionError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class MetricForecast:
    metric: str
    model_name: str
    dates: list[str]
    point_forecast: list[float]
    lower_bound: list[float]
    upper_bound: list[float]
    interval_is_approximate: bool
    historical_mean: float
    historical_std: float

    def to_dict(self) -> dict:
        return {
            "metric": self.metric, "model_name": self.model_name, "dates": self.dates,
            "point_forecast": [round(v, 4) for v in self.point_forecast],
            "lower_bound": [round(v, 4) for v in self.lower_bound],
            "upper_bound": [round(v, 4) for v in self.upper_bound],
            "interval_is_approximate": self.interval_is_approximate,
            "historical_mean": round(self.historical_mean, 4), "historical_std": round(self.historical_std, 4),
        }


class ForecastGenerator:
    """Generates forward-looking forecasts for baseline, classical, and ML models with honest uncertainty bands."""

    def __init__(self, seasonal_period: int = 7, confidence_level: float = 0.80):
        self.seasonal_period = seasonal_period
        self.confidence_level = confidence_level

    def generate(
        self,
        metric: str,
        series: pd.Series,
        dates: pd.Series,
        horizon: int,
        model_name: str = "seasonal_naive",
        residual_std_hint: float | None = None,
        *,
        model_params: dict | None = None,
        fitted_model: BaseForecaster | None = None,
        X_train: pd.DataFrame | None = None,
        X_future: pd.DataFrame | None = None,
    ) -> MetricForecast:
        if horizon < 1:
            raise HealthTwinError(f"Forecast horizon must be >= 1, got {horizon}")
        if series.empty:
            raise HealthTwinError(f"Cannot forecast '{metric}': input series is empty")

        if fitted_model is not None:
            model = fitted_model
        else:
            model = build_forecaster(
                model_name=model_name,
                params=model_params,
                seasonal_period=self.seasonal_period,
            )
            if model.uses_engineered_features:
                if X_train is None or X_train.empty:
                    raise ModelPredictionError(
                        f"Model '{model_name}' requires engineered features (X_train) or a persisted "
                        f"fitted artifact to forecast '{metric}'; refusing to fabricate predictions."
                    )
                model.fit(series, X_train)
            else:
                model.fit(series)

        if model.uses_engineered_features:
            if X_future is None or len(X_future) < horizon:
                raise ModelPredictionError(
                    f"Model '{model.name}' requires X_future with at least {horizon} future feature row(s) "
                    f"to forecast '{metric}'; future features are unavailable, refusing to fabricate predictions."
                )
            required_cols = getattr(model, "feature_columns", None) or []
            missing_cols = [c for c in required_cols if c not in X_future.columns]
            if missing_cols:
                raise ModelPredictionError(
                    f"X_future for '{model.name}' is missing required feature column(s): {missing_cols[:5]}"
                )
            output = model.predict(horizon, X_future=X_future)
        else:
            output = model.predict(horizon)

        last_date = pd.to_datetime(dates.iloc[-1])
        future_dates = [str((last_date + pd.Timedelta(days=i + 1)).date()) for i in range(horizon)]

        point_forecast = [float(v) for v in output.point_forecast[:horizon]]
        if output.lower_bound is not None and output.upper_bound is not None:
            lower = [float(v) for v in output.lower_bound[:horizon]]
            upper = [float(v) for v in output.upper_bound[:horizon]]
            interval_is_approximate = False
        else:
            if residual_std_hint is not None and residual_std_hint > 0:
                residual_std = float(residual_std_hint)
            else:
                diff = series.diff(self.seasonal_period).dropna()
                residual_std = float(diff.std()) if len(diff) >= 2 else float(series.std() if len(series) >= 2 else 0.0)
                if np.isnan(residual_std):
                    residual_std = 0.0
            z = stats.norm.ppf(0.5 + self.confidence_level / 2)
            margin = z * residual_std
            lower = [float(v - margin) for v in point_forecast]
            upper = [float(v + margin) for v in point_forecast]
            interval_is_approximate = True

        hist_std = float(series.std()) if len(series) >= 2 else 0.0
        return MetricForecast(
            metric=metric,
            model_name=model.name,
            dates=future_dates,
            point_forecast=point_forecast,
            lower_bound=lower,
            upper_bound=upper,
            interval_is_approximate=interval_is_approximate,
            historical_mean=float(series.mean()),
            historical_std=0.0 if np.isnan(hist_std) else hist_std,
        )

    def generate_uac(
        self,
        project_root: str,
        target: str,
        horizon_type: str = "obs",
        horizon_value: int = 1,
    ) -> MetricForecast:
        """
        Phase 0.3 bridge for Decision Intelligence (Phase 6) & Digital Twin (Phase 7):
        Loads persisted target- & horizon-specific UAC champion from `data/uac_model_registry`
        and refuses to fabricate forecasts if artifacts are missing.
        """
        from src.uac.serving import UACForecastServer

        server = UACForecastServer(project_root)
        served = server.forecast(target=target, horizon_type=horizon_type, horizon_value=horizon_value)
        if served.status != "ready" or served.point_forecast is None:
            raise ModelPredictionError(served.message)
        df = pd.read_csv(server.processed_path)
        series = pd.to_numeric(df[target], errors="coerce").dropna()
        hist_std = float(series.std()) if len(series) >= 2 else 0.0
        lower = served.lower_bound_80 if served.lower_bound_80 is not None else served.point_forecast
        upper = served.upper_bound_80 if served.upper_bound_80 is not None else served.point_forecast
        return MetricForecast(
            metric=target,
            model_name=served.champion_model or "unknown",
            dates=[served.expected_observation_timestamp or ""],
            point_forecast=[float(served.point_forecast)],
            lower_bound=[float(lower)],
            upper_bound=[float(upper)],
            interval_is_approximate=served.lower_bound_80 is None,
            historical_mean=float(series.mean()),
            historical_std=0.0 if np.isnan(hist_std) else hist_std,
        )
