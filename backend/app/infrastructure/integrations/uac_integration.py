"""Infrastructure adapter reading Phase 0.2 UAC artifacts cleanly from project root."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from app.infrastructure.config.settings import Settings

_FILE_CACHE: dict[tuple[str, int], Any] = {}
_DF_CACHE: dict[tuple[str, int], pd.DataFrame] = {}
_MAX_CACHE_ENTRIES = 64


def _bounded_set(store: dict[Any, Any], key: Any, value: Any) -> None:
    if len(store) >= _MAX_CACHE_ENTRIES:
        store.pop(next(iter(store)))
    store[key] = value


class UACArtifactRepository:
    """Loads persisted UAC processed data, reports, YAML configs, and registry artifacts."""

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings()

    @property
    def root(self) -> Path:
        return Path(self.settings.project_root)

    def _read_json(self, rel_path: str) -> dict[str, Any]:
        p = self.root / rel_path
        if not p.exists():
            raise FileNotFoundError(f"UAC artifact not found: {p}")
        ck = (str(p.resolve()), p.stat().st_mtime_ns)
        if ck not in _FILE_CACHE:
            _bounded_set(_FILE_CACHE, ck, json.loads(p.read_text(encoding="utf-8")))
        return copy.deepcopy(_FILE_CACHE[ck])

    def _read_yaml(self, rel_path: str) -> dict[str, Any]:
        p = self.root / rel_path
        if not p.exists():
            raise FileNotFoundError(f"UAC config not found: {p}")
        ck = (str(p.resolve()), p.stat().st_mtime_ns)
        if ck not in _FILE_CACHE:
            _bounded_set(_FILE_CACHE, ck, yaml.safe_load(p.read_text(encoding="utf-8")) or {})
        return copy.deepcopy(_FILE_CACHE[ck])

    def load_quality_report(self) -> dict[str, Any]:
        return self._read_json("reports/uac_data_engineering/uac_data_quality_report.json")

    def load_research_diagnostics(self) -> dict[str, Any]:
        return self._read_json("reports/uac_forecast_lab/uac_research_diagnostics.json")

    def load_feature_summary(self) -> dict[str, Any]:
        return self._read_json("reports/uac_feature_engineering/uac_feature_engineering_summary.json")

    def load_benchmark_config(self) -> dict[str, Any]:
        return self._read_yaml("configs/uac_benchmark_config.yaml")

    def load_decision_boundaries(self) -> dict[str, Any]:
        return self._read_yaml("configs/uac_decision_config.yaml")

    def load_history(self, metric: str, limit: int = 90) -> list[dict[str, Any]]:
        csv_path = self.root / "data/uac_processed/uac_processed_latest.csv"
        if not csv_path.exists():
            raise FileNotFoundError(f"UAC processed dataset not found: {csv_path}")
        ck = (str(csv_path.resolve()), csv_path.stat().st_mtime_ns)
        df = _DF_CACHE.get(ck)
        if df is None:
            df = pd.read_csv(csv_path)
            _bounded_set(_DF_CACHE, ck, df)
        if metric not in df.columns:
            raise KeyError(f"Column '{metric}' not found in UAC processed dataset")
        tail = df.tail(limit)
        dates = tail["date"].astype(str).tolist()
        vals = tail[metric].astype(float).tolist()
        gaps = (
            [None if pd.isna(v) else int(v) for v in tail["observation_gap_days"].tolist()]
            if "observation_gap_days" in tail.columns
            else [None] * len(dates)
        )
        post_gaps = (
            [bool(int(v)) for v in tail["is_post_multi_day_gap"].fillna(0).tolist()]
            if "is_post_multi_day_gap" in tail.columns
            else [False] * len(dates)
        )
        weekdays = (
            ["" if pd.isna(v) else str(v) for v in tail["reporting_weekday"].tolist()]
            if "reporting_weekday" in tail.columns
            else [""] * len(dates)
        )
        return [
            {
                "date": d,
                "value": v,
                "observation_gap_days": g,
                "is_post_multi_day_gap": pg,
                "reporting_weekday": wd,
            }
            for d, v, g, pg, wd in zip(dates, vals, gaps, post_gaps, weekdays)
        ]

    def has_trained_uac_champion(self, target: str) -> bool:
        reg_dir = self.root / "data/uac_model_registry"
        if not reg_dir.exists():
            return False
        for meta_file in reg_dir.glob(f"champion_{target}__*.json"):
            if meta_file.exists():
                return True
        return False

    def load_benchmark_results(self) -> dict[str, Any]:
        return self._read_json("reports/uac_benchmark_suite/uac_benchmark_results.json")

    def _read_explain_json(self, filename: str) -> dict[str, Any]:
        p = self.root / "reports" / "uac_explainability" / filename
        if not p.exists():
            raise FileNotFoundError(f"UAC Phase 0.4 report unavailable: {filename}")
        ck = (str(p.resolve()), p.stat().st_mtime_ns)
        if ck not in _FILE_CACHE:
            _bounded_set(_FILE_CACHE, ck, json.loads(p.read_text(encoding="utf-8")))
        return copy.deepcopy(_FILE_CACHE[ck])

    def load_explainx_summary(self) -> dict[str, Any]:
        return self._read_explain_json("uac_explainx_summary.json")

    def load_reliability_report(self) -> dict[str, Any]:
        return self._read_explain_json("uac_reliability_report.json")

    def load_residual_diagnostics(self) -> dict[str, Any]:
        return self._read_explain_json("uac_residual_diagnostics.json")

    def load_drift_monitoring(self) -> dict[str, Any]:
        return self._read_explain_json("uac_drift_monitoring.json")

    def load_regime_analysis(self) -> dict[str, Any]:
        return self._read_explain_json("uac_regime_analysis.json")

    def load_interval_calibration_report(self) -> dict[str, Any]:
        return self._read_explain_json("uac_interval_calibration_report.json")
