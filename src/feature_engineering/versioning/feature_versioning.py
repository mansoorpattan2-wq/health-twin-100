"""
Feature Versioning & Metadata (Engine 7).

Design rationale
-----------------
Mirrors the Phase 1 `MetadataGenerator` pattern exactly, but scoped to a
feature dataset rather than a raw processed dataset — and critically adds
fields Phase 1's metadata didn't need: `registry_version` (which snapshot
of feature definitions produced this dataset) and `source_dataset_version`
(which Phase 1 processed-data version this feature set was built from).
Together these two links let any feature dataset on disk be traced back
to both "what data it came from" and "what feature logic produced it" —
the two things that can each independently change between runs.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.utils.exceptions import FeatureVersioningError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class FeatureSetMetadata:
    version_id: str
    created_at: str
    feature_count: int
    row_count: int
    checksum: str
    pipeline_version: str
    registry_version: str
    source_dataset_version: str
    feature_names: list[str]
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


class FeatureVersioning:
    """Computes and persists a versioned metadata sidecar for a generated feature dataset."""

    def __init__(self, pipeline_version: str, registry_version: str):
        self.pipeline_version = pipeline_version
        self.registry_version = registry_version

    def generate(
        self,
        df: pd.DataFrame,
        feature_names: list[str],
        source_dataset_version: str,
        extra: dict | None = None,
    ) -> FeatureSetMetadata:
        with StageTimer(logger, "feature_versioning") as timer:
            checksum = self._checksum(df)
            created_at = datetime.now(timezone.utc).isoformat()
            version_id = f"{checksum[:10]}-{created_at[:10]}"

            metadata = FeatureSetMetadata(
                version_id=version_id,
                created_at=created_at,
                feature_count=len(feature_names),
                row_count=len(df),
                checksum=checksum,
                pipeline_version=self.pipeline_version,
                registry_version=self.registry_version,
                source_dataset_version=source_dataset_version,
                feature_names=feature_names,
                extra=extra or {},
            )
            timer.rows_processed = len(df)
            return metadata

    def save(self, metadata: FeatureSetMetadata, output_path: str | Path) -> Path:
        output_path = Path(output_path)
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with output_path.open("w", encoding="utf-8") as f:
                json.dump(metadata.to_dict(), f, indent=2, default=str)
        except OSError as exc:
            raise FeatureVersioningError(f"Failed to write feature metadata to {output_path}: {exc}") from exc
        return output_path

    def _checksum(self, df: pd.DataFrame) -> str:
        hasher = hashlib.sha256()
        hasher.update(pd.util.hash_pandas_object(df, index=True).values.tobytes())
        return hasher.hexdigest()
