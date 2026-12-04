"""
Feature Registry (Engine 1).

Design rationale
-----------------
The registry is the single source of truth for "what features exist and
what do they mean" — every `FeatureDefinition` produced by every
generator is registered here exactly once. This is what separates a
feature *store* from a folder of CSVs: any consumer (a modeler, an
auditor, a new engineer) can look up any feature by name and get its
formula, business meaning, dependencies, and version without reading
generator source code.

Registration is idempotent per (name, version): re-registering the same
feature at the same version is a no-op (not an error), since pipeline
re-runs on the same generator code will naturally attempt to register the
same definitions again. Registering the same name at a *different*
version is allowed and kept as history — this is what lets the registry
answer "what changed about this feature between v1.0.0 and v1.1.0."
"""

from __future__ import annotations

import json
from pathlib import Path

from src.feature_engineering.base.base_generator import FeatureDefinition
from src.utils.exceptions import FeatureRegistryError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


class FeatureRegistry:
    """In-memory registry of FeatureDefinitions, exportable to JSON and Markdown."""

    def __init__(self, registry_version: str = "1.0.0"):
        self.registry_version = registry_version
        self._definitions: dict[tuple[str, str], FeatureDefinition] = {}

    def register(self, definition: FeatureDefinition) -> None:
        key = (definition.name, definition.version)
        if key in self._definitions:
            logger.info(
                "feature already registered at this version, skipping",
                extra={"feature": definition.name, "version": definition.version},
            )
            return
        self._definitions[key] = definition

    def register_many(self, definitions: list[FeatureDefinition]) -> None:
        for d in definitions:
            self.register(d)

    def get(self, name: str, version: str | None = None) -> FeatureDefinition:
        """Return a feature's definition. If version is omitted, returns the latest registered version."""
        candidates = [d for (n, v), d in self._definitions.items() if n == name]
        if not candidates:
            raise FeatureRegistryError(f"Feature '{name}' is not registered")
        if version is not None:
            match = next((d for d in candidates if d.version == version), None)
            if match is None:
                raise FeatureRegistryError(f"Feature '{name}' has no registered version '{version}'")
            return match
        return sorted(candidates, key=lambda d: d.version)[-1]

    def all_latest(self) -> list[FeatureDefinition]:
        """Return the latest version of every distinct feature name."""
        names = {name for name, _ in self._definitions}
        return [self.get(name) for name in sorted(names)]

    def filter_by_category(self, category: str) -> list[FeatureDefinition]:
        return [d for d in self.all_latest() if d.category.value == category]

    def filter_by_tag(self, tag: str) -> list[FeatureDefinition]:
        return [d for d in self.all_latest() if tag in d.tags]

    def __len__(self) -> int:
        return len(self.all_latest())

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def to_json(self) -> dict:
        return {
            "registry_version": self.registry_version,
            "feature_count": len(self),
            "features": [d.to_dict() for d in self.all_latest()],
        }

    def save_json(self, path: str | Path) -> Path:
        path = Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(self.to_json(), f, indent=2, default=str)
        except OSError as exc:
            raise FeatureRegistryError(f"Failed to write registry JSON to {path}: {exc}") from exc
        return path

    def to_markdown(self) -> str:
        lines = [
            "# Feature Registry",
            "",
            f"- Registry version: {self.registry_version}",
            f"- Total features: {len(self)}",
            "",
        ]
        by_category: dict[str, list[FeatureDefinition]] = {}
        for d in self.all_latest():
            by_category.setdefault(d.category.value, []).append(d)

        for category, defs in sorted(by_category.items()):
            lines.append(f"## {category.replace('_', ' ').title()} ({len(defs)})")
            lines.append("")
            for d in sorted(defs, key=lambda x: x.name):
                lines.append(f"### `{d.name}`")
                lines.append("")
                lines.append(f"- **Description:** {d.description}")
                lines.append(f"- **Formula:** `{d.formula}`")
                lines.append(f"- **Business meaning:** {d.business_meaning}")
                lines.append(f"- **Data type:** {d.data_type}")
                lines.append(f"- **Dependencies:** {', '.join(d.dependencies) or 'none'}")
                lines.append(f"- **Input columns:** {', '.join(d.input_columns)}")
                lines.append(f"- **Output column:** `{d.output_column}`")
                lines.append(
                    f"- **Expected range:** {d.expected_range if d.expected_range else 'unbounded'}"
                )
                lines.append(f"- **Version:** {d.version}")
                lines.append(f"- **Author:** {d.author}")
                lines.append(f"- **Created:** {d.created_at}")
                lines.append(f"- **Forecast horizon relevance:** {', '.join(d.forecast_horizon_relevance)}")
                lines.append(f"- **Tags:** {', '.join(d.tags)}")
                lines.append("")
        return "\n".join(lines)

    def save_markdown(self, path: str | Path) -> Path:
        path = Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(self.to_markdown(), encoding="utf-8")
        except OSError as exc:
            raise FeatureRegistryError(f"Failed to write registry Markdown to {path}: {exc}") from exc
        return path
