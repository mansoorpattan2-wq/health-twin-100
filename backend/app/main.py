"""Application Foundation (Module 1) — FastAPI application factory, lifecycle, exception handling."""
from __future__ import annotations
import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.application.services.uac_services import prewarm_uac_caches
from app.infrastructure.config.settings import settings, validate_security_configuration
from app.infrastructure.database.session import init_db
from app.infrastructure.security.auth_throttle import AuthThrottleTracker
from app.presentation.api.v1.router import api_v1_router
from app.presentation.middleware.middleware import (
    RateLimitMiddleware, RequestIDMiddleware, RequestSizeLimitMiddleware, SecurityHeadersMiddleware, TimingLoggingMiddleware,
)
from src.utils.logging_config import get_logger

logger = get_logger("backend")


_PREWARM_LOCK = threading.Lock()
_PREWARMED = False


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _PREWARMED
    validate_security_configuration(settings)
    logger.info("HealthTwin AI backend starting up", extra={"environment": settings.environment})
    init_db()
    with _PREWARM_LOCK:
        if not _PREWARMED:
            _PREWARMED = True
            if str(settings.environment or "").strip().lower() == "production":
                threading.Thread(target=prewarm_uac_caches, daemon=True).start()
    yield
    logger.info("HealthTwin AI backend shutting down")


def create_app() -> FastAPI:
    validate_security_configuration(settings)
    app = FastAPI(
        title=settings.app_name,
        version=settings.api_version,
        description=(
            "Production backend exposing HealthTwin AI's Phase 1-7 platform (data engineering, "
            "feature intelligence, forecasting, benchmarking, explainability, decision intelligence, "
            "digital twin simulation) via secure, versioned REST APIs."
        ),
        lifespan=lifespan,
    )
    app.state.auth_throttle = AuthThrottleTracker(
        max_failed_attempts=settings.auth_max_failed_attempts,
        max_lockout_seconds=settings.auth_lockout_seconds,
    )

    app.add_middleware(GZipMiddleware, minimum_size=1000)
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(RequestSizeLimitMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(TimingLoggingMiddleware)
    app.add_middleware(RequestIDMiddleware)

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "http_error",
                "detail": exc.detail,
                "request_id": getattr(request.state, "request_id", None),
            },
            headers=exc.headers,
        )

    @app.exception_handler(ValidationError)
    async def validation_exception_handler(request: Request, exc: ValidationError):
        return JSONResponse(status_code=422, content={
            "error": "validation_error", "detail": str(exc), "request_id": getattr(request.state, "request_id", None),
        })

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled exception: {exc}", extra={"request_id": getattr(request.state, "request_id", None), "path": request.url.path})
        return JSONResponse(status_code=500, content={
            "error": "internal_server_error", "detail": "An unexpected error occurred", "request_id": getattr(request.state, "request_id", None),
        })

    app.include_router(api_v1_router)
    return app


app = create_app()
