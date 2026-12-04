"""Presentation Layer — ML-facing routes. Every route delegates to an application service; no
route ever imports src/ (Phase 1-7) modules directly, preserving the Clean Architecture boundary."""
from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.application.services.audit_service import AuditService
from app.application.services.ml_services import (
    DecisionService, ExplainabilityService, ForecastService, HealthService, ReportService, ServiceError, SimulationService,
)
from app.domain.entities.user import User, UserRole
from app.presentation.dependencies.deps import get_audit_service, require_role
from app.presentation.schemas.ml_schemas import ScenarioCompareRequest, ScenarioRunRequest

router = APIRouter()

_forecast_service = ForecastService()
_explain_service = ExplainabilityService()
_decision_service = DecisionService()
_simulation_service = SimulationService()
_report_service = ReportService()
_health_service = HealthService()


def _handle(fn, *args):
    try:
        return fn(*args)
    except ServiceError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, f"Upstream ML pipeline output unavailable: {exc}") from exc


def _audit_handle(audit: AuditService, request: Request, user: User, action: str, fn, *args):
    req_id = getattr(request.state, "request_id", "unknown")
    try:
        result = fn(*args)
    except ServiceError as exc:
        audit.log_event(user_email=user.email, action=f"{action}.invalid", endpoint=request.url.path, status_code=400, request_id=req_id)
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        audit.log_event(user_email=user.email, action=f"{action}.unavailable", endpoint=request.url.path, status_code=503, request_id=req_id)
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, f"Upstream ML pipeline output unavailable: {exc}") from exc
    audit.log_event(user_email=user.email, action=action, endpoint=request.url.path, status_code=200, request_id=req_id)
    return result


# --- Forecast (Module 4) ---
@router.get("/forecast/{metric}", summary="Generate a forward-looking forecast using Phase 4's champion model", tags=["forecast"])
def get_forecast(
    metric: str,
    request: Request,
    horizon: int = 7,
    user: User = Depends(require_role(UserRole.VIEWER)),
    audit: AuditService = Depends(get_audit_service),
):
    return _audit_handle(audit, request, user, f"forecast.generate:{metric}", _forecast_service.generate, metric, horizon)


@router.get("/forecast/champion/metadata", summary="Champion model metadata from Phase 4", tags=["forecast"])
def get_champion(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_forecast_service.champion_metadata)


@router.get("/forecast/{metric}/history", summary="Historical values for a metric", tags=["forecast"])
def get_history(metric: str, limit: int = 30, _: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_forecast_service.history, metric, limit)


# --- Explainability (Module 5) ---
@router.get("/explainability/global", summary="Global SHAP feature importance (Phase 5)", tags=["explainability"])
def get_global_explanation(_: User = Depends(require_role(UserRole.ANALYST))):
    return _handle(_explain_service.global_explanation)


@router.get("/explainability/local", summary="Local (per-prediction) SHAP explanations", tags=["explainability"])
def get_local_explanations(_: User = Depends(require_role(UserRole.ANALYST))):
    return _handle(_explain_service.local_explanations)


@router.get("/explainability/trust", summary="Trust Score report", tags=["explainability"])
def get_trust(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_explain_service.trust_report)


@router.get("/explainability/drift", summary="Feature/prediction drift report", tags=["explainability"])
def get_drift(_: User = Depends(require_role(UserRole.ANALYST))):
    return _handle(_explain_service.drift_report)


@router.get("/explainability/sensitivity", summary="Sensitivity analysis report", tags=["explainability"])
def get_sensitivity(_: User = Depends(require_role(UserRole.ANALYST))):
    return _handle(_explain_service.sensitivity_report)


@router.get("/explainability/responsible-ai", summary="Responsible AI checks report", tags=["explainability"])
def get_responsible_ai(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_explain_service.responsible_ai_report)


# --- Decision (Module 6) ---
@router.get("/decision/capacity", summary="Capacity Intelligence report (Phase 6)", tags=["decision"])
def get_capacity(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_decision_service.capacity)


@router.get("/decision/risk", summary="Risk assessment report", tags=["decision"])
def get_risk(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_decision_service.risk)


