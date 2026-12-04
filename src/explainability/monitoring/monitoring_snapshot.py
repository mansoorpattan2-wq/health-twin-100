"""
Monitoring Snapshot Store.

Design rationale
-----------------
Every ExplainX AI run persists a compact, versioned snapshot (trust
score, drift severities, ranking stability) to disk — the same
filesystem-backed, swap-in-place-for-a-database pattern used by Phase
2's Feature Store and Phase 4's Benchmark Model Registry. This is what
turns "drift detection" from a one-off analysis into actual *monitoring*:
without a persisted history of snapshots, there is nothing to compare
today's drift reading against except the single early/late split computed
within one run. `list_snapshots`/`load_latest` let a future scheduled job
compare consecutive runs over calendar time, not just within-run halves.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class MonitoringSnapshot:
    snapshot_id: str
    created_at: str
    model_name: str
    trust_score: float
    confidence_level: str
    prediction_drift_psi: float
    prediction_drift_severity: str
    importance_drift_correlation: float
    n_significant_feature_drifts: int

    def to_dict(self) -> dict:
        return self.__dict__.copy()


class MonitoringSnapshotStore:
    """Filesystem-backed store of versioned ExplainX AI monitoring snapshots, one per run."""

    def __init__(self, store_dir: str | Path):
        self.store_dir = Path(store_dir)
        self.store_dir.mkdir(parents=True, exist_ok=True)

    def save(self, snapshot: MonitoringSnapshot) -> Path:
        path = self.store_dir / f"snapshot_{snapshot.snapshot_id}.json"
        try:
            path.write_text(json.dumps(snapshot.to_dict(), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise HealthTwinError(f"Failed to persist monitoring snapshot: {exc}") from exc
        return path

    def list_snapshots(self) -> list[str]:
        return sorted(p.name for p in self.store_dir.glob("snapshot_*.json"))

    def load_latest(self) -> MonitoringSnapshot | None:
        snapshots = self.list_snapshots()
        if not snapshots:
            return None
        latest = json.loads((self.store_dir / snapshots[-1]).read_text(encoding="utf-8"))
        return MonitoringSnapshot(**latest)

    @staticmethod
    def build_snapshot_id() -> str:
        return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
