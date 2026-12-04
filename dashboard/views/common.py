"""Bounded Streamlit Caching Layer Over FastAPI REST Client (Phase 0.6)."""

from __future__ import annotations

import hashlib
from typing import Any

import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient


def _tok_key(cli: HealthTwinAPIClient) -> str:
    if not cli.access_token:
        return "anon"
    return hashlib.sha256(cli.access_token.encode("utf-8")).hexdigest()[:12]


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_domain(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_domain()


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_decision_summary(
    _cli_tok: str, base_url: str, access_token: str | None, horizon: int, horizon_type: str
) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_decision_summary(horizon, horizon_type)


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_decision_insights(
    _cli_tok: str, base_url: str, access_token: str | None, horizon: int, horizon_type: str
) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_decision_insights(horizon, horizon_type)


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_history(
    _cli_tok: str, base_url: str, access_token: str | None, metric: str, limit: int
) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_history(metric, limit)


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_reliability(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_reliability()


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_target_reliability(
    _cli_tok: str, base_url: str, access_token: str | None, target: str
) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_target_reliability(target)


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_drift(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_drift()


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_regimes(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_regimes()


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_benchmarks(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_benchmarks()


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_champions(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_champions()


@st.cache_data(ttl=120, show_spinner=False)
def cached_get_interval_cal(
    _cli_tok: str, base_url: str, access_token: str | None, target: str
) -> dict[str, Any]:
    return HealthTwinAPIClient(base_url=base_url, access_token=access_token).get_interval_calibration(target)


def safe_call(fn, *args, fallback: Any = None) -> tuple[Any, APIClientError | None]:
    try:
        return fn(*args), None
    except APIClientError as exc:
        return fallback, exc
