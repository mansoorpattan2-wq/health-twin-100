# HealthTwin AI — Decision Intelligence & Scenario API Specification (Phase 0.5)

Mounted under `/api/v1/uac` in [`backend/app/presentation/api/v1/uac_routes.py`](../backend/app/presentation/api/v1/uac_routes.py), backed by `UACDomainService` ([`uac_services.py`](../backend/app/application/services/uac_services.py)) and SQLAlchemy table `uac_scenarios` ([`models.py`](../backend/app/infrastructure/database/models.py)).

---

## 1. Endpoints, Auth, RBAC & Audit Policy

| Endpoint | Method | Min Role | Audit Logged | Behavior & Status Codes |
| :--- | :---: | :---: | :---: | :--- |
| `/api/v1/uac/decision-insights` | `GET` | **`VIEWER`** | — | Returns all-target interpretations, `signals`, `recommendations`, and severity counts for `(horizon_type, horizon)`. (`400` invalid horizon) |
| `/api/v1/uac/decision-insights/{target}` | `GET` | **`VIEWER`** | — | Returns single-target `interpretation`, `operational_signals`, `recommendations`, and `non_causal_boundary`. (`400` invalid target/horizon) |
| `/api/v1/uac/decision-summary` | `GET` | **`VIEWER`** | — | Compact executive overview combining per-target forecasts, intervals, `reliability_indicator`, and top recommendations. |
| `/api/v1/uac/scenarios` | `POST` | **`ANALYST`** | Yes (`uac.scenario.create:{id}:{type}`) | Validates `UACScenarioCreateRequest`, computes arithmetic, persists to `uac_scenarios` DB (`201 Created`). (`400`/`422` validation failure, `403` viewer, `404` missing baseline) |
| `/api/v1/uac/scenarios` | `GET` | **`VIEWER`** | — | Lists persisted scenarios ordered newest-first (`limit`, optional `target` filter). |
| `/api/v1/uac/scenarios/{scenario_id}` | `GET` | **`VIEWER`** | — | Fetches full persisted scenario JSON (`200 OK`, `404` if missing). |
| `/api/v1/uac/scenarios/compare` | `POST` | **`ANALYST`** | Yes (`uac.scenario.compare:{cmp_id}:n={k}`) | Compares persisted `scenario_ids` or inline `scenarios` cleanly without objective ranking (`200 OK`, `404` missing persisted ID). |

---

## 2. Database Schema Compatibility (`uac_scenarios`)

Reuses the existing SQLAlchemy `Base` / `init_db()` (`backend/app/infrastructure/database/session.py`) alongside `users` and `audit_logs` — zero second database created. Stores:
- `scenario_id`, `scenario_name`, `scenario_type`, `baseline_target`, `horizon_key`, `duration_obs`
- `reproducibility_hash` (16-char SHA256 assumption+baseline+provenance signature)
- `assumptions_json`, `baseline_forecast_json`, `hypothetical_output_json`, `provenance_json`, `payload_json`
- `created_by` (authenticated JWT email), `created_at` (UTC)

---

## 3. Sample Payload Contracts

`POST /api/v1/uac/scenarios` returns `"output_type": "hypothetical_scenario_arithmetic"`, `"is_actual_forecast": false`, `"baseline_forecast"`, `"hypothetical_output"`, `"calculation_explanation"`, `"uncertainty_and_reliability"` (`"is_probability_of_correctness": false`), `"provenance"`, and `"limitations"` — with zero internal paths (`C:\...`, `/home/...`) or credentials exposed.
