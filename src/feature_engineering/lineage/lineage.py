"""
Feature Lineage Engine (Engine 8).

Design rationale
-----------------
Lineage is built directly from the `dependencies` field every
`FeatureDefinition` already carries — no separate manual bookkeeping is
needed. This matters for correctness: if lineage were maintained by hand
in a second place, it would drift from what generators actually compute.
Deriving it mechanically from the registry means lineage is always
accurate to the current registered feature set.

Two export formats are produced from the same graph: Markdown (for
straightforward human reading) and Mermaid (`graph TD` syntax), which
GitHub, most static-site generators, and many internal doc tools render
natively as an actual diagram without extra tooling.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from src.feature_engineering.base.base_generator import FeatureDefinition
from src.utils.exceptions import FeatureLineageError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class LineageGraph:
    edges: list[tuple[str, str]] = field(default_factory=list)  # (source, target)

    def add_definition(self, definition: FeatureDefinition) -> None:
        for dependency in definition.dependencies:
            self.edges.append((dependency, definition.output_column))

    def nodes(self) -> list[str]:
        node_set = set()
        for src, dst in self.edges:
            node_set.add(src)
            node_set.add(dst)
        return sorted(node_set)

    def upstream_of(self, feature_name: str) -> list[str]:
        """All ancestors of a feature, walked transitively."""
        visited: set[str] = set()
        frontier = [feature_name]
        while frontier:
            current = frontier.pop()
            parents = [src for src, dst in self.edges if dst == current]
            for p in parents:
                if p not in visited:
                    visited.add(p)
                    frontier.append(p)
        return sorted(visited)

    def to_markdown(self) -> str:
        lines = ["# Feature Lineage", ""]
        # Group by root source column for readability
        roots = sorted({src for src, _ in self.edges} - {dst for _, dst in self.edges})
        for root in roots:
            lines.append(f"## Lineage from `{root}`")
            lines.append("")
            downstream = sorted({dst for src, dst in self.edges if src == root})
            for d in downstream:
                lines.append(f"- `{root}` → `{d}`")
            lines.append("")
        return "\n".join(lines)

    def to_mermaid(self) -> str:
        lines = ["```mermaid", "graph TD"]
        seen_edges = set()
        for src, dst in self.edges:
            edge_key = (src, dst)
            if edge_key in seen_edges:
                continue
            seen_edges.add(edge_key)
            safe_src = src.replace('"', "'")
            safe_dst = dst.replace('"', "'")
            lines.append(f'    {_safe_id(safe_src)}["{safe_src}"] --> {_safe_id(safe_dst)}["{safe_dst}"]')
        lines.append("```")
        return "\n".join(lines)


def _safe_id(name: str) -> str:
    """Mermaid node IDs cannot contain most punctuation — sanitize while keeping human-readable labels separate."""
    return "n_" + "".join(c if c.isalnum() else "_" for c in name)


class FeatureLineageBuilder:
    """Builds a LineageGraph from a set of registered FeatureDefinitions and exports it."""

    def build(self, definitions: list[FeatureDefinition]) -> LineageGraph:
        graph = LineageGraph()
        for d in definitions:
            graph.add_definition(d)
        return graph

    def save_markdown(self, graph: LineageGraph, path: str | Path) -> Path:
        path = Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(graph.to_markdown(), encoding="utf-8")
        except OSError as exc:
            raise FeatureLineageError(f"Failed to write lineage Markdown to {path}: {exc}") from exc
        return path

    def save_mermaid(self, graph: LineageGraph, path: str | Path) -> Path:
        path = Path(path)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(graph.to_mermaid(), encoding="utf-8")
        except OSError as exc:
            raise FeatureLineageError(f"Failed to write lineage Mermaid diagram to {path}: {exc}") from exc
        return path
