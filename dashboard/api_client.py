"""
Centralized FastAPI REST Client for the HealthTwin AI Streamlit Dashboard (Phase 0.6).

Uses FastAPI as the single source of truth without reimplementing forecasting,
ExplainX, reliability, or scenario math inside the frontend. Handles JWT auth,
automatic single-retry refresh on 401 when refresh_token is available, clean
timeouts, and structured error reporting without logging tokens or secrets.
"""

from __future__ import annotations

import os
import threading
from typing import Any, Callable

import httpx

_POOL_LOCK = threading.Lock()
_SHARED_POOLED_CLIENTS: dict[tuple[str, float], httpx.Client] = {}


def _get_pooled_client(base_url: str, timeout: float) -> httpx.Client:
    key = (base_url, float(timeout))
    with _POOL_LOCK:
        cli = _SHARED_POOLED_CLIENTS.get(key)
        if cli is None or cli.is_closed:
            cli = httpx.Client(
                base_url=base_url,
                timeout=httpx.Timeout(timeout, connect=15.0),
                limits=httpx.Limits(max_keepalive_connections=20, max_connections=40, keepalive_expiry=60.0),
            )
            _SHARED_POOLED_CLIENTS[key] = cli
        return cli


class APIClientError(Exception):
    """Structured HTTP or connectivity error surfaced safely to UI views."""

    def __init__(self, status_code: int | None, message: str, is_connection_error: bool = False) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message
        self.is_connection_error = is_connection_error


