<div align="center">

# HealthTwin AI

### Predictive Forecasting of Care Load & Placement Demand
*Aggregated HHS & CBP Unaccompanied Alien Children (UAC) Operational Intelligence Platform*

[![Live Dashboard](https://img.shields.io/badge/Live%20Dashboard-Render-20C6D2?style=for-the-badge&logo=streamlit&logoColor=white)](https://health-twin-100.onrender.com)
[![Live API](https://img.shields.io/badge/FastAPI%20Backend-Live-167D83?style=for-the-badge&logo=fastapi&logoColor=white)](https://health-twin-100-1.onrender.com/api/v1/health)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Firebase Auth](https://img.shields.io/badge/Auth-Firebase%20%2B%20JWT%20RBAC-FFCA28?style=for-the-badge&logo=firebase&logoColor=black)](docs/DEPLOYMENT_RENDER.md)
[![Tests](https://img.shields.io/badge/Tests-285%20Passing-2EA043?style=for-the-badge&logo=pytest&logoColor=white)](#verification--testing)

[Open Live Dashboard](https://health-twin-100.onrender.com) · [API Health Check](https://health-twin-100-1.onrender.com/api/v1/health) · [Deployment Guide](docs/DEPLOYMENT_RENDER.md) · [Methodology Docs](docs/README.md)

</div>

---

> [!IMPORTANT]
> **Strict Governance & Operational Boundary**
> HealthTwin AI operates exclusively on **aggregated, program-level U.S. HHS / CBP metrics** (`hhs_care_population`, `hhs_discharges`, `cbp_custody_population`, `cbp_transfers`, `transfer_discharge_imbalance_proxy`).
> It computes **zero child-level risk scores, zero clinical or medical diagnoses, zero shelter bed/staffing claims, and zero PII**.

---

## Live Deployment

| Service | Platform | Live URL | Access Notes |
|---|---|---|---|
| **Operations Terminal (UI)** | Render Web Service (`Free`) | **https://health-twin-100.onrender.com** | Supports **Firebase Auth**, institutional login, and 1-click **Demo Viewer** / **Demo Analyst** sandbox buttons |
| **REST Backend API** | Render Web Service (`Free`) | **https://health-twin-100-1.onrender.com** | Health: [`/api/v1/health`](https://health-twin-100-1.onrender.com/api/v1/health) · OpenAPI docs: [`/docs`](https://health-twin-100-1.onrender.com/docs) |

> [!NOTE]
> Both services run on Render's `$0/mo` Free tier (`plan: free`) and sleep after **15 minutes of inactivity**. The first request after idle sleep may take ~30–60 seconds while the container wakes; subsequent requests use in-memory prewarmed caches and keep-alive pooling.

---

## System Architecture

```mermaid
flowchart LR
    User["Operator / Analyst Browser"] -->|"HTTPS"| UI["Streamlit 8-Module Terminal\n(dashboard/app.py)"]
    UI -->|"Pooled HTTP Keep-Alive\n+ 20s Profile Verify TTL"| API["FastAPI REST Backend\n(backend/app/main.py)"]

    subgraph Backend["Clean Architecture Backend"]
        API --> Sec["Firebase Admin SDK (check_revoked=True)\nHS256 JWT + jti Revocation + RBAC + Rate Limit"]
        API --> Svc["UAC Domain, ExplainX & Scenario Services\n(Prewarmed Bounded Memory Cache)"]
        Svc --> ML["35 Persisted Champion Models\n(SARIMA, ETS, XGBoost, LightGBM, CatBoost, Ridge)"]
        Svc --> PDF["ReportLab Executive PDF Engine"]
        Sec --> DB[("SQLite\nUsers · Roles · Revoked JTIs · Audit Logs")]
    end
```

---

## 8 Mission Control Modules

The Streamlit sidebar organizes the entire operational intelligence lifecycle without mixing observed history, statistical forecasts, and hypothetical scenarios:

| Module | Purpose | Role Scope |
|---|---|---|
| **01 · Executive Overview** | 3-column command view with target roster, 2D trajectory & 3D horizon manifold, reliability bars, and review actions | `viewer+` |
| **02 · Forecast Explorer** | Interactive forecasts across all 5 targets, 4 observation-step horizons (`1, 2, 3, 6`), and 3 calendar horizons (`7, 14, 30` days) with 80% / 95% conformal prediction intervals and small-sample disclosures | `viewer` (cached insights) / `analyst+` (live serve) |
| **03 · ExplainX** | 4-section interpretability adapting automatically by model family: TreeExplainer SHAP (boosted trees), Ridge coefficient decomposition, structural decomposition (SARIMA/ETS), and deterministic rule breakdown | `analyst+` |
| **04 · Reliability & Models** | Non-probability `0–100` composite reliability indices, residual independence & heteroscedasticity checks, conformal coverage audits, and 35 champion model comparisons | `viewer+` |
| **05 · Drift & Regimes** | PSI and Kolmogorov–Smirnov feature/target drift monitoring plus 2024 vs. 2025 regime-shift rank stability diagnostics | `viewer+` |
| **06 · Scenario Simulator** | Transparent hypothetical sensitivity analysis (explicitly tagged non-causal and distinct from champion forecasts) | `viewer` (read) / `analyst+` (create & compare) |
| **07 · Decision Intelligence** | Rule-backed operational signals (`INFO`, `WATCH`, `WARNING`, `CRITICAL`) paired with human-in-the-loop review recommendations | `viewer+` |
| **08 · Reports & Admin** | On-demand institutional PDF export (`executive`, `forecast_summary`, `reliability`, `drift_regime`, `scenario_comparison`, `target_focus`), session posture, and system health | `viewer+` (PDF) / `administrator` (user & audit endpoints) |

---

## Forecasting Scope & Conformal Uncertainty

- **5 Operational Targets:**
  - `hhs_care_population` — Children currently in HHS care (*stock*)
  - `hhs_discharges` — Children discharged from HHS care (*flow*)
  - `cbp_custody_population` — Children in CBP custody (*stock*)
  - `cbp_transfers` — Children transferred out of CBP custody (*flow*)
  - `transfer_discharge_imbalance_proxy` — Derived net flow imbalance proxy (*signed*)
- **7 Distinct Horizons (35 Champion Models Total):**
  - **Observation-step horizons:** `obs_1`, `obs_2`, `obs_3`, `obs_6` (respects Sun–Thu irregular reporting cadence without artificial daily backfill)
  - **Calendar-day horizons:** `cal_7d`, `cal_14d`, `cal_30d`
- **Conformal Prediction Intervals:** Displays both unclipped raw conformal bounds and optional non-negative display floors (`>= 0`) for non-negative count targets, alongside explicit calibration sample-size disclosures.

---

## Visual Diagnostics Preview

<table>
  <tr>
    <td width="50%">
      <strong>HHS Care Population — Forecast vs. Actual</strong><br/>
      <img src="reports/uac_benchmark_suite/figures/uac_forecast_vs_actual_hhs_care_population.png" alt="HHS Care Population Forecast vs Actual"/>
    </td>
    <td width="50%">
      <strong>Multi-Horizon Reliability Heatmap</strong><br/>
      <img src="reports/uac_explainability/figures/fig01_reliability_heatmap_targets_x_horizons.png" alt="Reliability Heatmap Across Targets and Horizons"/>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <strong>Horizon Error Curves Across Model Families</strong><br/>
      <img src="reports/uac_benchmark_suite/figures/uac_horizon_error_curves.png" alt="Horizon Error Curves"/>
    </td>
    <td width="50%">
      <strong>Baseline Forecasts vs. Hypothetical Scenarios</strong><br/>
      <img src="reports/uac_decision_engine/figures/fig01_baseline_vs_hypothetical_scenarios.png" alt="Baseline vs Hypothetical Scenarios"/>
    </td>
  </tr>
</table>

---

## Security & Authentication Architecture

HealthTwin AI enforces defense-in-depth authentication and authorization server-side in FastAPI:

- **Firebase Authentication (`check_revoked=True`):** Verifies Firebase ID tokens with the Firebase Admin SDK (`HEALTHTWIN_FIREBASE_CREDENTIALS_PATH`) and fails closed in production if credentials are missing.
- **Account-Linking Protection:** Requires `email_verified=True` before Firebase identities can link to any elevated local RBAC account.
- **Persistent JWT Revocation (`jti`):** Every HealthTwin access and refresh token carries a unique `jti` stored on logout/refresh in SQLite (`revoked_tokens`) and rejected immediately (`401`) on subsequent requests.
- **Fail-Closed Startup Validation:** In `production`, startup rejects default or `< 32`-character `HEALTHTWIN_SECRET_KEY` values and rejects `HEALTHTWIN_DEMO_LOGIN_ENABLED=true`.
- **Scoped Sandbox Demo Access:** Public demo sessions (`POST /api/v1/auth/demo-session`) are strictly restricted by schema and service policy to `viewer` and `analyst` sandbox identities — **never** `administrator` or `healthcare_manager`.
- **Abuse & Transport Controls:** Dedicated auth throttling with failed-login exponential lockout (`429 Retry-After`), API rate limiting, request size caps, CORS restrictions, and security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`).

---

## Local Development Setup

### 1. Clone & Create Virtual Environment

```bash
git clone https://github.com/mansoorpattan2-wq/health-twin-100.git
cd health-twin-100

python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements-backend.txt -r dashboard/requirements-dashboard.txt -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Review [`.env.example`](.env.example) and set `HEALTHTWIN_SECRET_KEY` (32+ chars in production), plus `HEALTHTWIN_FIREBASE_API_KEY` and `HEALTHTWIN_FIREBASE_CREDENTIALS_PATH` if running Firebase Auth locally. Never commit `.env` or service-account JSON files.

### 3. Run FastAPI Backend & Streamlit Dashboard

Terminal 1 — FastAPI Backend (`http://127.0.0.1:8000`):
```bash
PYTHONPATH=backend:. uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 1
```

Terminal 2 — Streamlit Operations Terminal (`http://127.0.0.1:8501`):
```bash
PYTHONPATH=. HEALTHTWIN_API_URL=http://127.0.0.1:8000 streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

---

## Verification & Testing

Both automated suites verify backend auth/RBAC/revocation, UAC endpoints, forecasting pipelines, PDF generation, and all 8 Streamlit screens (`285/285` passing):

```bash
PYTHONPATH=backend:. pytest backend/tests/ -q
PYTHONPATH=. pytest tests/ -q
```

---

## Production Deployment

Render two-service deployment configuration and step-by-step setup instructions live in:

- [`render.yaml`](render.yaml) — Render Blueprint (`healthtwin-api` + `healthtwin-dashboard`)
- [`docs/DEPLOYMENT_RENDER.md`](docs/DEPLOYMENT_RENDER.md) — Environment variables, Secret File mounting (`/etc/secrets/firebase-adminsdk.json`), Firebase Authorized Domains, and post-deploy verification checklist

---

## Repository Structure

```text
healthtwin-ai/
├── backend/
│   ├── app/
│   │   ├── application/         # Auth, audit, UAC domain & scenario services
│   │   ├── domain/              # User RBAC & UAC entities
│   │   ├── infrastructure/      # Settings, SQLAlchemy DB, Firebase/JWT security, UAC repo
│   │   └── presentation/        # FastAPI v1 routes, schemas, middleware, dependencies
│   └── tests/                   # 48 backend auth, security, ML & UAC route tests
├── dashboard/
│   ├── views/                   # 8 operational Streamlit modules + pooled cache helpers
│   ├── api_client.py            # Keep-alive FastAPI client with cold-start retry & refresh
│   ├── app.py                   # Sidebar mission-control shell & navigation
│   ├── auth.py                  # Firebase login/register, 20s verify TTL, sandbox demo buttons
│   ├── components.py            # Shared Plotly charts, cards, 3D horizon manifold
│   └── theme.py                 # Cached Dark Navy & Institutional Light CSS theme system
├── src/                         # Forecasting, benchmarking, ExplainX, conformal & PDF engines
├── configs/                     # YAML benchmark, decision boundary & pipeline configs
├── data/                        # Processed UAC datasets & 35 champion registry manifests
├── reports/                     # Persisted benchmark, reliability, drift & decision artifacts
├── docs/                        # Architecture, methodology & Render deployment documentation
├── tests/                       # 237 core, UAC pipeline, PDF & Streamlit AppTest specs
├── render.yaml                  # Render Free tier Blueprint for API + Dashboard
├── requirements-backend.txt     # Backend serving & ML runtime dependencies
└── .env.example                 # Safe environment variable template
```

---

<div align="center">
  Built with FastAPI · Streamlit · scikit-learn · XGBoost · LightGBM · CatBoost · SHAP · Firebase Auth
</div>
