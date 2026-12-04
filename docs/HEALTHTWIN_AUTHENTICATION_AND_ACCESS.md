# HealthTwin AI — Authentication & Role-Based Access Specification (Phase 0.6)

Implemented in [`dashboard/auth.py`](../dashboard/auth.py) backed exclusively by FastAPI JWT + RBAC endpoints.

---

## 1. Security Model & Non-Frontend Authority

- **Backend as Single Authority:** Frontend `has_role()` only improves UX visibility (e.g., disabling scenario creation submit buttons for `viewer` with an explicit explanation). All security boundaries remain enforced server-side by FastAPI `require_role(...)`.
- **Viewer-Only Registration:** Public Sign-Up tab always submits `"role": "viewer"`; elevated roles require administrator assignment via `PUT /api/v1/users/{email}/role`.
- **Token Hygiene:** Access and refresh tokens stay strictly in memory (`st.session_state`), never written to disk, never printed in logs or exception traces, and discarded cleanly on `/auth/logout`. On `401`, `HealthTwinAPIClient` transparently executes one `POST /api/v1/auth/refresh` before returning to the Login Screen cleanly.

---

## 2. Capability Matrix Across Roles

| Capability / Screen | `viewer` | `analyst` | `healthcare_manager` | `administrator` |
| :--- | :---: | :---: | :---: | :---: |
| Executive Overview, Forecast Explorer, Reliability, Drift/Regimes, Decision Intelligence | Yes (Read) | Yes | Yes | Yes |
| ExplainX & Residual Diagnostics Live Compute (`/uac/explain`, `/uac/diagnostics`) | Summary Provenance | Full Live Endpoint | Full Live Endpoint | Full Live Endpoint |
| Scenario Simulator Create, Save & Compare (`/uac/scenarios`, `/compare`) | Read Saved Only | Full Create & Compare | Full Create & Compare | Full Create & Compare |
| Executive PDF Report Download (`GET /uac/reports/pdf`) | Yes | Yes | Yes | Yes |
| User Directory & System Audit Trail (`GET /users`, `/audit-logs`) | No | No | No | Yes |
