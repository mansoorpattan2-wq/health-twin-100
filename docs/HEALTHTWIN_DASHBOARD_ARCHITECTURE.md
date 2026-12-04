# HealthTwin AI — Operational Intelligence Dashboard Architecture (Phase 0.6)

**Entrypoint:** [`dashboard/app.py`](../dashboard/app.py) (`streamlit run dashboard/app.py`)  
**Configuration:** [`.streamlit/config.toml`](../.streamlit/config.toml) & [`dashboard/requirements-dashboard.txt`](../dashboard/requirements-dashboard.txt)

---

## 1. Thin Presentation Boundary

The Streamlit layer maintains strict Clean Architecture separation:
- **Zero ML / Statistical Computation in Frontend:** Never loads `.joblib` models, never imports `src/uac/*`, and never computes forecasts, SHAP values, reliability composites, or scenario math locally. All state originates from the versioned FastAPI v1 backend.
- **Module Organization (`dashboard/`):**
  - `app.py`: Session bootstrap, JWT verification/refresh, top Mission Control Command Bar & 8 pill navigation buttons across Screens `01–08`, sidebar quick target/horizon/motion context, and explicit cache clearing.
  - `api_client.py`: Centralized synchronous `httpx` client (`HealthTwinAPIClient`) supporting configurable `HEALTHTWIN_API_URL`, automatic single-retry refresh on `401`, clean error exceptions (`APIClientError`), and transport injection for testing.
  - `auth.py`: Login + viewer-only registration UI, dev-only quick Demo Login buttons (`Viewer`, `Analyst`, `Admin` via `.env`), RBAC visibility helpers (`role_satisfies`), logout, and session-token refresh.
  - `theme.py` & `components.py`: Mission Control obsidian dark styling + shared Plotly 2D/3D/5-axis Radar chart builders + epistemic/severity badges.
  - `views/common.py`: Role-keyed (`sha256(token)[:12]`) `@st.cache_data(ttl=120)` wrappers backed by a pooled `@st.cache_resource` `httpx.Client` (paired with mtime-validated `_INSIGHTS_CACHE` and `_FORECAST_CACHE` on FastAPI).
  - `views/*.py`: 8 dedicated screen modules (`01` through `08`).

---

## 2. Measured Startup & Screen Render Performance

Measured live via headless Google Chrome Playwright walkthrough (`reports/phase_0_6/ui_review/ui_review_metrics.json`, `1440×900`, `2026-12-04T18:15:46Z`):

| Screen / Transition | Measured Load (ms) | Notes |
| :--- | :---: | :--- |
| `00_login_screen` | `4,571.4 ms` | Initial Streamlit bundle + dev Demo Login bar + health check |
| `01_executive_overview_2d` | `6,001.7 ms` | Parallel cold fetch + Mission Control 3-column workspace & 5-axis Radar (`14,112.3 ms` prior) |
| `02_forecast_explorer` | `2,812.2 ms` | 45-observation zoom + optional 95% band + live `/uac/forecast` (`5,225.1 ms` prior) |
| `03_explainx` | `4,288.2 ms` | Live `/uac/explain/{target}` + readable method badges + SHAP bars (`7,195.8 ms` prior) |
| `04_reliability_intelligence` | `2,482.8 ms` | 5×7 heatmap + 13-model ranking + progress bars (`6,197.7 ms` prior) |
| `05_drift_regime_monitoring` | `2,298.8 ms` | Cached drift alerts + regime/obs-5 tabs (`4,015.0 ms` prior) |
| `06_scenario_simulator` | `7,853.2 ms` | Side-by-side form/output + live `POST /scenarios` SQLite save (`9,745.0 ms` prior) |
| `07_decision_intelligence` | `3,614.7 ms` | Filtered decision signals & evidence-backed review suggestions |
| `08_reports_and_admin` | `17,221.4 ms` | Includes live server-side ReportLab PDF generation (`187,913` bytes) |
