"""Infrastructure adapter reading Phase 0.2 UAC artifacts cleanly from project root."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from app.infrastructure.config.settings import Settings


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
        return json.loads(p.read_text(encoding="utf-8"))

    def _read_yaml(self, rel_path: str) -> dict[str, Any]:
        p = self.root / rel_path
        if not p.exists():
            raise FileNotFoundError(f"UAC config not found: {p}")
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}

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
        df = pd.read_csv(csv_path)
        if metric not in df.columns:
            raise KeyError(f"Column '{metric}' not found in UAC processed dataset")
        tail = df.tail(limit)
        rows: list[dict[str, Any]] = []
        for _, r in tail.iterrows():
            gap = None if pd.isna(r.get("observation_gap_days")) else int(r["observation_gap_days"])
            rows.append(
                {
                    "date": str(r["date"]),
                    "value": float(r[metric]),
                    "observation_gap_days": gap,
                    "is_post_multi_day_gap": bool(int(r.get("is_post_multi_day_gap", 0))),
                    "reporting_weekday": str(r.get("reporting_weekday", "")),
                }
            )
        return rows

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
        return json.loads(p.read_text(encoding="utf-8"))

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