class HealthTwinAPIClient:
    """Thin, typed synchronous client wrapping HealthTwin AI FastAPI v1 endpoints."""

    def __init__(
        self,
        base_url: str | None = None,
        access_token: str | None = None,
        refresh_token: str | None = None,
        timeout: float = 45.0,
        transport: httpx.BaseTransport | None = None,
        on_token_refresh: Callable[[str, str], None] | None = None,
    ) -> None:
        raw_url = base_url or os.getenv("HEALTHTWIN_API_URL", "http://127.0.0.1:8000")
        self.base_url = raw_url.rstrip("/")
        self.access_token = access_token
        self.refresh_token = refresh_token
        self.timeout = timeout
        self._transport = transport
        self._on_token_refresh = on_token_refresh

    def _headers(self) -> dict[str, str]:
        hdrs = {"Accept": "application/json"}
        if self.access_token:
            hdrs["Authorization"] = f"Bearer {self.access_token}"
        return hdrs

    def _client(self) -> httpx.Client:
        kwargs: dict[str, Any] = {"base_url": self.base_url, "timeout": self.timeout}
        if self._transport is not None:
            kwargs["transport"] = self._transport
        return httpx.Client(**kwargs)

    def _try_refresh_access_token(self) -> bool:
        if not self.refresh_token:
            return False
        try:
            if self._transport is not None:
                with self._client() as cli:
                    resp = cli.post("/api/v1/auth/refresh", json={"refresh_token": self.refresh_token})
            else:
                resp = _get_pooled_client(self.base_url, self.timeout).post(
                    "/api/v1/auth/refresh",
                    json={"refresh_token": self.refresh_token},
                )
            if resp.status_code == 200:
                data = resp.json()
                new_acc = data.get("access_token")
                new_ref = data.get("refresh_token") or self.refresh_token
                if new_acc:
                    self.access_token = new_acc
                    self.refresh_token = new_ref
                    if self._on_token_refresh is not None:
                        self._on_token_refresh(new_acc, new_ref)
                    return True
        except Exception:
            return False
        return False

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
        raw_bytes: bool = False,
        allow_refresh: bool = True,
    ) -> Any:
        req_params = {k: v for k, v in (params or {}).items() if v is not None}
        attempts = 2 if (method.upper() == "GET" and self._transport is None) else 1
        resp: httpx.Response | None = None
        for attempt in range(attempts):
            try:
                if self._transport is not None:
                    with self._client() as cli:
                        resp = cli.request(
                            method,
                            path,
                            headers=self._headers(),
                            params=req_params,
                            json=json_body,
                        )
                else:
                    resp = _get_pooled_client(self.base_url, self.timeout).request(
                        method,
                        path,
                        headers=self._headers(),
                        params=req_params,
                        json=json_body,
                    )
                if resp.status_code in (502, 503, 504) and attempt + 1 < attempts:
                    continue
                break
            except httpx.TimeoutException as exc:
                if attempt + 1 < attempts:
                    continue
                raise APIClientError(None, f"Backend request timed out ({self.timeout:.0f}s).", is_connection_error=True) from exc
            except httpx.RequestError as exc:
                if attempt + 1 < attempts:
                    continue
                raise APIClientError(None, "Backend API unreachable. Verify FastAPI server status.", is_connection_error=True) from exc
        assert resp is not None

        if resp.status_code == 401 and allow_refresh and path != "/api/v1/auth/refresh":
            if self._try_refresh_access_token():
                return self._request(
                    method,
                    path,
                    params=params,
                    json_body=json_body,
                    raw_bytes=raw_bytes,
                    allow_refresh=False,
                )

        if resp.status_code >= 400:
            detail = "Request failed"
            try:
                body = resp.json()
                detail = body.get("detail") or body.get("error") or detail
            except Exception:
                detail = resp.text[:250] or detail
            raise APIClientError(resp.status_code, str(detail), is_connection_error=False)

        if raw_bytes:
            return resp.content
        if resp.status_code == 204:
            return None
        return resp.json()

    # --- Health & System ---
    def health(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/health", allow_refresh=False)

    def readiness(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/readiness", allow_refresh=False)

    def version(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/version", allow_refresh=False)

    def model_status(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/model-status", allow_refresh=False)

    # --- Auth & Users ---
    def login(self, email: str, password: str) -> dict[str, Any]:
        return self._request("POST", "/api/v1/auth/login", json_body={"email": email, "password": password}, allow_refresh=False)

    def firebase_config(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/auth/firebase/config", allow_refresh=False)

    def demo_config(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/auth/demo/config", allow_refresh=False)

    def demo_session(self, role: str = "analyst") -> dict[str, Any]:
        return self._request("POST", "/api/v1/auth/demo-session", json_body={"role": role}, allow_refresh=False)

    def firebase_login(self, email: str, password: str) -> dict[str, Any]:
        return self._request("POST", "/api/v1/auth/firebase/login", json_body={"email": email, "password": password}, allow_refresh=False)

    def firebase_register(self, email: str, password: str, full_name: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/api/v1/auth/firebase/register",
            json_body={"email": email, "password": password, "full_name": full_name, "role": "viewer"},
            allow_refresh=False,
        )

    def firebase_exchange(self, id_token: str, full_name: str | None = None) -> dict[str, Any]:
        return self._request(
            "POST",
            "/api/v1/auth/firebase/exchange",
            json_body={"id_token": id_token, "full_name": full_name},
            allow_refresh=False,
        )

    def register_viewer(self, email: str, password: str, full_name: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/api/v1/auth/register",
            json_body={"email": email, "password": password, "full_name": full_name, "role": "viewer"},
            allow_refresh=False,
        )

    def logout(self, refresh_token: str | None = None) -> None:
        if self.access_token:
            tok_ref = refresh_token if refresh_token is not None else self.refresh_token
            body = {"refresh_token": tok_ref} if tok_ref else None
            try:
                self._request("POST", "/api/v1/auth/logout", json_body=body, allow_refresh=False)
            except APIClientError:
                pass

    def get_me(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/users/me")

    def list_users(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/v1/users")

    def list_audit_logs(self, limit: int = 50) -> list[dict[str, Any]]:
        return self._request("GET", "/api/v1/audit-logs", params={"limit": limit})

    # --- UAC Domain & History (Phase 0.2/0.3) ---
    def get_domain(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/uac/domain")

    def get_quality(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/uac/quality")

    def get_history(self, metric: str, limit: int = 180) -> dict[str, Any]:
        return self._request("GET", f"/api/v1/uac/history/{metric}", params={"limit": limit})

    def get_champions(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/uac/champions")

    def get_benchmarks(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/uac/benchmarks")

    def get_forecast(self, target: str, horizon: int = 1, horizon_type: str = "obs") -> dict[str, Any]:
        return self._request(
            "GET",
            f"/api/v1/uac/forecast/{target}",
            params={"horizon": horizon, "horizon_type": horizon_type},
        )

    # --- ExplainX & Reliability (Phase 0.4) ---
    def get_explain(self, target: str, horizon: int = 1, horizon_type: str = "obs") -> dict[str, Any]:
        return self._request(
            "GET",
            f"/api/v1/uac/explain/{target}",
            params={"horizon": horizon, "horizon_type": horizon_type},
        )

    def get_reliability(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/uac/reliability")

    def get_target_reliability(
        self, target: str, horizon: int | None = None, horizon_type: str = "obs"
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/api/v1/uac/reliability/{target}",
            params={"horizon": horizon, "horizon_type": horizon_type} if horizon is not None else None,
        )

    def get_diagnostics(
        self, target: str, horizon: int | None = None, horizon_type: str = "obs"
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/api/v1/uac/diagnostics/{target}",
            params={"horizon": horizon, "horizon_type": horizon_type} if horizon is not None else None,
        )

    def get_drift(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/uac/drift")

    def get_regimes(self) -> dict[str, Any]:
        return self._request("GET", "/api/v1/uac/regimes")

    def get_interval_calibration(
        self, target: str, horizon: int | None = None, horizon_type: str = "obs"
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/api/v1/uac/interval-calibration/{target}",
            params={"horizon": horizon, "horizon_type": horizon_type} if horizon is not None else None,
        )

    # --- Decision Intelligence, Scenarios & PDF Reporting (Phase 0.5/0.6) ---
    def get_decision_insights(self, horizon: int = 1, horizon_type: str = "obs") -> dict[str, Any]:
        return self._request(
            "GET",
            "/api/v1/uac/decision-insights",
            params={"horizon": horizon, "horizon_type": horizon_type},
        )

    def get_target_decision_insights(
        self, target: str, horizon: int = 1, horizon_type: str = "obs"
    ) -> dict[str, Any]:
        return self._request(
            "GET",
            f"/api/v1/uac/decision-insights/{target}",
            params={"horizon": horizon, "horizon_type": horizon_type},
        )

    def get_decision_summary(self, horizon: int = 1, horizon_type: str = "obs") -> dict[str, Any]:
        return self._request(
            "GET",
            "/api/v1/uac/decision-summary",
            params={"horizon": horizon, "horizon_type": horizon_type},
        )

    def create_scenario(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/v1/uac/scenarios", json_body=payload)

    def list_scenarios(self, limit: int = 50, target: str | None = None) -> dict[str, Any]:
        return self._request(
            "GET",
            "/api/v1/uac/scenarios",
            params={"limit": limit, "target": target},
        )

    def get_scenario(self, scenario_id: str) -> dict[str, Any]:
        return self._request("GET", f"/api/v1/uac/scenarios/{scenario_id}")

    def compare_scenarios(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/v1/uac/scenarios/compare", json_body=payload)

    def download_pdf_report(
        self,
        report_type: str = "executive",
        target: str | None = None,
        horizon_key: str = "cal_7d",
        date_start: str | None = None,
        date_end: str | None = None,
    ) -> bytes:
        return self._request(
            "GET",
            "/api/v1/uac/reports/pdf",
            params={
                "report_type": report_type,
                "target": target,
                "horizon_key": horizon_key,
                "date_start": date_start,
                "date_end": date_end,
            },
            raw_bytes=True,
        )
