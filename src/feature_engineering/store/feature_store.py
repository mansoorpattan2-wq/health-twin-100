"""
Feature Store.

Design rationale
-----------------
This is the deliberate architectural correction requested for Phase 2:
instead of "Processed Data -> Feature Engineering" (a one-shot transform),
the flow is:

    Processed Data -> Feature Registry -> Feature Validation ->
    Feature Versioning -> Feature Store -> Training Pipeline

The Feature Store is what makes this a *platform* rather than a script: it
is the durable, queryable home for versioned feature datasets, analogous
in spirit (at a lightweight scale) to Feast/Tecton/Michelangelo's offline
store. A training pipeline should never call the generators directly —
it should ask the Feature Store for "the latest feature set" or "feature
set version X," exactly the way it would ask a real feature store, so
swapping this lightweight file-based implementation for a database or a
managed feature store later changes only this module, not any caller.

MVP implementation is filesystem-based (versioned CSV + JSON metadata per
directory) rather than a database, consistent with the Phase 1 MVP-scope
decision (modular monolith, no premature infrastructure) — but the public
interface (`save`, `load_latest`, `load_version`, `list_versions`) is the
same interface a database-backed implementation would expose, so this is
a swap-in-place upgrade, not a rewrite, when/if scale demands it.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.feature_engineering.versioning.feature_versioning import FeatureSetMetadata
from src.utils.exceptions import FeatureStoreError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


class FeatureStore:
    """Filesystem-backed store for versioned feature datasets and their metadata."""

    def __init__(self, store_dir: str | Path):
        self.store_dir = Path(store_dir)
        self.store_dir.mkdir(parents=True, exist_ok=True)

    def save(self, df: pd.DataFrame, metadata: FeatureSetMetadata) -> Path:
        with StageTimer(logger, "feature_store_save", extra={"version": metadata.version_id}) as timer:
            version_dir = self.store_dir / metadata.version_id
            version_dir.mkdir(parents=True, exist_ok=True)

            data_path = version_dir / "features.csv"
            metadata_path = version_dir / "metadata.json"

            try:
                df.to_csv(data_path, index=False)
                with metadata_path.open("w", encoding="utf-8") as f:
                    json.dump(metadata.to_dict(), f, indent=2, default=str)
            except OSError as exc:
                raise FeatureStoreError(f"Failed to persist feature set {metadata.version_id}: {exc}") from exc

            self._update_latest_pointer(metadata.version_id)
            timer.rows_processed = len(df)
            timer.output_location = str(version_dir)
            return version_dir

    def load_version(self, version_id: str) -> tuple[pd.DataFrame, FeatureSetMetadata]:
        version_dir = self.store_dir / version_id
        if not version_dir.exists():
            raise FeatureStoreError(f"Feature set version '{version_id}' not found in store at {self.store_dir}")
        df = pd.read_csv(version_dir / "features.csv")
        with (version_dir / "metadata.json").open("r", encoding="utf-8") as f:
            raw = json.load(f)
        metadata = FeatureSetMetadata(**raw)
        return df, metadata

    def load_latest(self) -> tuple[pd.DataFrame, FeatureSetMetadata]:
        pointer_path = self.store_dir / "LATEST"
        if not pointer_path.exists():
            raise FeatureStoreError(f"No feature sets have been saved to the store at {self.store_dir} yet")
        version_id = pointer_path.read_text(encoding="utf-8").strip()
        return self.load_version(version_id)

    def list_versions(self) -> list[str]:
        return sorted(
            p.name for p in self.store_dir.iterdir()
            if p.is_dir() and (p / "metadata.json").exists()
        )

    def _update_latest_pointer(self, version_id: str) -> None:
        (self.store_dir / "LATEST").write_text(version_id, encoding="utf-8")
