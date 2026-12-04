"""
Research Benchmark Report (Module 14).

Design rationale
-----------------
Assembles every prior module's already-computed output into one narrative
document, performing no new analysis — the same "reporting is synthesis,
not analysis" principle used in Phase 3's Research Report Generator.
Markdown is canonical (readable, diffable, versionable); JSON is a
parallel machine-readable export; both together satisfy "PDF-ready
structured content" without introducing a PDF-rendering dependency into
a benchmarking pipeline whose job is evaluation, not document production.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from src.utils.exceptions import ResearchReportError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class BenchmarkReportSections:
    executive_summary: str
    methodology: str
    dataset_used: str
    feature_set: str
    validation_strategy: str
    benchmark_results: str
    champion_model: str
    rejected_models: str
    performance_comparison: str
    operational_interpretation: str
    limitations: str
    future_improvements: str
    deployment_recommendation: str


class BenchmarkReportGenerator:
    """Assembles every Phase 4 module's output into one Markdown + JSON research benchmark report."""

    def generate_markdown(self, sections: BenchmarkReportSections, run_id: str, pipeline_version: str) -> str:
        generated_at = datetime.now(timezone.utc).isoformat()
        return "\n".join([
            "# HealthTwin AI — Forecast Benchmark Suite Report",
            "",
            f"*Generated: {generated_at} | Run ID: {run_id} | Pipeline version: {pipeline_version}*",
            "",
            "## Executive Summary", "", sections.executive_summary, "",
            "## Methodology", "", sections.methodology, "",
            "## Dataset Used", "", sections.dataset_used, "",
            "## Feature Set", "", sections.feature_set, "",
            "## Validation Strategy", "", sections.validation_strategy, "",
            "## Benchmark Results", "", sections.benchmark_results, "",
            "## Champion Model", "", sections.champion_model, "",
            "## Rejected Models", "", sections.rejected_models, "",
            "## Performance Comparison", "", sections.performance_comparison, "",
            "## Operational Interpretation", "", sections.operational_interpretation, "",
            "## Limitations", "", sections.limitations, "",
            "## Future Improvements", "", sections.future_improvements, "",
            "## Deployment Recommendation", "", sections.deployment_recommendation, "",
        ])

    def generate_json(self, sections: BenchmarkReportSections, run_id: str, pipeline_version: str) -> dict:
        return {
            "run_id": run_id, "pipeline_version": pipeline_version,
            "generated_at": datetime.now(timezone.utc).isoformat(), "sections": sections.__dict__,
        }

    def save(self, sections: BenchmarkReportSections, run_id: str, pipeline_version: str, output_dir: str | Path) -> dict[str, str]:
        output_dir = Path(output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            md_path = output_dir / "benchmark_report.md"
            json_path = output_dir / "benchmark_report.json"
            md_path.write_text(self.generate_markdown(sections, run_id, pipeline_version), encoding="utf-8")
            json_path.write_text(json.dumps(self.generate_json(sections, run_id, pipeline_version), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise ResearchReportError(f"Failed to write benchmark report to {output_dir}: {exc}") from exc
        return {"markdown": str(md_path), "json": str(json_path)}
