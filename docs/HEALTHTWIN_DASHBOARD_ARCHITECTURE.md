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

Measured live via headless Google Chrome Playwright walkthrough (`reports/phase_0_6/ui_review/ui_review_metrics.json`, `1440×900`, `2026-12-05T10:50:00Z`):

| Screen / Transition | Measured Load (ms) | Notes |
| :--- | :---: | :--- |
| `00_login_screen` | `2,507.1 ms` | Initial Streamlit bundle + parallel health/readiness/version + dev Demo Login bar (`4,571.4 ms` prior) |
| `01_executive_overview_2d` | `1,240.4 ms` | Parallel cold fetch (`774.6 ms` warm switch) + 3-column Mission Control workspace (`14,112.3 ms` -> `6,001.7 ms` -> `1,240.4 ms`) |
| `02_forecast_explorer` | `732.4 ms` | Parallel 45-obs zoom + pooled `/uac/forecast` check (`710.2 ms` warm switch) |
| `03_explainx` | `627.2 ms` | Cached pooled `/uac/explain/{target}` (`648.2 ms` warm switch; `7,195.8 ms` -> `4,288.2 ms` -> `627.2 ms`) |
| `04_reliability_intelligence` | `654.7 ms` | Parallel 5×7 heatmap + 13-model ranking (`597.5 ms` warm switch) |
| `05_drift_regime_monitoring` | `681.0 ms` | Parallel drift + regime + cached diagnostics (`680.6 ms` warm switch) |
| `06_scenario_simulator` | `926.3 ms` | Side-by-side form/output + live `POST /scenarios` SQLite save (`9,745.0 ms` -> `7,853.2 ms` -> `926.3 ms`) |
| `07_decision_intelligence` | `671.3 ms` | Cached decision signals & evidence-backed review suggestions |
| `08_reports_and_admin` | `989.5 ms` | Parallel admin telemetry + live server-side ReportLab PDF generation (`17,221.4 ms` -> `989.5 ms`) |
