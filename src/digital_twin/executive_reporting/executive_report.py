"""Executive Report Generator (Module 12) - assembles every module's output into one report. Pure synthesis, no new computation."""
from __future__ import annotations
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from src.utils.exceptions import HealthTwinError
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class ExecutiveReportSections:
    executive_summary: str
    scenario_description: str
    simulation_methodology: str
    forecast_comparison: str
    risk_comparison: str
    capacity_analysis: str
    resource_analysis: str
    cost_analysis: str
    recommendation_comparison: str
    best_scenario: str
    decision_confidence: str
    responsible_ai_notes: str
    limitations: str
    future_monitoring: str


class ExecutiveReportGenerator:
    def generate_markdown(self, s: ExecutiveReportSections, run_id: str, version: str) -> str:
        ts = datetime.now(timezone.utc).isoformat()
        return "\n".join([
            "# HealthTwin AI — Digital Twin Executive Report", "",
            f"*Generated: {ts} | Run ID: {run_id} | Pipeline version: {version}*", "",
            "## Executive Summary", "", s.executive_summary, "",
            "## Scenarios Simulated", "", s.scenario_description, "",
            "## Simulation Methodology", "", s.simulation_methodology, "",
            "## Forecast Comparison", "", s.forecast_comparison, "",
            "## Risk Comparison", "", s.risk_comparison, "",
            "## Capacity Analysis", "", s.capacity_analysis, "",
            "## Resource Analysis", "", s.resource_analysis, "",
            "## Cost Analysis", "", s.cost_analysis, "",
            "## Recommendation Comparison", "", s.recommendation_comparison, "",
            "## Best Scenario", "", s.best_scenario, "",
            "## Decision Confidence", "", s.decision_confidence, "",
            "## Responsible AI Notes", "", s.responsible_ai_notes, "",
            "## Limitations", "", s.limitations, "",
            "## Future Monitoring", "", s.future_monitoring, "",
        ])

    def generate_json(self, s: ExecutiveReportSections, run_id: str, version: str) -> dict:
        return {"run_id": run_id, "pipeline_version": version, "generated_at": datetime.now(timezone.utc).isoformat(), "sections": s.__dict__}

    def save(self, s: ExecutiveReportSections, run_id: str, version: str, output_dir: str | Path) -> dict[str, str]:
        output_dir = Path(output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            md_path, json_path = output_dir / "executive_report.md", output_dir / "executive_report.json"
            md_path.write_text(self.generate_markdown(s, run_id, version), encoding="utf-8")
            json_path.write_text(json.dumps(self.generate_json(s, run_id, version), indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            raise HealthTwinError(f"Failed to write executive report: {exc}") from exc
        return {"markdown": str(md_path), "json": str(json_path)}
