"""
Metadata System.

Design rationale
-----------------
Metadata is what makes a processed dataset *versioned and traceable*
rather than just a file that happens to sit in a folder. Every processed
dataset gets a metadata sidecar JSON recording: a content hash (so two
files can be compared for identity without a manual diff), the pipeline
version that produced it, and enough summary statistics that a consumer
(a downstream ML pipeline, or a human debugging a bad forecast) can
sanity-check the dataset without re-opening the full file.

The dataset version string is derived from the content hash plus a
timestamp, giving both human-readable recency and a content-addressable
guarantee — two runs on identical output data produce the same hash
component, which is useful for detecting no-op pipeline runs.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src.utils.exceptions import MetadataError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class DatasetMetadata:
    dataset_version: str
    created_at: str
    row_count: int
    column_count: int
    feature_list: list[str]
    missing_summary: dict[str, float]
    pipeline_version: str
    content_checksum: str
    source_file_checksum: str
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


class MetadataGenerator:
    """Generates and persists a versioned metadata sidecar for a processed dataset."""

    def __init__(self, pipeline_version: str):
        self.pipeline_version = pipeline_version

    def generate(
        self,
        df: pd.DataFrame,
        source_file_checksum: str,
        extra: dict | None = None,
    ) -> DatasetMetadata:
        with StageTimer(logger, "metadata_generation") as timer:
            content_checksum = self._checksum_dataframe(df)
            created_at = datetime.now(timezone.utc).isoformat()
            dataset_version = f"{content_checksum[:10]}-{created_at[:10]}"

            metadata = DatasetMetadata(
                dataset_version=dataset_version,
                created_at=created_at,
                row_count=len(df),
                column_count=len(df.columns),
                feature_list=list(df.columns),
                missing_summary={col: float(df[col].isna().mean()) for col in df.columns},
                pipeline_version=self.pipeline_version,
                content_checksum=content_checksum,
                source_file_checksum=source_file_checksum,
                extra=extra or {},
            )
            timer.rows_processed = len(df)
            return metadata

    def save(self, metadata: DatasetMetadata, output_path: str | Path) -> Path:
        output_path = Path(output_path)
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            with output_path.open("w", encoding="utf-8") as f:
                json.dump(metadata.to_dict(), f, indent=2, default=str)
        except OSError as exc:
            raise MetadataError(f"Failed to write metadata to {output_path}: {exc}") from exc
        return output_path

    def _checksum_dataframe(self, df: pd.DataFrame) -> str:
        hasher = hashlib.sha256()
        hasher.update(pd.util.hash_pandas_object(df, index=True).values.tobytes())
        return hasher.hexdigest()
