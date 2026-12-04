from __future__ import annotations
import json
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[4]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from app.infrastructure.config.settings import settings


class DiagnosticsNotFoundError(Exception):
    pass


def _load(relative_path: str) -> dict:
    path = _PROJECT_ROOT / relative_path
    if not path.exists():
        raise DiagnosticsNotFoundError(f"{path} not found — has this phase's pipeline been run?")
    return json.loads(path.read_text(encoding="utf-8"))


def load_benchmark_diagnostics() -> dict:
    return _load(settings.benchmark_diagnostics_path)


def load_explainability_diagnostics() -> dict:
    return _load(settings.explainability_diagnostics_path)


def load_research_diagnostics() -> dict:
    return _load(settings.research_diagnostics_path)


def load_decision_diagnostics() -> dict:
    return _load(settings.decision_diagnostics_path)


def load_digital_twin_diagnostics() -> dict:
    return _load(settings.digital_twin_diagnostics_path)


def project_root() -> Path:
    return _PROJECT_ROOT
