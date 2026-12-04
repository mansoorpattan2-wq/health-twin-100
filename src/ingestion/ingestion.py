"""
Data Ingestion Layer.

Design rationale
-----------------
`DataIngestor` is deliberately format-agnostic at the call site — the
caller invokes `.ingest(path)` and the class dispatches to the correct
reader based on file extension. Adding Parquet support later (or any new
format) means adding one method and one dispatch entry, not touching
every caller.

Every check below is a *fail-fast* check: ingestion should never silently
proceed with a file that doesn't match expectations. Malformed data
reaching the validation/preprocessing stages hides the root cause further
downstream, which is the opposite of what a reliable platform should do.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from src.utils.config import SchemaConfig
from src.utils.exceptions import IngestionError, SchemaValidationError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)

SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls", ".parquet"}


@dataclass
class IngestionResult:
    """Container for an ingestion outcome, kept explicit rather than a bare DataFrame
    so downstream stages always have access to provenance (source file, checksum)."""

    dataframe: pd.DataFrame
    source_path: str
    file_checksum: str
    row_count: int
    column_count: int
    encoding_used: str | None = None
    warnings: list[str] = field(default_factory=list)


class DataIngestor:
    """
    Reads raw operational data files (CSV, Excel, Parquet) into validated
    pandas DataFrames, performing existence, schema, encoding, and
    duplicate checks before returning control to the caller.
    """

    def __init__(self, schema_config: SchemaConfig):
        self.schema_config = schema_config

    def ingest(self, path: str | Path) -> IngestionResult:
        path = Path(path)
        with StageTimer(logger, "ingestion", extra={"file": str(path)}) as timer:
            self._validate_file_exists(path)
            self._validate_extension(path)

            df, encoding_used = self._read_file(path)

            self._validate_not_empty(df, path)
            self._validate_column_names(df, path)

            warnings = self._check_duplicates(df)

            checksum = self._compute_checksum(path)

            result = IngestionResult(
                dataframe=df,
                source_path=str(path),
                file_checksum=checksum,
                row_count=len(df),
                column_count=len(df.columns),
                encoding_used=encoding_used,
                warnings=warnings,
            )
            timer.rows_processed = result.row_count
            timer.output_location = "in-memory DataFrame (not yet persisted)"

            for w in warnings:
                logger.warning(w, extra={"stage": "ingestion", "file": str(path)})

            return result

    # ------------------------------------------------------------------
    # Individual checks — each isolated so tests can exercise them alone
    # ------------------------------------------------------------------

    def _validate_file_exists(self, path: Path) -> None:
        if not path.exists():
            raise IngestionError(f"Input file does not exist: {path}")
        if not path.is_file():
            raise IngestionError(f"Input path is not a file: {path}")

    def _validate_extension(self, path: Path) -> None:
        if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise IngestionError(
                f"Unsupported file extension '{path.suffix}' for {path}. "
                f"Supported: {sorted(SUPPORTED_EXTENSIONS)}"
            )

    def _read_file(self, path: Path) -> tuple[pd.DataFrame, str | None]:
        suffix = path.suffix.lower()
        try:
            if suffix == ".csv":
                return self._read_csv_with_encoding_fallback(path)
            if suffix in (".xlsx", ".xls"):
                return pd.read_excel(path), None
            if suffix == ".parquet":
                return pd.read_parquet(path), None
        except Exception as exc:  # noqa: BLE001 — re-raise as a domain error with context
            raise IngestionError(f"Failed to parse {path}: {exc}") from exc
        raise IngestionError(f"No reader implemented for extension {suffix}")

    def _read_csv_with_encoding_fallback(self, path: Path) -> tuple[pd.DataFrame, str]:
        """
        Tries utf-8 first, falls back to latin-1. Operational exports from
        legacy hospital systems are frequently latin-1/cp1252 rather than
        utf-8, so a single hardcoded encoding is a common silent-failure
        source (either an outright UnicodeDecodeError, or worse, silently
        mangled characters that pandas will not always flag).
        """
        try:
            return pd.read_csv(path, encoding="utf-8"), "utf-8"
        except UnicodeDecodeError:
            logger.warning(
                "utf-8 decode failed, falling back to latin-1",
                extra={"stage": "ingestion", "file": str(path)},
            )
            return pd.read_csv(path, encoding="latin-1"), "latin-1"

    def _validate_not_empty(self, df: pd.DataFrame, path: Path) -> None:
        if df.empty:
            raise IngestionError(f"Ingested file is empty: {path}")

    def _validate_column_names(self, df: pd.DataFrame, path: Path) -> None:
        required = set(self.schema_config.required_columns)
        missing = required - set(df.columns)
        if missing:
            raise SchemaValidationError(
                f"{path} is missing required columns: {sorted(missing)}. "
                f"Found columns: {list(df.columns)}"
            )
        if self.schema_config.date_column not in df.columns:
            raise SchemaValidationError(
                f"{path} is missing configured date column "
                f"'{self.schema_config.date_column}'. Found columns: {list(df.columns)}"
            )

    def _check_duplicates(self, df: pd.DataFrame) -> list[str]:
        warnings: list[str] = []
        n_dupes = int(df.duplicated().sum())
        if n_dupes > 0:
            warnings.append(f"{n_dupes} fully duplicate row(s) detected during ingestion")
        return warnings

    def _compute_checksum(self, path: Path) -> str:
        hasher = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
