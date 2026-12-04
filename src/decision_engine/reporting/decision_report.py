"""
Decision Report Generator (Module 10).

Design rationale
-----------------
Assembles every prior module's already-computed output into one
narrative document — the same "reporting is synthesis, not analysis"
principle used in every previous phase's report generator. Markdown is
canonical; JSON is the parallel machine-readable export (and doubles as
the raw payload the Dashboard Data API, Module 11, restructures for
frontend consumption); both satisfy "PDF-ready structured content"
without a PDF dependency.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class DecisionReportSections:
    executive_summary: str
    forecast_summary: str
    capacity_overview: str
    risk_assessment: str
    operational_recommendations: str
    priority_actions: str
    confidence_analysis: str
    resource_planning: str
    early_warnings: str
    policy_evaluation: str
    responsible_ai_notes: str
    future_monitoring_recommendations: str


class DecisionReportGenerator:
    """Assembles every Phase 6 module's output into one Markdown + JSON decision report."""

    def generate_markdown(self, sections: DecisionReportSections, run_id: str, pipeline_version: str) -> str:
        generated_at = datetime.now(timezone.utc).isoformat()
        return "\n".join([
            "# HealthTwin AI — Decision Intelligence Report", "",
            f"*Generated: {generated_at} | Run ID: {run_id} | Pipeline version: {pipeline_version}*", "",
            "## Executive Summary", "", sections.executive_summary, "",
            "## Forecast Summary", "", sections.forecast_summary, "",
            "## Capacity Overview", "", sections.capacity_overview, "",
            "## Risk Assessment", "", sections.risk_assessment, "",
            "## Operational Recommendations", "", sections.operational_recommendations, "",
            "## Priority Actions", "", sections.priority_actions, "",
            "## Confidence Analysis", "", sections.confidence_analysis, "",
            "## Resource Planning", "", sections.resource_planning, "",
            "## Early Warnings", "", sections.early_warnings, "",
            "## Policy Evaluation", "", sections.policy_evaluation, "",
            "## Responsible AI Notes", "", sections.responsible_ai_notes, "",
            "## Future Monitoring Recommendations", "", sections.future_monitoring_recommendations, "",
        ])

    def generate_json(self, sections: DecisionReportSections, run_id: str, pipeline_version: str) -> dict:
        return {"run_id": run_id, "pipeline_version": pipeline_version, "generated_at": datetime.now(timezone.utc).isoformat(), "sections": sections.__dict__}

    def save(self, sections: DecisionReportSections, run_id: str, pipeline_version: str, output_dir: str | Path) -> dict[str, str]:
        output_dir = Path(output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            md_path, json_path = output_dir / "decision_report.md", output_dir / "decision_report.json"
            md_path.write_text(self.generate_markdown(sections, run_id, pipeline_version), encoding="utf-8")
            json_path.write_text(json.dumps(self.generate_json(sections, run_id, pipeline_version), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise HealthTwinError(f"Failed to write decision report to {output_dir}: {exc}") from exc
        return {"markdown": str(md_path), "json": str(json_path)}
