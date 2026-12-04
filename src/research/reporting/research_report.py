"""
Research Report Generator (Module 13).

Design rationale
-----------------
The report assembles every prior module's already-computed output into
one narrative document — it performs no new analysis of its own, only
synthesis and framing. This mirrors the "reporting is presentation, not
analysis" principle already used in the Visualization Studio, applied to
text instead of charts. Markdown is the canonical export (readable,
diffable, versionable); a parallel JSON export exists for machine
consumption (e.g., a future dashboard); "PDF-ready structured content" is
satisfied by the Markdown itself, since Phase 1's `docx`/`pdf` skills (or
any Markdown-to-PDF renderer) can convert it directly without further
restructuring — this avoids introducing a PDF-rendering dependency into
a research pipeline whose job is analysis, not document production.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

from src.utils.exceptions import ResearchReportError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class ResearchReportSections:
    executive_summary: str
    dataset_overview: str
    trend_findings: str
    seasonality_findings: str
    stationarity_assessment: str
    change_point_analysis: str
    anomaly_summary: str
    correlation_insights: str
    forecast_readiness: str
    strategy_recommendations: str
    operational_risks: str
    limitations: str
    future_work: str


class ResearchReportGenerator:
    """Assembles every ForecastLab AI module's output into one Markdown + JSON research report."""

    def generate_markdown(self, sections: ResearchReportSections, run_id: str, pipeline_version: str) -> str:
        generated_at = datetime.now(timezone.utc).isoformat()
        return "\n".join([
            "# HealthTwin AI — ForecastLab AI Research Report",
            "",
            f"*Generated: {generated_at} | Run ID: {run_id} | Pipeline version: {pipeline_version}*",
            "",
            "## Executive Summary", "", sections.executive_summary, "",
            "## Dataset Overview", "", sections.dataset_overview, "",
            "## Trend Findings", "", sections.trend_findings, "",
            "## Seasonality Findings", "", sections.seasonality_findings, "",
            "## Stationarity Assessment", "", sections.stationarity_assessment, "",
            "## Change Point Analysis", "", sections.change_point_analysis, "",
            "## Anomaly Summary", "", sections.anomaly_summary, "",
            "## Correlation Insights", "", sections.correlation_insights, "",
            "## Forecast Readiness", "", sections.forecast_readiness, "",
            "## Model Strategy Recommendations", "", sections.strategy_recommendations, "",
            "## Operational Risks", "", sections.operational_risks, "",
            "## Limitations", "", sections.limitations, "",
            "## Future Work", "", sections.future_work, "",
        ])

    def generate_json(self, sections: ResearchReportSections, run_id: str, pipeline_version: str) -> dict:
        return {
            "run_id": run_id,
            "pipeline_version": pipeline_version,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "sections": sections.__dict__,
        }

    def save(
        self, sections: ResearchReportSections, run_id: str, pipeline_version: str, output_dir: str | Path
    ) -> dict[str, str]:
        output_dir = Path(output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            md_path = output_dir / "research_report.md"
            json_path = output_dir / "research_report.json"
            md_path.write_text(self.generate_markdown(sections, run_id, pipeline_version), encoding="utf-8")
            json_path.write_text(json.dumps(self.generate_json(sections, run_id, pipeline_version), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise ResearchReportError(f"Failed to write research report to {output_dir}: {exc}") from exc
        return {"markdown": str(md_path), "json": str(json_path)}
