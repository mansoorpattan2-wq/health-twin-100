"""
Decision Dashboard Data API (Module 11).

Design rationale
-----------------
This module performs no computation of its own — it exclusively
restructures already-computed report objects into a single flat,
frontend-friendly JSON contract. Keeping it a pure restructuring layer
(no logic) means the dashboard payload can never disagree with the
Markdown/JSON decision report, since both are built from the identical
upstream objects. The contract is intentionally flat and chart-ready
(lists of {x, y} style points instead of nested report objects) so a
frontend can bind directly to it without its own transformation layer.
"""

from __future__ import annotations

import json
from pathlib import Path

from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


class DashboardDataAPI:
    """Builds and persists a single structured JSON payload for frontend/dashboard consumption."""

    def build(
        self, run_id: str, admissions_forecast, occupancy_forecast, capacity_report, risk_report,
        prioritized_recommendations, alerts, confidence_report, resource_plan, triggered_scenarios, trust_score,
    ) -> dict:
        return {
            "run_id": run_id,
            "forecast": {
                "admissions": admissions_forecast.to_dict(),
                "occupancy": occupancy_forecast.to_dict(),
            },
            "capacity_metrics": capacity_report.to_dict(),
            "risk_scores": risk_report.to_dict(),
            "recommendations": [p.to_dict() for p in prioritized_recommendations],
            "alerts": [a.to_dict() for a in alerts],
            "confidence": confidence_report.to_dict(),
            "trust_score": trust_score,
            "resource_planning": resource_plan.to_dict(),
            "scenario_outputs": [s.to_dict() for s in triggered_scenarios],
            "charts": {
                "capacity_trend": {"dates": occupancy_forecast.dates, "values": occupancy_forecast.point_forecast},
                "risk_by_dimension": {d.name: d.score for d in risk_report.dimensions},
                "priority_matrix": [
                    {"action": p.recommendation.action.value, "priority_score": p.priority_score, "criticality": p.criticality.value}
                    for p in prioritized_recommendations
                ],
            },
        }

    def save(self, payload: dict, output_dir: str | Path) -> str:
        output_dir = Path(output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            path = output_dir / "dashboard_payload.json"
            path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise HealthTwinError(f"Failed to write dashboard payload to {output_dir}: {exc}") from exc
        return str(path)
