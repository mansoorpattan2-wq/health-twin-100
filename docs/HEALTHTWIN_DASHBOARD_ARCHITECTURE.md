# HealthTwin AI — Operational Intelligence Dashboard Architecture (Phase 0.6)

**Entrypoint:** [`dashboard/app.py`](../dashboard/app.py) (`streamlit run dashboard/app.py`)  
**Configuration:** [`.streamlit/config.toml`](../.streamlit/config.toml) & [`dashboard/requirements-dashboard.txt`](../dashboard/requirements-dashboard.txt)

---

## 1. Thin Presentation Boundary

The Streamlit layer maintains strict Clean Architecture separation:
- **Zero ML / Statistical Computation in Frontend:** Never loads `.joblib` models, never imports `src/uac/*`, and never computes forecasts, SHAP values, reliability composites, or scenario math locally. All state originates from the versioned FastAPI v1 backend.
- **Module Organization (`dashboard/`):**
  - `app.py`: Session bootstrap, TTL-cached JWT verification/refresh, left-sidebar vertical Mission Control module navigation across Screens `01–08`, slim top Command Bar, reduced-motion toggle, and explicit cache clearing.
  - `api_client.py`: Centralized synchronous `httpx` client (`HealthTwinAPIClient`) with thread-safe pooled keep-alive `httpx.Client` reuse (`max_keepalive_connections=20`), configurable `HEALTHTWIN_API_URL`, automatic single-retry refresh on `401`, clean error exceptions (`APIClientError`), and transport injection for testing.
  - `auth.py`: Login + viewer-only registration UI, dev-only quick Demo Login buttons (`Viewer`, `Analyst`, `Admin` via `.env`), 120s TTL-cached JWT profile checks, RBAC visibility helpers, logout, and session-token refresh.
  - `theme.py` & `components.py`: Mission Control obsidian dark styling + shared Plotly 2D/3D/5-axis Radar chart builders + epistemic/severity badges.
  - `views/common.py`: Role-keyed (`sha256(token)[:12]`) `@st.cache_data(ttl=300)` wrappers (covering domain, insights, forecasts, ExplainX, diagnostics, champions, benchmarks, reliability, drift, regimes, and calibration) backed by pooled HTTP keep-alive and mtime-validated FastAPI artifact/ExplainX/GZip caches.
  - `views/*.py`: 8 dedicated screen modules (`01` through `08`).

---

## 2. Measured Startup & Screen Render Performance

Measured live via headless Google Chrome Playwright walkthrough (`reports/phase_0_6/ui_review/ui_review_metrics.json`, `1440×900`, `2026-12-05T12:01:01Z`, `0` console/runtime errors, `6/6` UX & data-integrity assertions passing):

| Screen / Transition | Measured Load (ms) | Notes |
| :--- | :---: | :--- |
| `00_login_screen` | `3,584.7–10,042.5 ms` | Cold initial Streamlit bundle + parallel health/readiness/version + dev Demo Login bar |
| `01_executive_overview_2d` | `1,336.0 ms` | Parallel cold fetch (`701.8 ms` warm switch) + 3-col separation + Origin/Target markers |
| `02_forecast_explorer` | `2,015.9 ms` | Target-switch verification (`729.2 ms` warm switch) + 460px chart + Raw vs Display Floor interval |
| `03_explainx` | `774.1 ms` | 4-section ExplainX layout + residual diagnostics + collapsed raw JSON (`830.7 ms` warm) |
| `04_reliability_intelligence` | `841.3 ms` | Metric definitions + 5×7 index heatmap + 13-model ranking (`729.2 ms` warm) |
| `05_drift_regime_monitoring` | `812.8 ms` | Comparison periods + measurement cutoff + CRITICAL variable evidence (`715.4 ms` warm) |
| `06_scenario_simulator` | `1,424.6 ms` | Side-by-side form/output + live `POST /scenarios` SQLite save |
| `07_decision_intelligence` | `719.5 ms` | Filtered decision signals & evidence-backed review suggestions |
| `08_reports_and_admin` | `1,551.8 ms` | Parallel admin telemetry + live server-side ReportLab PDF generation |
