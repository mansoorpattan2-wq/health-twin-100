"""Pooled HTTP Client & Bounded Streamlit Caching Layer (Phase 0.6 Fast Path)."""

from __future__ import annotations

import hashlib
from typing import Any

import httpx
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient


def _tok_key(cli: HealthTwinAPIClient) -> str:
    if not cli.access_token:
        return "anon"
    return hashlib.sha256(cli.access_token.encode("utf-8")).hexdigest()[:12]


@st.cache_resource
def _get_shared_http_client(base_url: str) -> httpx.Client:
    return httpx.Client(
        base_url=base_url.rstrip("/"),
        timeout=httpx.Timeout(45.0, connect=15.0),
        limits=httpx.Limits(max_keepalive_connections=20, max_connections=40, keepalive_expiry=60.0),
    )


def _pooled_get(base_url: str, access_token: str | None, path: str, params: dict[str, Any] | None = None) -> Any:
    """Fast pooled GET using keep-alive socket with cold-start retry; raises APIClientError cleanly."""
    hdrs = {"Accept": "application/json"}
    if access_token:
        hdrs["Authorization"] = f"Bearer {access_token}"
    req_params = {k: v for k, v in (params or {}).items() if v is not None}
    resp: httpx.Response | None = None
    for attempt in range(2):
        try:
            resp = _get_shared_http_client(base_url).get(
                path,
                headers=hdrs,
                params=req_params,
            )
            if resp.status_code in (502, 503, 504) and attempt == 0:
                continue
            break
        except httpx.TimeoutException as exc:
            if attempt == 0:
                continue
            raise APIClientError(None, "Backend request timed out.", is_connection_error=True) from exc
        except httpx.RequestError as exc:
            if attempt == 0:
                continue
            raise APIClientError(None, "Backend API unreachable.", is_connection_error=True) from exc
    assert resp is not None

    if resp.status_code >= 400:
        detail = "Request failed"
        try:
            body = resp.json()
            detail = body.get("detail") or body.get("error") or detail
        except Exception:
            detail = resp.text[:200] or detail
        raise APIClientError(resp.status_code, str(detail), is_connection_error=False)
    return resp.json()


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_domain(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/domain")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_decision_summary(
    _cli_tok: str, base_url: str, access_token: str | None, horizon: int, horizon_type: str
) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/decision-summary", {"horizon": horizon, "horizon_type": horizon_type})


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_decision_insights(
    _cli_tok: str, base_url: str, access_token: str | None, horizon: int, horizon_type: str
) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/decision-insights", {"horizon": horizon, "horizon_type": horizon_type})


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_history(
    _cli_tok: str, base_url: str, access_token: str | None, metric: str, limit: int
) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, f"/api/v1/uac/history/{metric}", {"limit": limit})


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_reliability(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/reliability")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_target_reliability(
    _cli_tok: str, base_url: str, access_token: str | None, target: str
) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, f"/api/v1/uac/reliability/{target}")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_drift(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/drift")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_regimes(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/regimes")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_benchmarks(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/benchmarks")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_champions(_cli_tok: str, base_url: str, access_token: str | None) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, "/api/v1/uac/champions")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_interval_cal(
    _cli_tok: str, base_url: str, access_token: str | None, target: str
) -> dict[str, Any]:
    return _pooled_get(base_url, access_token, f"/api/v1/uac/interval-calibration/{target}")


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_explain(
    _cli_tok: str, base_url: str, access_token: str | None, target: str, horizon: int, horizon_type: str
) -> dict[str, Any]:
    return _pooled_get(
        base_url,
        access_token,
        f"/api/v1/uac/explain/{target}",
        {"horizon": horizon, "horizon_type": horizon_type},
    )


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_forecast(
    _cli_tok: str, base_url: str, access_token: str | None, target: str, horizon: int, horizon_type: str
) -> dict[str, Any]:
    return _pooled_get(
        base_url,
        access_token,
        f"/api/v1/uac/forecast/{target}",
        {"horizon": horizon, "horizon_type": horizon_type},
    )


@st.cache_data(ttl=300, show_spinner=False)
def cached_get_diagnostics(
    _cli_tok: str, base_url: str, access_token: str | None, target: str, horizon: int, horizon_type: str
) -> dict[str, Any]:
    return _pooled_get(
        base_url,
        access_token,
        f"/api/v1/uac/diagnostics/{target}",
        {"horizon": horizon, "horizon_type": horizon_type},
    )


def resolve_cached_cli_call(cli: HealthTwinAPIClient, cached_fn, direct_method, *args) -> Any:
    """Use pooled @st.cache_data fast path in live runtime; delegate directly for test stubs."""
    if type(cli) is HealthTwinAPIClient and cli._transport is None:
        return cached_fn(_tok_key(cli), cli.base_url, cli.access_token, *args)
    return direct_method(*args)


def safe_call(fn, *args, fallback: Any = None) -> tuple[Any, APIClientError | None]:
    try:
        return fn(*args), None
    except APIClientError as exc:
        return fallback, exc
