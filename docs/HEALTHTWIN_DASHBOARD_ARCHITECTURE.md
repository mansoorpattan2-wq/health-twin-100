# HealthTwin AI — Operational Intelligence Dashboard Architecture (Phase 0.6)

**Entrypoint:** [`dashboard/app.py`](../dashboard/app.py) (`streamlit run dashboard/app.py`)  
**Configuration:** [`.streamlit/config.toml`](../.streamlit/config.toml) & [`dashboard/requirements-dashboard.txt`](../dashboard/requirements-dashboard.txt)

---

## 1. Thin Presentation Boundary

The Streamlit layer maintains strict Clean Architecture separation:
- **Zero ML / Statistical Computation in Frontend:** Never loads `.joblib` models, never imports `src/uac/*`, and never computes forecasts, SHAP values, reliability composites, or scenario math locally. All state originates from the versioned FastAPI v1 backend.
- **Module Organization (`dashboard/`):**
  - `app.py`: Session bootstrap, JWT verification/refresh, sidebar navigation across Screens `01–08`, reduced-motion toggle, explicit cache clearing.
  - `api_client.py`: Centralized synchronous `httpx` client (`HealthTwinAPIClient`) supporting configurable `HEALTHTWIN_API_URL`, automatic single-retry refresh on `401`, clean error exceptions (`APIClientError`), and transport injection for testing.
  - `auth.py`: Login + viewer-only registration UI, RBAC visibility helpers (`role_satisfies`), logout, and session-token refresh.
  - `theme.py` & `components.py`: Institutional dark styling + shared Plotly 2D/3D chart builders + epistemic/severity badges.
  - `views/common.py`: Role-keyed (`sha256(token)[:12]`) `@st.cache_data(ttl=120)` wrappers.
  - `views/*.py`: 8 dedicated screen modules (`01` through `08`).

---

## 2. Measured Startup & Screen Render Performance

Measured live via headless Google Chrome Playwright walkthrough (`reports/phase_0_6/ui_review/ui_review_metrics.json`, `1440×900`):

| Screen / Transition | Measured Load (ms) | Notes |
| :--- | :---: | :--- |
| `00_login_screen` | `3,446.6 ms` | Cold initial Streamlit bundle + health/readiness check |
| `01_executive_overview_2d` | `14,112.3 ms` | Cold cache warm-up across `cal_7d` + multi-horizon Plotly trajectory |
| `02_forecast_explorer` | `5,225.1 ms` | Full trajectory + interval calibration trace + live `/uac/forecast` probe |
| `03_explainx` | `7,195.8 ms` | Live `/uac/explain/{target}` + Plotly/structural render |
| `04_reliability_intelligence` | `6,197.7 ms` | 5×7 heatmap + 13-model ranking bars |
| `05_drift_regime_monitoring` | `4,015.0 ms` | Cached drift alerts + regime/obs-5 tabs |
| `06_scenario_simulator` | `9,745.0 ms` | Interactive form render + live `POST /scenarios` SQLite save |
| `07_decision_intelligence` | `2,487.7 ms` | Warm-cache instant signal & recommendation cards |
| `08_reports_and_admin` | `12,816.0 ms` | Includes live server-side ReportLab PDF generation (`187,914` bytes) |
