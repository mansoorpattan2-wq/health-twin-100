"""
UAC Multi-Horizon Champion Model Serving & Integration Layer (Phase 0.3).

Connects `BenchmarkModelRegistry` + persisted UAC artifacts (`data/uac_model_registry/`)
with `data/uac_processed/uac_processed_latest.csv` and `FeatureStore` without fabricating
missing artifacts, without substituting wrong horizons/targets, and without exposing internal paths.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from src.benchmarking.model_registry.benchmark_registry import BenchmarkModelRegistry
from src.feature_engineering.store.feature_store import FeatureStore
from src.uac.benchmarking import (
    build_origin_strict_features,
    count_scheduled_reporting_steps,
    next_scheduled_reporting_date,
)
from src.uac.domain import UAC_METRICS, UAC_TARGET_NAMES
from src.utils.exceptions import ModelRegistryError


@dataclass
class UACServedForecast:
    status: str  # "ready" | "unavailable" | "pending_phase_0_3_benchmark"
    target: str
    horizon_type: str  # "obs" | "cal"
    horizon_value: int
    horizon_key: str
    origin_timestamp: str | None
    target_timestamp: str | None
    expected_observation_timestamp: str | None
    horizon_obs: int | None
    horizon_cal_days: int | None
    point_forecast: float | None
    lower_bound_80: float | None
    upper_bound_80: float | None
    lower_bound_95: float | None
    upper_bound_95: float | None
    champion_model: str | None
    model_version: str | None
    dataset_version: str | None
    feature_version: str | None
    evaluation_metadata: dict[str, Any]
    calibration_metadata: dict[str, Any]
    message: str

    def to_public_dict(self) -> dict[str, Any]:
        """Serialize cleanly without internal filesystem paths or secrets."""
        return asdict(self)


class UACForecastServer:
    """Loads persisted target- & horizon-specific UAC champions and produces validated forecasts."""

    VALID_OBS_HORIZONS = {1, 2, 3, 6}
    VALID_CAL_HORIZONS = {7, 14, 30}

    def __init__(self, project_root: str | Path):
        self.project_root = Path(project_root)
        self.registry_dir = self.project_root / "data/uac_model_registry"
        self.processed_path = self.project_root / "data/uac_processed/uac_processed_latest.csv"
        self.feature_store_dir = self.project_root / "data/uac_feature_store"

    @classmethod
    def resolve_horizon_key(cls, horizon_type: str, horizon_value: int) -> str:
        if horizon_type == "obs":
            if horizon_value not in cls.VALID_OBS_HORIZONS:
                raise ValueError(
                    f"Unsupported observation horizon '{horizon_value}'. Valid: {sorted(cls.VALID_OBS_HORIZONS)}"
                )
            return f"obs_{horizon_value}"
        if horizon_type == "cal":
            if horizon_value not in cls.VALID_CAL_HORIZONS:
                raise ValueError(
                    f"Unsupported calendar horizon '{horizon_value}'. Valid: {sorted(cls.VALID_CAL_HORIZONS)}"
                )
            return f"cal_{horizon_value}d"
        raise ValueError(f"Invalid horizon_type '{horizon_type}'. Expected 'obs' or 'cal'.")

    def list_available_champions(self) -> list[dict[str, Any]]:
        if not self.registry_dir.exists():
            return []
        items = []
        for idx_file in sorted(self.registry_dir.glob("champion_*.json")):
            try:
                raw = json.loads(idx_file.read_text(encoding="utf-8"))
                items.append(
                    {
                        "target": raw.get("target"),
                        "horizon_key": raw.get("horizon_key"),
                        "horizon_type": raw.get("horizon_type"),
                        "horizon_value": raw.get("horizon_value"),
                        "champion_model": raw.get("champion_model"),
                        "model_version": raw.get("model_version"),
                        "dataset_version": str(raw.get("dataset_fingerprint", ""))[:16],
                        "feature_version": raw.get("feature_version"),
                        "metrics": raw.get("metrics"),
                        "locked_test_metrics": raw.get("locked_test_metrics"),
                        "calibration_80": raw.get("calibration_80"),
                        "created_at": raw.get("created_at"),
                    }
                )
            except Exception:
                continue
        return items

    def forecast(
        self,
        target: str,
        horizon_type: str = "obs",
        horizon_value: int = 1,
    ) -> UACServedForecast:
        if target not in UAC_TARGET_NAMES:
            raise ValueError(f"Unknown UAC target '{target}'. Valid targets: {UAC_TARGET_NAMES}")
        horizon_key = self.resolve_horizon_key(horizon_type, int(horizon_value))

        idx_file = self.registry_dir / f"champion_{target}__{horizon_key}.json"
        if not idx_file.exists():
            return UACServedForecast(
                status="unavailable",
                target=target,
                horizon_type=horizon_type,
                horizon_value=horizon_value,
                horizon_key=horizon_key,
                origin_timestamp=None,
                target_timestamp=None,
                expected_observation_timestamp=None,
                horizon_obs=None,
                horizon_cal_days=None,
                point_forecast=None,
                lower_bound_80=None,
                upper_bound_80=None,
                lower_bound_95=None,
                upper_bound_95=None,
                champion_model=None,
                model_version=None,
                dataset_version=None,
                feature_version=None,
                evaluation_metadata={},
                calibration_metadata={},
                message=f"No persisted champion artifact found for ({target}, {horizon_key}); refusing to fabricate forecast.",
            )

        meta = json.loads(idx_file.read_text(encoding="utf-8"))
        registry = BenchmarkModelRegistry(self.registry_dir)
        try:
            bundle = registry.load_model(meta["artifact_path"])
        except ModelRegistryError as exc:
            return UACServedForecast(
                status="unavailable",
                target=target,
                horizon_type=horizon_type,
                horizon_value=horizon_value,
                horizon_key=horizon_key,
                origin_timestamp=None,
                target_timestamp=None,
                expected_observation_timestamp=None,
                horizon_obs=None,
                horizon_cal_days=None,
                point_forecast=None,
                lower_bound_80=None,
                upper_bound_80=None,
                lower_bound_95=None,
                upper_bound_95=None,
                champion_model=meta.get("champion_model"),
                model_version=meta.get("model_version"),
                dataset_version=str(meta.get("dataset_fingerprint", ""))[:16],
                feature_version=meta.get("feature_version"),
                evaluation_metadata={},
                calibration_metadata={},
                message=f"Model artifact load failed: {exc}",
            )

        model = bundle["model"]
        if not self.processed_path.exists():
            raise FileNotFoundError("Processed UAC dataset missing for live origin serving")

        clean_df = pd.read_csv(self.processed_path).sort_values("date").reset_index(drop=True)
        current_fp = hashlib.sha256(self.processed_path.read_bytes()).hexdigest()
        origin_date_str = str(clean_df["date"].iloc[-1])
        origin_dt = pd.Timestamp(origin_date_str)

        # Deterministic forward schedule computation (respecting Sun-Thu agency cadence)
        if horizon_type == "obs":
            cur = origin_dt
            for _ in range(horizon_value):
                cur = next_scheduled_reporting_date(cur + pd.Timedelta(days=1))
            req_dt = cur
            sched_dt = cur
            h_obs = int(horizon_value)
            h_cal = int((sched_dt - origin_dt).days)
        else:
            req_dt = origin_dt + pd.Timedelta(days=horizon_value)
            sched_dt = next_scheduled_reporting_date(req_dt)
            h_obs = count_scheduled_reporting_steps(origin_dt, sched_dt)
            h_cal = int((sched_dt - origin_dt).days)

        if getattr(model, "uses_engineered_features", False):
            store = FeatureStore(self.feature_store_dir)
            feat_df, _ = store.load_latest()
            feat_df = feat_df.sort_values("date").reset_index(drop=True)
            X_origin, _ = build_origin_strict_features(clean_df, feat_df, "date")
            required_cols = getattr(model, "feature_columns", []) or []
            missing = [c for c in required_cols if c not in X_origin.columns]
            if missing:
                raise ValueError(f"Missing required serving features: {missing[:5]}")
            out = model.predict(horizon=1, X_future=X_origin.iloc[[-1]])
            point = float(out.point_forecast[0])
        else:
            out = model.predict(horizon=h_obs)
            point = float(out.point_forecast[h_obs - 1])

        q80 = getattr(model, "conformal_q80", None)
        q95 = getattr(model, "conformal_q95", None)
        if q80 is not None and q80 > 0:
            l80, u80 = point - float(q80), point + float(q80)
        elif out.lower_bound is not None and out.upper_bound is not None:
            idx = 0 if getattr(model, "uses_engineered_features", False) else (h_obs - 1)
            l80, u80 = float(out.lower_bound[idx]), float(out.upper_bound[idx])
        else:
            l80 = u80 = None

        if q95 is not None and q95 > 0:
            l95, u95 = point - float(q95), point + float(q95)
        else:
            l95 = u95 = None

        return UACServedForecast(
            status="ready",
            target=target,
            horizon_type=horizon_type,
            horizon_value=int(horizon_value),
            horizon_key=horizon_key,
            origin_timestamp=origin_date_str,
            target_timestamp=req_dt.strftime("%Y-%m-%d"),
            expected_observation_timestamp=sched_dt.strftime("%Y-%m-%d"),
            horizon_obs=h_obs,
            horizon_cal_days=h_cal,
            point_forecast=round(point, 4),
            lower_bound_80=round(l80, 4) if l80 is not None else None,
            upper_bound_80=round(u80, 4) if u80 is not None else None,
            lower_bound_95=round(l95, 4) if l95 is not None else None,
            upper_bound_95=round(u95, 4) if u95 is not None else None,
            champion_model=meta.get("champion_model"),
            model_version=meta.get("model_version"),
            dataset_version=current_fp[:16],
            feature_version=meta.get("feature_version"),
            evaluation_metadata={
                "target_spec": UAC_METRICS[target].to_dict(),
                "full_walk_forward_metrics": meta.get("metrics"),
                "locked_test_metrics": meta.get("locked_test_metrics"),
                "trained_fingerprint_match": current_fp == meta.get("dataset_fingerprint"),
            },
            calibration_metadata={
                "conformal_80": meta.get("calibration_80"),
                "conformal_95": meta.get("calibration_95"),
            },
            message=(
                f"Forecast served by champion '{meta.get('champion_model')}' using "
                f"{'Sun-Thu scheduled mapping' if horizon_type == 'cal' else 'exact observation-step index'}."
            ),
        )
