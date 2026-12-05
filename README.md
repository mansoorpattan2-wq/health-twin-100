# HealthTwin AI — Aggregated HHS/CBP Capacity Intelligence Platform

HealthTwin AI is an aggregated operational forecasting, ExplainX interpretability, conformal uncertainty diagnostics, scenario simulation, and governance reporting platform for HHS Unaccompanied Alien Children (UAC) program monitoring.

> [!IMPORTANT]
> **Governance Boundary:** HealthTwin AI operates strictly on **aggregated program-level metrics** (`hhs_care_population`, `hhs_discharges`, `cbp_custody`, `cbp_transfers`, `imbalance_proxy`). It computes **zero child-level risk scores, clinical diagnoses, or PII**.

---

## Architecture

- **ML Forecasting & Conformal Pipeline (`src/`, `configs/`, `data/`):** Multi-horizon forecasting across observation steps (`1, 2, 3, 6`) and calendar horizons (`7, 14, 30` days), drift/regime analytics, and ExplainX diagnostics.
- **FastAPI Backend (`backend/app/`):** Clean Architecture REST API enforcing Firebase Auth (`check_revoked=True`), local HS256 JWTs with persistent `jti` revocation, fail-closed production security validation, RBAC (`viewer`, `analyst`, `healthcare_manager`, `administrator`), auth throttling, and SQLite audit logging.
- **Streamlit Operations Terminal (`dashboard/`):** Interactive 8-module dark navy-and-teal operational dashboard consuming the FastAPI backend exclusively over `HEALTHTWIN_API_URL`.

---

## Local Development Setup

### 1. Create Virtual Environment & Install Dependencies

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements-backend.txt -r dashboard/requirements-dashboard.txt -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and populate values as needed (for Firebase local testing, place your Admin SDK JSON outside Git and set `HEALTHTWIN_FIREBASE_CREDENTIALS_PATH`):

```bash
cp .env.example .env
```

### 3. Run FastAPI Backend + Streamlit Dashboard

Terminal 1 (FastAPI on port `8000`):
```bash
PYTHONPATH=backend:. uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Terminal 2 (Streamlit on port `8501`):
```bash
PYTHONPATH=. HEALTHTWIN_API_URL=http://127.0.0.1:8000 streamlit run dashboard/app.py --server.address 127.0.0.1 --server.port 8501
```

- FastAPI health check: `http://127.0.0.1:8000/api/v1/health`
- Streamlit terminal: `http://127.0.0.1:8501`

---

## Running Verification Tests

```bash
PYTHONPATH=backend:. pytest backend/tests/ -q
PYTHONPATH=. pytest tests/ -q
```

---

## Production Deployment (Render)

See [docs/DEPLOYMENT_RENDER.md](docs/DEPLOYMENT_RENDER.md) and [`render.yaml`](render.yaml) for two-service Render Blueprint deployment (`healthtwin-api` + `healthtwin-dashboard`), Firebase Secret File mounting, `/var/data` SQLite persistent disk setup, and post-deploy verification checks.

Additional methodology documentation is available in [docs/README.md](docs/README.md).
