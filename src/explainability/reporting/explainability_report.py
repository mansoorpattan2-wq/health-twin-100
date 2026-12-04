"""
Explainability Report Generator (Module 10).

Design rationale
-----------------
Assembles every prior module's already-computed output into one
narrative document — the same "reporting is synthesis, not analysis"
principle used in every previous phase's report generator. Markdown is
canonical; JSON is the parallel machine-readable export; both together
satisfy "PDF-ready structured content" without a PDF-rendering dependency.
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
class ExplainabilityReportSections:
    executive_summary: str
    champion_model_explanation: str
    global_drivers: str
    local_prediction_analysis: str
    interaction_findings: str
    sensitivity_analysis: str
    counterfactual_examples: str
    drift_assessment: str
    trust_score: str
    responsible_ai_notes: str
    operational_interpretation: str
    limitations: str
    future_work: str


class ExplainabilityReportGenerator:
    """Assembles every Phase 5 module's output into one Markdown + JSON explainability report."""

    def generate_markdown(self, sections: ExplainabilityReportSections, run_id: str, pipeline_version: str) -> str:
        generated_at = datetime.now(timezone.utc).isoformat()
        return "\n".join([
            "# HealthTwin AI — ExplainX AI Explainability Report", "",
            f"*Generated: {generated_at} | Run ID: {run_id} | Pipeline version: {pipeline_version}*", "",
            "## Executive Summary", "", sections.executive_summary, "",
            "## Champion Model Explanation", "", sections.champion_model_explanation, "",
            "## Global Drivers", "", sections.global_drivers, "",
            "## Local Prediction Analysis", "", sections.local_prediction_analysis, "",
            "## Interaction Findings", "", sections.interaction_findings, "",
            "## Sensitivity Analysis", "", sections.sensitivity_analysis, "",
            "## Counterfactual Examples", "", sections.counterfactual_examples, "",
            "## Drift Assessment", "", sections.drift_assessment, "",
            "## Trust Score", "", sections.trust_score, "",
            "## Responsible AI Notes", "", sections.responsible_ai_notes, "",
            "## Operational Interpretation", "", sections.operational_interpretation, "",
            "## Limitations", "", sections.limitations, "",
            "## Future Work", "", sections.future_work, "",
        ])

    def generate_json(self, sections: ExplainabilityReportSections, run_id: str, pipeline_version: str) -> dict:
        return {
            "run_id": run_id, "pipeline_version": pipeline_version,
            "generated_at": datetime.now(timezone.utc).isoformat(), "sections": sections.__dict__,
        }

    def save(self, sections: ExplainabilityReportSections, run_id: str, pipeline_version: str, output_dir: str | Path) -> dict[str, str]:
        output_dir = Path(output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            md_path = output_dir / "explainability_report.md"
            json_path = output_dir / "explainability_report.json"
            md_path.write_text(self.generate_markdown(sections, run_id, pipeline_version), encoding="utf-8")
            json_path.write_text(json.dumps(self.generate_json(sections, run_id, pipeline_version), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise HealthTwinError(f"Failed to write explainability report to {output_dir}: {exc}") from exc
        return {"markdown": str(md_path), "json": str(json_path)}
