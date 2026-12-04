"""Unit tests for the data ingestion module."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.ingestion.ingestion import DataIngestor
from src.utils.exceptions import IngestionError, SchemaValidationError


def test_successful_ingestion(schema_config, tmp_csv_file: Path):
    ingestor = DataIngestor(schema_config)
    result = ingestor.ingest(tmp_csv_file)
    assert result.row_count == 20
    assert result.column_count == 4
    assert result.file_checksum  # non-empty
    assert result.encoding_used == "utf-8"


def test_missing_file_raises(schema_config, tmp_path: Path):
    ingestor = DataIngestor(schema_config)
    missing_path = tmp_path / "does_not_exist.csv"
    with pytest.raises(IngestionError, match="does not exist"):
        ingestor.ingest(missing_path)


def test_unsupported_extension_raises(schema_config, tmp_path: Path):
    ingestor = DataIngestor(schema_config)
    bad_file = tmp_path / "data.txt"
    bad_file.write_text("date,admissions\n2024-01-01,5\n")
    with pytest.raises(IngestionError, match="Unsupported file extension"):
        ingestor.ingest(bad_file)


def test_invalid_schema_raises(schema_config, tmp_path: Path):
    df = pd.DataFrame({"date": ["2024-01-01"], "admissions": [5]})  # missing required cols
    path = tmp_path / "bad_schema.csv"
    df.to_csv(path, index=False)

    ingestor = DataIngestor(schema_config)
    with pytest.raises(SchemaValidationError, match="missing required columns"):
        ingestor.ingest(path)


def test_duplicate_detection_warns_but_does_not_fail(schema_config, tmp_path: Path, clean_dataframe):
    df_with_dupe = pd.concat([clean_dataframe, clean_dataframe.iloc[[0]]], ignore_index=True)
    path = tmp_path / "with_dupe.csv"
    df_with_dupe.to_csv(path, index=False)

    ingestor = DataIngestor(schema_config)
    result = ingestor.ingest(path)
    assert result.row_count == 21
    assert any("duplicate" in w.lower() for w in result.warnings)


def test_empty_file_raises(schema_config, tmp_path: Path):
    df = pd.DataFrame({"date": [], "facility_id": [], "admissions": [], "discharges": []})
    path = tmp_path / "empty.csv"
    df.to_csv(path, index=False)

    ingestor = DataIngestor(schema_config)
    with pytest.raises(IngestionError, match="empty"):
        ingestor.ingest(path)