@router.get("/decision/recommendations", summary="Prioritized operational recommendations", tags=["decision"])
def get_recommendations(_: User = Depends(require_role(UserRole.HEALTHCARE_MANAGER))):
    return _handle(_decision_service.recommendations)


@router.get("/decision/alerts", summary="Active early-warning alerts", tags=["decision"])
def get_alerts(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_decision_service.alerts)


@router.get("/decision/policies", summary="Policy evaluation results", tags=["decision"])
def get_policies(_: User = Depends(require_role(UserRole.HEALTHCARE_MANAGER))):
    return _handle(_decision_service.policies)


@router.get("/decision/confidence", summary="Decision Confidence Score", tags=["decision"])
def get_confidence(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_decision_service.confidence)


# --- Digital Twin (Module 7) ---
@router.get("/simulation/templates", summary="List built-in scenario templates (Phase 7)", tags=["simulation"])
def list_templates(_: User = Depends(require_role(UserRole.VIEWER))):
    return _handle(_simulation_service.list_templates)


@router.post("/simulation/templates/{template_name}/run", summary="Run a built-in scenario template", tags=["simulation"])
def run_template(
    template_name: str,
    request: Request,
    user: User = Depends(require_role(UserRole.ANALYST)),
    audit: AuditService = Depends(get_audit_service),
):
    return _audit_handle(audit, request, user, f"simulation.run_template:{template_name}", _simulation_service.run_template, template_name)


@router.post("/simulation/run", summary="Run a custom scenario", tags=["simulation"])
def run_custom_scenario(
    body: ScenarioRunRequest,
    request: Request,
    user: User = Depends(require_role(UserRole.ANALYST)),
    audit: AuditService = Depends(get_audit_service),
):
    return _audit_handle(audit, request, user, f"simulation.run_custom:{body.name}", _simulation_service.run_custom, body.model_dump())


@router.post("/simulation/compare", summary="Compare baseline against multiple scenario templates", tags=["simulation"])
def compare_scenarios(
    body: ScenarioCompareRequest,
    request: Request,
    user: User = Depends(require_role(UserRole.ANALYST)),
    audit: AuditService = Depends(get_audit_service),
):
    return _audit_handle(audit, request, user, "simulation.compare", _simulation_service.compare, body.template_names)


# --- Reports (Module 8) ---
@router.get("/reports/executive", summary="Digital Twin executive report data (Phase 7)", tags=["reports"])
def get_executive_report(
    request: Request,
    user: User = Depends(require_role(UserRole.HEALTHCARE_MANAGER)),
    audit: AuditService = Depends(get_audit_service),
):
    return _audit_handle(audit, request, user, "reports.executive", _report_service.executive_report)


@router.get("/reports/decision", summary="Decision Intelligence report data (Phase 6)", tags=["reports"])
def get_decision_report(
    request: Request,
    user: User = Depends(require_role(UserRole.HEALTHCARE_MANAGER)),
    audit: AuditService = Depends(get_audit_service),
):
    return _audit_handle(audit, request, user, "reports.decision", _report_service.decision_report)


@router.get("/reports/forecast", summary="Forecast Benchmark report data (Phase 4)", tags=["reports"])
def get_forecast_report(
    request: Request,
    user: User = Depends(require_role(UserRole.ANALYST)),
    audit: AuditService = Depends(get_audit_service),
):
    return _audit_handle(audit, request, user, "reports.forecast", _report_service.forecast_report)


# --- System Health (Module 9) — intentionally unauthenticated for uptime monitors ---
@router.get("/health", summary="Liveness check", tags=["health"])
def health():
    return {"status": "ok"}


@router.get("/readiness", summary="Readiness check — verifies upstream ML pipeline outputs are reachable", tags=["health"])
def readiness():
    statuses = _health_service.check_models_status()
    all_ready = all(v == "available" for v in statuses.values())
    return {"ready": all_ready, "components": statuses}


@router.get("/version", summary="API version", tags=["health"])
def version():
    from app.infrastructure.config.settings import settings
    return {"app_name": settings.app_name, "api_version": settings.api_version, "environment": settings.environment}


@router.get("/model-status", summary="Which Phase 1-7 pipeline outputs are currently available", tags=["health"])
def model_status():
    return _health_service.check_models_status()
