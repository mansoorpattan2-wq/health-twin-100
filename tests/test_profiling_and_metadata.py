"""Unit tests for the profiling engine and metadata generator."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.metadata.metadata import MetadataGenerator
from src.profiling.profiling import DataProfiler
from src.utils.exceptions import ProfilingError


def test_profile_basic_shape(schema_config, clean_dataframe):
    profiler = DataProfiler(schema_config)
    profile = profiler.profile(clean_dataframe)
    assert profile.shape == (20, 4)
    assert len(profile.columns) == 4


def test_profile_detects_daily_frequency(schema_config, clean_dataframe):
    profiler = DataProfiler(schema_config)
    profile = profiler.profile(clean_dataframe)
    assert profile.sampling_frequency == "daily"
    assert profile.time_span_days == 19


def test_profile_empty_dataframe_raises(schema_config):
    profiler = DataProfiler(schema_config)
    with pytest.raises(ProfilingError):
        profiler.profile(pd.DataFrame())


def test_profile_detects_constant_column_anomaly(schema_config, clean_dataframe):
    df = clean_dataframe.copy()
    df["admissions"] = 5  # zero variance
    profiler = DataProfiler(schema_config)
    profile = profiler.profile(df)
    assert any("zero variance" in a for a in profile.potential_anomalies)


def test_profile_markdown_and_json_serializable(schema_config, clean_dataframe):
    profiler = DataProfiler(schema_config)
    profile = profiler.profile(clean_dataframe)
    assert "Data Profiling Report" in profile.to_markdown()
    d = profile.to_dict()
    assert d["shape"]["rows"] == 20


def test_metadata_generation_and_save(tmp_path: Path, clean_dataframe):
    generator = MetadataGenerator(pipeline_version="1.0.0")
    metadata = generator.generate(clean_dataframe, source_file_checksum="abc123")
    assert metadata.row_count == 20
    assert metadata.pipeline_version == "1.0.0"
    assert metadata.dataset_version  # non-empty

    out_path = tmp_path / "metadata.json"
    saved_path = generator.save(metadata, out_path)
    assert saved_path.exists()


def test_metadata_checksum_is_deterministic(clean_dataframe):
    generator = MetadataGenerator(pipeline_version="1.0.0")
    m1 = generator.generate(clean_dataframe, source_file_checksum="abc123")
    m2 = generator.generate(clean_dataframe, source_file_checksum="abc123")
    assert m1.content_checksum == m2.content_checksum
