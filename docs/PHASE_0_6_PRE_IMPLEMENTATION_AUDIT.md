# HealthTwin AI — Phase 0.6 Pre-Implementation Audit
## Operational Intelligence Dashboard & Executive Reporting

**Audit Date:** 2026-12-04  
**Verified Checkpoint Before Edits:**
- **Git Commit:** `7f6fb733863a937d673f81fa098fe2f931714378` (`feat(uac): implement decision intelligence and scenario simulation`)
- **Working Tree:** Clean (verified via `git status --short`)
- **Recovery Archive:** `healthtwin-ai-phase0.5-recovery.zip` (`48,268,625` bytes, `970` entries, `z.testzip() -> None`)
- **Verified Pre-Phase Tests:** `265 / 265` reported passing (`226` ML/UAC + `39` backend)

---

## 1. Existing Architecture & Backend Capabilities Verified

1. **FastAPI REST API (`backend/app/presentation/api/v1/`):**
   - **Auth & Users (`auth_routes.py`):** `POST /api/v1/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/register` (`VIEWER`-only public registration), `GET /api/v1/users/me`, `GET /api/v1/users` (`ADMIN`), `GET /api/v1/audit-logs` (`ADMIN`).
   - **Health & Provenance (`ml_routes.py`):** Unauthenticated `/api/v1/health`, `/api/v1/readiness`, `/api/v1/version`, `/api/v1/model-status`.
   - **UAC Platform (`uac_routes.py`):**
     - Phase 0.2/0.3: `/uac/domain`, `/uac/quality`, `/uac/research`, `/uac/readiness`, `/uac/features`, `/uac/boundaries`, `/uac/history/{metric}`, `/uac/champions`, `/uac/benchmarks`, `/uac/forecast/{target}` (`ANALYST+`).
     - Phase 0.4: `/uac/explain/{target}` (`ANALYST+`), `/uac/reliability`, `/uac/reliability/{target}`, `/uac/diagnostics/{target}` (`ANALYST+`), `/uac/drift`, `/uac/regimes`, `/uac/interval-calibration/{target}`.
     - Phase 0.5: `/uac/decision-insights`, `/uac/decision-insights/{target}`, `/uac/decision-summary`, `POST /uac/scenarios` (`ANALYST+`, persisted in SQLite `uac_scenarios`), `GET /uac/scenarios`, `GET /uac/scenarios/{scenario_id}`, `POST /uac/scenarios/compare` (`ANALYST+`).
2. **UI Contracts Persisted:**
   - `reports/uac_explainability/uac_dashboard_contracts.json` (`10` ExplainX/reliability/drift contracts)
   - `reports/uac_decision_engine/uac_decision_dashboard_contracts.json` (`8` Decision Intelligence & Scenario contracts)
   - `21` existing research figures across `reports/uac_explainability/figures/` and `reports/uac_decision_engine/figures/` (`13` + `8`).
3. **Frontend & Reporting Gap Audited:**
   - No `dashboard/` directory existed prior to Phase 0.6.
   - Only JSON and Markdown report builders existed; no PDF report generator (`reportlab`) or PDF API download endpoint existed.
   - Installed `streamlit 1.68.0` and `reportlab 5.1.3` alongside existing `plotly` and `httpx` inside `.venv`.

---

## 2. Technology Choices & Design Alignment

- **Frontend Stack:** Streamlit `1.68.0` multi-view institutional terminal + Plotly interactive 2D/3D visualizations (`Plotly 3D` care-load surface/landscape with one-click **2D fallback toggle**), using a centralized `httpx` FastAPI API client (`dashboard/api_client.py`).
- **Visual Identity:** Institutional dark slate palette (`#101F30` deep navy, `#17283A` dark card surface, `#167D83` primary teal, `#D5A45B` muted amber accent, `#E9E7DF` warm ivory text, `#8493A1` muted grey metadata) with tabular numerals, zero neon gradients, clean 1px hairlines, and `prefers-reduced-motion` support.
- **PDF Generation Stack:** Modular `src/uac/pdf_reporting.py` powered by `ReportLab 5.1.3` (zero native OS C-library breakage on Windows), exposed via `GET /api/v1/uac/reports/pdf` (and downloadable directly inside Screen 8).
- **Security Posture:** Backend remains 100% authoritative for JWT validation & RBAC (`VIEWER` read-only vs `ANALYST` explain/diagnostics/scenario creation vs `ADMINISTRATOR` audit logs & user inspection). Frontend never stores raw passwords or exposes filesystem paths/secrets.

---

## 3. Risks & Mitigations

| Risk | Mitigation |
| :--- | :--- |
| RBAC mismatch when `VIEWER` navigates to `/uac/forecast/{target}`, `/uac/explain/{target}`, or `/uac/diagnostics/{target}` | Role-aware UI guards call read-only `VIEWER` endpoints (`/decision-insights`, `/reliability`, `/drift`, `/benchmarks`) for all roles and gracefully show permission notice / enable `ANALYST` live-compute triggers only when authenticated role >= `ANALYST`. |
| Redundant API calls on Streamlit reruns | Bounded `@st.cache_data(ttl=120)` keyed cleanly by role/endpoint/params + explicit manual refresh button. |
| Large base-data bloat or hardcoded demo numbers | Zero hardcoded sample metrics; offline/backend-unavailable states render clean structural warning banners cleanly. |

---

## 4. Planned Sequence

1. Add `src/uac/pdf_reporting.py` (`ReportLab`) + backend endpoint `GET /api/v1/uac/reports/pdf` supporting filtered/executive PDF generation.
2. Build `dashboard/api_client.py`, `dashboard/auth.py`, `dashboard/theme.py`, and `dashboard/components.py` (centralized JWT client, Plotly figure helpers with 2D/3D fallback, epistemic badges separating `Observed` / `Forecast` / `Hypothetical Scenario`).
3. Implement all **8 primary screens** under `dashboard/views/` routed by `dashboard/app.py` (`Executive Overview`, `Forecast Explorer`, `ExplainX`, `Reliability & Model Intelligence`, `Risk, Drift & Regime Monitoring`, `Scenario Simulator`, `Decision Intelligence`, `Reports & Administration`) + `.streamlit/config.toml`.
4. Launch live FastAPI + Streamlit, perform genuine browser walkthrough across login, all 8 screens, role states (`viewer`, `analyst`, `admin`), and capture screenshots in `reports/phase_0_6/ui_review/`.
5. Write comprehensive tests (PDF generator, API client, RBAC/UI `AppTest` screen mapping, backend PDF route, regression compatibility), document all 8 Phase 0.6 docs, update `IMPLEMENTATION_STATUS.md`, commit, and package `healthtwin-ai-phase0.6-recovery.zip`.
