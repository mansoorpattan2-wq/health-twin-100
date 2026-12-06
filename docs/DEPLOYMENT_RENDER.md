# HealthTwin AI — Render Production Deployment Guide

This guide deploys HealthTwin AI cleanly on **Render** using the existing **FastAPI backend** and **8-module Streamlit dashboard** without replacing Streamlit or rebuilding the UI.

---

## 1. Architecture Overview

| Render Service | Name | Runtime | Start Command | Health Check |
|---|---|---|---|---|
| **Service A** | `healthtwin-api` | Python 3.12 | `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1` | `/api/v1/health` |
| **Service B** | `healthtwin-dashboard` | Python 3.12 | `streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true` | `/_stcore/health` |

> [!IMPORTANT]
> **Free Tier ($0, No Card) vs Persistent Storage:**
> [`render.yaml`](../render.yaml) is configured for Render's **Free tier (`plan: free`)** so no billing card is required. Render Free services spin down after **15 minutes of inactivity** (~30–60s cold start) and use ephemeral container SQLite (`sqlite:///./backend/data/healthtwin_backend.db`) because Persistent Disks require a paid plan. Firebase Auth accounts remain permanently in Firebase Console and sync on sign-in; for persistent RBAC/audit logs across restarts, set `HEALTHTWIN_DATABASE_URL` to a free PostgreSQL database (or attach a `/var/data` disk on Render Starter later). Keep Service A scaled to `--workers 1`.

---

## 2. Step-by-Step Blueprint Deployment

1. **Connect GitHub Repository in Render:**
   - Open [Render Dashboard](https://dashboard.render.com/) -> **New +** -> **Blueprint**.
   - Select your private GitHub repository (`mansoorpattan2-wq/health-twin-100`, branch `main`).
   - Render detects [`render.yaml`](../render.yaml) automatically.

2. **Supply Prompted Environment Secrets (`sync: false`):**
   - For **`healthtwin-api`**:
     - `HEALTHTWIN_FIREBASE_API_KEY`: Paste the Firebase Web API key from Firebase Console -> Project Settings -> General.
   - For **`healthtwin-dashboard`**:
     - `HEALTHTWIN_API_URL`: Set temporarily to `https://healthtwin-api.onrender.com` (then confirm or update once Service A finishes provisioning its exact `.onrender.com` URL).

3. **Upload Firebase Admin Service Account Secret File (Required in Production):**
   - Open Service **`healthtwin-api`** -> **Environment** -> **Secret Files** -> **Add Secret File**:
     - **Filename:** `firebase-adminsdk.json` (Render mounts Secret Files at `/etc/secrets/firebase-adminsdk.json`)
     - **Contents:** Paste your Firebase Admin SDK service-account JSON downloaded from Firebase Console -> Project Settings -> Service Accounts.
   - Confirm `HEALTHTWIN_FIREBASE_CREDENTIALS_PATH` is set to `/etc/secrets/firebase-adminsdk.json`.
   - Service A enforces `check_revoked=True` using Firebase Admin SDK and fails closed on startup in `production` if the credentials file is missing.

4. **Confirm Secret Key & Demo Guard:**
   - `HEALTHTWIN_ENVIRONMENT` must be `production`.
   - `HEALTHTWIN_SECRET_KEY` is auto-generated via Render `generateValue: true` (>= 32 chars). Startup fails closed if omitted, shorter than 32 chars, or left as `CHANGE_ME_IN_PRODUCTION_ENV_VAR`.
   - `HEALTHTWIN_DEMO_LOGIN_ENABLED` must remain `false` (startup fails closed if `true` in production).

5. **Confirm CORS & Cross-Service URLs:**
   - After both services deploy and receive their assigned Render URLs:
     - On **`healthtwin-dashboard`**, verify `HEALTHTWIN_API_URL` matches Service A's exact HTTPS URL (e.g., `https://healthtwin-api.onrender.com`, no trailing slash).
     - On **`healthtwin-api`**, update `HEALTHTWIN_CORS_ALLOWED_ORIGINS` if your dashboard URL differs from `["https://healthtwin-dashboard.onrender.com"]`.

6. **Update Firebase Authorized Domains:**
   - In **Firebase Console** -> **Authentication** -> **Settings** -> **Authorized domains**, add:
     - Your deployed `healthtwin-dashboard.onrender.com` domain
     - Your deployed `healthtwin-api.onrender.com` domain (if hosting browser sign-in redirects/links)
     - Any custom domain you attach on Render

---

## 3. Manual Dashboard Configuration Fallback (If Not Using Blueprint)

If creating services manually in Render without Blueprints:

- **Service A (`healthtwin-api`):**
  - Build Command: `pip install --upgrade pip && pip install -r requirements-backend.txt`
  - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers 1`
  - Instance Type: `Free ($0)` (optional Persistent Disk `/var/data` only if upgraded to Starter+)
  - Env Vars: copy all `HEALTHTWIN_*` keys from [`render.yaml`](../render.yaml) and add the `firebase-adminsdk.json` Secret File.
- **Service B (`healthtwin-dashboard`):**
  - Build Command: `pip install --upgrade pip && pip install -r dashboard/requirements-dashboard.txt`
  - Start Command: `streamlit run dashboard/app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true`
  - Env Vars: `PYTHON_VERSION=3.12.8`, `PYTHONPATH=.`, `HEALTHTWIN_DEMO_LOGIN_ENABLED=false`, `HEALTHTWIN_API_URL=https://<your-api-service>.onrender.com`.

> [!NOTE]
> Render Free tier instances do not support attached Persistent Disks (`disk:` requires Starter plan or higher). Without a disk, SQLite resets whenever the container restarts or redeploys, wiping registered local users, audit records, and revoked token `jti` entries.

---

## 4. Post-Deploy Verification Checklist

Run these checks immediately after Render marks both services **Live**:

1. **API Health & Readiness:**
   - `GET https://<api-host>/api/v1/health` -> expects HTTP `200` with `{"status": "ok"}`.
   - `GET https://<api-host>/api/v1/readiness` -> verifies artifact and diagnostic readiness.
2. **Demo Login Blocked in Production:**
   - Open `https://<dashboard-host>` -> verify **no** quick demo login buttons render and system posture shows Firebase Auth connected.
3. **Firebase Registration & Sign-In:**
   - Register a new viewer account -> sign in via Firebase -> verify session loads Executive Overview cleanly.
4. **Forecasting, ExplainX & RBAC:**
   - Navigate through screens 01–08 -> confirm forecasts load, ExplainX renders, viewer cannot run restricted admin mutations (`403 Forbidden`), and logout immediately invalidates both access and refresh tokens.
5. **Security Header & HTTPS Check:**
   - Confirm responses return `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and HTTPS TLS termination by Render.
