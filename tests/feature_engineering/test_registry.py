"""Unit tests for the Feature Registry."""

from __future__ import annotations

import pytest

from src.feature_engineering.base.base_generator import FeatureCategory, FeatureDefinition
from src.feature_engineering.registry.feature_registry import FeatureRegistry
from src.utils.exceptions import FeatureRegistryError


def _make_definition(name: str, version: str = "1.0.0") -> FeatureDefinition:
    return FeatureDefinition(
        name=name,
        description="test feature",
        formula="x[t-1]",
        business_meaning="test meaning",
        category=FeatureCategory.LAG,
        data_type="float",
        dependencies=["x"],
        input_columns=["x"],
        output_column=name,
        expected_range=None,
        version=version,
        author="test",
        forecast_horizon_relevance=["7_day"],
        tags=["test"],
    )


def test_register_and_get():
    registry = FeatureRegistry()
    definition = _make_definition("x_lag_1")
    registry.register(definition)
    assert registry.get("x_lag_1").name == "x_lag_1"
    assert len(registry) == 1


def test_register_is_idempotent_for_same_version():
    registry = FeatureRegistry()
    definition = _make_definition("x_lag_1")
    registry.register(definition)
    registry.register(definition)
    assert len(registry) == 1


def test_multiple_versions_kept_as_history():
    registry = FeatureRegistry()
    registry.register(_make_definition("x_lag_1", version="1.0.0"))
    registry.register(_make_definition("x_lag_1", version="1.1.0"))
    assert registry.get("x_lag_1").version == "1.1.0"
    assert registry.get("x_lag_1", version="1.0.0").version == "1.0.0"


def test_get_unregistered_feature_raises():
    registry = FeatureRegistry()
    with pytest.raises(FeatureRegistryError):
        registry.get("does_not_exist")


def test_filter_by_category():
    registry = FeatureRegistry()
    registry.register(_make_definition("x_lag_1"))
    results = registry.filter_by_category("lag")
    assert len(results) == 1


def test_filter_by_tag():
    registry = FeatureRegistry()
    registry.register(_make_definition("x_lag_1"))
    assert len(registry.filter_by_tag("test")) == 1
    assert len(registry.filter_by_tag("nonexistent_tag")) == 0


def test_export_json_and_markdown(tmp_path):
    registry = FeatureRegistry(registry_version="2.0.0")
    registry.register(_make_definition("x_lag_1"))

    json_path = registry.save_json(tmp_path / "registry.json")
    md_path = registry.save_markdown(tmp_path / "registry.md")

    assert json_path.exists()
    assert md_path.exists()
    assert "x_lag_1" in md_path.read_text()

    exported = registry.to_json()
    assert exported["registry_version"] == "2.0.0"
    assert exported["feature_count"] == 1
