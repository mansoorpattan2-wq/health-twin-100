# HealthTwin AI — Frontend-to-Backend API Integration Spec (Phase 0.6)

All dashboard operations route cleanly through [`dashboard/api_client.py`](../dashboard/api_client.py) (`HealthTwinAPIClient`) to FastAPI `/api/v1/*`:

| Category | FastAPI Endpoints Consumed | Caching & Handling |
| :--- | :--- | :--- |
| **System & Auth** | `GET /health`, `/readiness`, `/version`, `/model-status`, `/users/me`, `/users` (`ADMIN`), `/audit-logs` (`ADMIN`); `POST /auth/login`, `/auth/register`, `/auth/refresh`, `/auth/logout` | Uncached telemetry (`15–20s` timeout); automatic single-retry `/auth/refresh` on `401` expiry; zero tokens/secrets logged or persisted to disk. |
| **Domain & History** | `GET /uac/domain`, `/uac/quality`, `/uac/history/{metric}`, `/uac/champions`, `/uac/benchmarks` | `@st.cache_data(ttl=120)` keyed by `sha256(access_token)[:12]`. |
| **Forecast & ExplainX** | `GET /uac/forecast/{target}` (`ANALYST+`), `/uac/explain/{target}` (`ANALYST+`), `/uac/diagnostics/{target}` (`ANALYST+`) | Called for `ANALYST+` users; `VIEWER` accounts seamlessly read summary drivers/bounds via `/uac/decision-insights/{target}` cleanly without HTTP 403 crashes. |
| **Reliability & Drift** | `GET /uac/reliability`, `/uac/reliability/{target}`, `/uac/interval-calibration/{target}`, `/uac/drift`, `/uac/regimes` | `@st.cache_data(ttl=120)` role-keyed cache; manual sidebar **Refresh** button clears cache cleanly. |
| **Decision & Scenarios** | `GET /uac/decision-insights`, `/uac/decision-insights/{target}`, `/uac/decision-summary`, `GET /uac/scenarios`, `GET /uac/scenarios/{id}`; `POST /uac/scenarios` (`ANALYST+`), `POST /uac/scenarios/compare` (`ANALYST+`) | Scenario mutations invalidate stale view state on next fetch and log server-side audit events (`uac.scenario.create:*`, `uac.scenario.compare:*`). |
| **Executive PDF Export** | `GET /api/v1/uac/reports/pdf` (`VIEWER+`, audited `uac.reports.pdf:*`) | Streams binary `application/pdf` directly to Streamlit's `st.download_button`. |
