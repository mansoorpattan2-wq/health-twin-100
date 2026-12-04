"""Unit tests for Feature Versioning, the Feature Store, and Feature Lineage."""

from __future__ import annotations

import pandas as pd
import pytest

from src.feature_engineering.base.base_generator import FeatureCategory, FeatureDefinition
from src.feature_engineering.lineage.lineage import FeatureLineageBuilder
from src.feature_engineering.store.feature_store import FeatureStore
from src.feature_engineering.versioning.feature_versioning import FeatureVersioning
from src.utils.exceptions import FeatureStoreError


def _make_definition(name: str, output_col: str, dependencies: list[str]) -> FeatureDefinition:
    return FeatureDefinition(
        name=name, description="d", formula="f", business_meaning="b",
        category=FeatureCategory.LAG, data_type="float", dependencies=dependencies,
        input_columns=dependencies, output_column=output_col, expected_range=None,
        version="1.0.0", author="test", forecast_horizon_relevance=["7_day"], tags=[],
    )


def test_feature_versioning_deterministic_checksum(sample_timeseries_df):
    versioning = FeatureVersioning(pipeline_version="1.0.0", registry_version="1.0.0")
    m1 = versioning.generate(sample_timeseries_df, ["admissions"], source_dataset_version="v1")
    m2 = versioning.generate(sample_timeseries_df, ["admissions"], source_dataset_version="v1")
    assert m1.checksum == m2.checksum
    assert m1.registry_version == "1.0.0"
    assert m1.source_dataset_version == "v1"


def test_feature_versioning_save(tmp_path, sample_timeseries_df):
    versioning = FeatureVersioning("1.0.0", "1.0.0")
    metadata = versioning.generate(sample_timeseries_df, ["admissions"], "v1")
    path = versioning.save(metadata, tmp_path / "meta.json")
    assert path.exists()


def test_feature_store_save_and_load_latest(tmp_path, sample_timeseries_df):
    store = FeatureStore(tmp_path / "store")
    versioning = FeatureVersioning("1.0.0", "1.0.0")
    metadata = versioning.generate(sample_timeseries_df, ["admissions"], "v1")

    store.save(sample_timeseries_df, metadata)
    loaded_df, loaded_metadata = store.load_latest()

    assert len(loaded_df) == len(sample_timeseries_df)
    assert loaded_metadata.version_id == metadata.version_id


def test_feature_store_load_specific_version(tmp_path, sample_timeseries_df):
    store = FeatureStore(tmp_path / "store")
    versioning = FeatureVersioning("1.0.0", "1.0.0")
    metadata = versioning.generate(sample_timeseries_df, ["admissions"], "v1")
    store.save(sample_timeseries_df, metadata)

    loaded_df, loaded_metadata = store.load_version(metadata.version_id)
    assert loaded_metadata.checksum == metadata.checksum


def test_feature_store_missing_version_raises(tmp_path):
    store = FeatureStore(tmp_path / "store")
    with pytest.raises(FeatureStoreError):
        store.load_version("nonexistent-version")


def test_feature_store_load_latest_with_no_saves_raises(tmp_path):
    store = FeatureStore(tmp_path / "empty_store")
    with pytest.raises(FeatureStoreError):
        store.load_latest()


def test_feature_store_list_versions(tmp_path, sample_timeseries_df):
    store = FeatureStore(tmp_path / "store")
    versioning = FeatureVersioning("1.0.0", "1.0.0")
    m1 = versioning.generate(sample_timeseries_df, ["admissions"], "v1")
    store.save(sample_timeseries_df, m1)
    versions = store.list_versions()
    assert m1.version_id in versions


def test_lineage_builds_edges_from_definitions():
    definitions = [
        _make_definition("admissions_lag_7", "admissions_lag_7", ["admissions"]),
        _make_definition("admissions_rolling_7_mean", "admissions_rolling_7_mean", ["admissions"]),
    ]
    builder = FeatureLineageBuilder()
    graph = builder.build(definitions)
    assert ("admissions", "admissions_lag_7") in graph.edges
    assert ("admissions", "admissions_rolling_7_mean") in graph.edges


def test_lineage_upstream_of_transitive():
    definitions = [
        _make_definition("a_to_b", "b", ["a"]),
        _make_definition("b_to_c", "c", ["b"]),
    ]
    builder = FeatureLineageBuilder()
    graph = builder.build(definitions)
    assert graph.upstream_of("c") == ["a", "b"]


def test_lineage_markdown_and_mermaid_export(tmp_path):
    definitions = [_make_definition("admissions_lag_7", "admissions_lag_7", ["admissions"])]
    builder = FeatureLineageBuilder()
    graph = builder.build(definitions)
    md_path = builder.save_markdown(graph, tmp_path / "lineage.md")
    mermaid_path = builder.save_mermaid(graph, tmp_path / "lineage.mmd")
    assert md_path.exists()
    assert mermaid_path.exists()
    assert "graph TD" in mermaid_path.read_text()
