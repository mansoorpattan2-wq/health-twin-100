"""SQLAlchemy repository for persisted UAC hypothetical scenarios (Phase 0.5)."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy.orm import Session

from app.infrastructure.database.models import UACScenarioModel


class SqlAlchemyUACScenarioRepository:
    """Stores and retrieves UAC hypothetical scenario runs on the unified backend DB."""

    def __init__(self, db: Session):
        self.db = db

    def save(self, payload: dict[str, Any]) -> dict[str, Any]:
        row = UACScenarioModel(
            scenario_id=str(payload["scenario_id"]),
            scenario_name=str(payload["scenario_name"]),
            scenario_type=str(payload["scenario_type"]),
            baseline_target=str(payload["target"]),
            horizon_key=str(payload["horizon_key"]),
            duration_obs=int(payload.get("duration_obs", 1)),
            reproducibility_hash=str(payload.get("reproducibility_hash", "")),
            assumptions_json=json.dumps(payload.get("assumptions", {}), default=str),
            baseline_forecast_json=json.dumps(payload.get("baseline_forecast", {}), default=str),
            hypothetical_output_json=json.dumps(payload.get("hypothetical_output", {}), default=str),
            provenance_json=json.dumps(payload.get("provenance", {}), default=str),
            payload_json=json.dumps(payload, default=str),
            created_by=payload.get("created_by"),
        )
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return json.loads(row.payload_json)

    def get_by_scenario_id(self, scenario_id: str) -> dict[str, Any] | None:
        row = (
            self.db.query(UACScenarioModel)
            .filter(UACScenarioModel.scenario_id == scenario_id)
            .first()
        )
        if row is None:
            return None
        return json.loads(row.payload_json)

    def list_scenarios(
        self,
        limit: int = 50,
        target: str | None = None,
    ) -> list[dict[str, Any]]:
        q = self.db.query(UACScenarioModel)
        if target:
            q = q.filter(UACScenarioModel.baseline_target == target)
        rows = q.order_by(UACScenarioModel.id.desc()).limit(limit).all()
        items = []
        for r in rows:
            full = json.loads(r.payload_json)
            items.append(
                {
                    "scenario_id": full["scenario_id"],
                    "scenario_name": full["scenario_name"],
                    "scenario_type": full["scenario_type"],
                    "target": full["target"],
                    "horizon_key": full["horizon_key"],
                    "output_type": full["output_type"],
                    "is_actual_forecast": full["is_actual_forecast"],
                    "baseline_point_forecast": full["baseline_forecast"]["point_forecast"],
                    "hypothetical_adjusted_indicator": full["hypothetical_output"]["adjusted_indicator"],
                    "absolute_difference": full["hypothetical_output"]["absolute_difference"],
                    "percentage_difference": full["hypothetical_output"]["percentage_difference"],
                    "reproducibility_hash": full.get("reproducibility_hash"),
                    "created_by": full.get("created_by"),
                    "created_at": full.get("created_at"),
                }
            )
        return items
