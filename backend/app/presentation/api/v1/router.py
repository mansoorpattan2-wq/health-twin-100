"""Presentation Layer — aggregates every v1 sub-router under one prefix."""
from __future__ import annotations
from fastapi import APIRouter
from app.presentation.api.v1.auth_routes import router as auth_router
from app.presentation.api.v1.ml_routes import router as ml_router
from app.presentation.api.v1.uac_routes import router as uac_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(auth_router)
api_v1_router.include_router(ml_router)
api_v1_router.include_router(uac_router)
