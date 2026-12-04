"""Presentation Layer — FastAPI routes for the HHS UAC operational domain (Phase 0.2)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.orm import Session

from app.application.services.audit_service import AuditService
from app.application.services.uac_services import UACDomainService
from app.domain.entities.user import User, UserRole
from app.infrastructure.repositories.sqlalchemy_uac_scenario_repository import (
    SqlAlchemyUACScenarioRepository,
)
from app.presentation.dependencies.deps import get_audit_service, get_db, require_role
from app.presentation.schemas.uac_schemas import (
    UACScenarioCompareRequest,
    UACScenarioCreateRequest,
)

router = APIRouter(prefix="/uac", tags=["UAC Operational Intelligence"])


def _uac_service() -> UACDomainService:
    return UACDomainService()


@router.get("/domain")
def get_uac_domain(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    return svc.get_domain_overview()


@router.get("/quality")
def get_uac_data_quality(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_data_quality()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


@router.get("/research")
def get_uac_research(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_research_diagnostics()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


@router.get("/readiness")
def get_uac_readiness(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_readiness_summary()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


@router.get("/features")
def get_uac_features(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_feature_summary()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


@router.get("/boundaries")
def get_uac_boundaries(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_boundaries()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


@router.get("/history/{metric}")
def get_uac_history(
    metric: str,
    limit: int = Query(90, ge=1, le=720),
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_metric_history(metric=metric, limit=limit)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


@router.get("/champions")
def get_uac_champions(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    return svc.list_champions()


@router.get("/benchmarks")
def get_uac_benchmarks(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_benchmark_overview()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


@router.get("/forecast/{target}")
def get_uac_forecast_status(
    target: str,
    request: Request,
    horizon: int = Query(1, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    user: User = Depends(require_role(UserRole.ANALYST)),
    svc: UACDomainService = Depends(_uac_service),
    audit: AuditService = Depends(get_audit_service),
):
    try:
        payload = svc.get_forecast_status(target=target, horizon=horizon, horizon_type=horizon_type)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc

    audit.log_event(
        user_email=user.email,
        action=f"uac.forecast.serve:{target}:{horizon_type}_{horizon}",
        endpoint=str(request.url.path),
        status_code=status.HTTP_200_OK,
        request_id=getattr(request.state, "request_id", None),
    )
    return payload


# ------------------------------------------------------------------
# Phase 0.4: ExplainX, Reliability, Diagnostics, Drift & Regimes
# ------------------------------------------------------------------


@router.get("/explain/{target}")
def get_uac_explanation(
    target: str,
    request: Request,
    horizon: int = Query(1, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    use_cache: bool = Query(True),
    user: User = Depends(require_role(UserRole.ANALYST)),
    svc: UACDomainService = Depends(_uac_service),
    audit: AuditService = Depends(get_audit_service),
):
    try:
        payload = svc.get_explanation(
            target=target, horizon=horizon, horizon_type=horizon_type, use_cache=use_cache
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Requested UAC explainability artifact unavailable.") from exc

    audit.log_event(
        user_email=user.email,
        action=f"uac.explain.serve:{target}:{horizon_type}_{horizon}",
        endpoint=str(request.url.path),
        status_code=status.HTTP_200_OK,
        request_id=getattr(request.state, "request_id", None),
    )
    return payload


@router.get("/reliability")
def get_uac_reliability_overview(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_reliability_overview()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC reliability report unavailable.") from exc


@router.get("/reliability/{target}")
def get_uac_target_reliability(
    target: str,
    horizon: int | None = Query(None, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_target_reliability(target=target, horizon=horizon, horizon_type=horizon_type)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC target reliability report unavailable.") from exc


@router.get("/diagnostics/{target}")
def get_uac_diagnostics(
    target: str,
    request: Request,
    horizon: int | None = Query(None, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    user: User = Depends(require_role(UserRole.ANALYST)),
    svc: UACDomainService = Depends(_uac_service),
    audit: AuditService = Depends(get_audit_service),
):
    try:
        payload = svc.get_target_diagnostics(target=target, horizon=horizon, horizon_type=horizon_type)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC residual diagnostics unavailable.") from exc

    audit.log_event(
        user_email=user.email,
        action=f"uac.diagnostics.view:{target}:{horizon_type}_{horizon or 'all'}",
        endpoint=str(request.url.path),
        status_code=status.HTTP_200_OK,
        request_id=getattr(request.state, "request_id", None),
    )
    return payload


@router.get("/drift")
def get_uac_drift(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_drift_monitoring()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC drift monitoring report unavailable.") from exc


@router.get("/regimes")
def get_uac_regimes(
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_regime_analysis()
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC regime analysis report unavailable.") from exc


@router.get("/interval-calibration/{target}")
def get_uac_interval_calibration(
    target: str,
    horizon: int | None = Query(None, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_interval_calibration(target=target, horizon=horizon, horizon_type=horizon_type)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC interval calibration report unavailable.") from exc


# ------------------------------------------------------------------
# Phase 0.5: Decision Intelligence & Scenario Simulation
# ------------------------------------------------------------------


@router.get("/decision-insights")
def get_uac_decision_insights(
    horizon: int = Query(1, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_decision_insights(horizon=horizon, horizon_type=horizon_type)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC processed data or model artifacts unavailable.") from exc


@router.get("/decision-insights/{target}")
def get_uac_target_decision_insights(
    target: str,
    horizon: int = Query(1, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_target_decision_insights(target=target, horizon=horizon, horizon_type=horizon_type)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC processed data or model artifacts unavailable.") from exc


@router.get("/decision-summary")
def get_uac_decision_summary(
    horizon: int = Query(1, ge=1, le=30),
    horizon_type: str = Query("obs", pattern="^(obs|cal)$"),
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
):
    try:
        return svc.get_decision_summary(horizon=horizon, horizon_type=horizon_type)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "UAC processed data or model artifacts unavailable.") from exc


@router.post("/scenarios", status_code=status.HTTP_201_CREATED)
def create_uac_scenario(
    req: UACScenarioCreateRequest,
    request: Request,
    user: User = Depends(require_role(UserRole.ANALYST)),
    svc: UACDomainService = Depends(_uac_service),
    db: Session = Depends(get_db),
    audit: AuditService = Depends(get_audit_service),
):
    repo = SqlAlchemyUACScenarioRepository(db)
    try:
        payload = svc.create_and_persist_scenario(
            req_data=req.model_dump(),
            created_by=user.email,
            scenario_repo=repo,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Baseline forecast data unavailable.") from exc

    audit.log_event(
        user_email=user.email,
        action=f"uac.scenario.create:{payload['scenario_id']}:{payload['scenario_type']}",
        endpoint=str(request.url.path),
        status_code=status.HTTP_201_CREATED,
        request_id=getattr(request.state, "request_id", None),
    )
    return payload


@router.get("/scenarios")
def list_uac_scenarios(
    limit: int = Query(50, ge=1, le=200),
    target: str | None = Query(None),
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
    db: Session = Depends(get_db),
):
    repo = SqlAlchemyUACScenarioRepository(db)
    try:
        return svc.list_scenarios(scenario_repo=repo, limit=limit, target=target)
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc


@router.post("/scenarios/compare")
def compare_uac_scenarios(
    req: UACScenarioCompareRequest,
    request: Request,
    user: User = Depends(require_role(UserRole.ANALYST)),
    svc: UACDomainService = Depends(_uac_service),
    db: Session = Depends(get_db),
    audit: AuditService = Depends(get_audit_service),
):
    repo = SqlAlchemyUACScenarioRepository(db)
    inline = [s.model_dump() for s in req.scenarios] if req.scenarios else None
    try:
        result = svc.compare_scenarios(
            scenario_ids=req.scenario_ids,
            inline_requests=inline,
            created_by=user.email,
            scenario_repo=repo,
        )
    except KeyError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc

    audit.log_event(
        user_email=user.email,
        action=f"uac.scenario.compare:{result['comparison_id']}:n={result['scenario_count']}",
        endpoint=str(request.url.path),
        status_code=status.HTTP_200_OK,
        request_id=getattr(request.state, "request_id", None),
    )
    return result


@router.get("/scenarios/{scenario_id}")
def get_uac_scenario(
    scenario_id: str,
    _user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
    db: Session = Depends(get_db),
):
    repo = SqlAlchemyUACScenarioRepository(db)
    try:
        return svc.get_scenario(scenario_id=scenario_id, scenario_repo=repo)
    except KeyError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc


# ------------------------------------------------------------------
# Phase 0.6: Executive & Operational PDF Reporting
# ------------------------------------------------------------------


@router.get("/reports/pdf")
def download_uac_pdf_report(
    request: Request,
    report_type: str = Query(
        "executive",
        pattern="^(executive|forecast_summary|reliability|drift_regime|scenario_comparison|target_focus)$",
    ),
    target: str | None = Query(None),
    horizon_key: str = Query("cal_7d"),
    date_start: str | None = Query(None),
    date_end: str | None = Query(None),
    user: User = Depends(require_role(UserRole.VIEWER)),
    svc: UACDomainService = Depends(_uac_service),
    db: Session = Depends(get_db),
    audit: AuditService = Depends(get_audit_service),
):
    repo = SqlAlchemyUACScenarioRepository(db)
    try:
        pdf_bytes = svc.generate_pdf_report(
            report_type=report_type,
            target=target,
            horizon_key=horizon_key,
            date_start=date_start,
            date_end=date_end,
            scenario_repo=repo,
            generated_by=user.email,
        )
    except ValueError as exc:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    except FileNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Required UAC reporting artifacts unavailable.") from exc

    audit.log_event(
        user_email=user.email,
        action=f"uac.reports.pdf:{report_type}:{target or 'all'}",
        endpoint=str(request.url.path),
        status_code=status.HTTP_200_OK,
        request_id=getattr(request.state, "request_id", None),
    )
    fname = f"healthtwin_uac_{report_type}_{target or 'all'}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{fname}"'},
    )
