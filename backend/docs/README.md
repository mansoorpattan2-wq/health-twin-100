# Phase 8: HealthTwin AI Backend (Clean Architecture)

Production FastAPI backend exposing Phases 1-7 via secure REST APIs.

## Clean Architecture Layers

```
Presentation   -> backend/app/presentation/  (FastAPI routes, Pydantic schemas, middleware, DI)
Application    -> backend/app/application/   (use-case services, repository interfaces)
Domain         -> backend/app/domain/        (User entity, roles -- zero framework imports)
Infrastructure -> backend/app/infrastructure/ (SQLAlchemy, JWT/bcrypt, integrations into src/ Phase 1-7)
```

Dependency rule enforced throughout: Domain depends on nothing. Application depends only on
Domain + its own interfaces. Infrastructure implements those interfaces. Presentation wires
Infrastructure into Application via FastAPI `Depends()` -- routes never import `src/` directly.

## Integration boundary

`app/infrastructure/integrations/` is the ONLY place the backend touches the existing
`src/` ML platform (Phases 1-7):
- `diagnostics_loader.py` reads already-generated JSON reports (explainability, decision, digital twin, benchmark) -- fast, no recompute.
- `forecast_integration.py` calls Phase 6's real `ForecastGenerator` for live forecasts.
- `simulation_integration.py` caches a Phase 7 `BaselineContext` once per process and runs the real `DigitalTwinSimulationEngine` per request (fast enough to be synchronous).

## Bugs found and fixed during validation

1. **`passlib`/`bcrypt` incompatibility**: passlib 1.7.x's bcrypt backend runs a self-test against newer bcrypt (4.x/5.x) that raises `ValueError` even for short passwords -- a known upstream break. Fixed by calling the `bcrypt` library directly instead of through passlib's shim.
2. **Test-isolation bug**: `settings` is a module-level singleton created at first import, so per-test `os.environ` overrides had no effect on later tests; deleting the shared SQLite file while the cached engine held an open connection produced `attempt to write a readonly database`. Fixed by resetting state via `Base.metadata.drop_all/create_all` against the existing engine instead of touching the file.
3. Off-by-one in `diagnostics_loader.py`'s project-root path calculation (`parents[5]` instead of `parents[4]`), caught before it ever shipped.

## Verified integration consistency (as required)
- `GET /api/v1/forecast/champion/metadata` returns exactly Phase 4's `champion_selection.champion`.
- `GET /api/v1/forecast/{metric}` uses that same champion model -- asserted directly in `test_forecast_matches_phase4_champion`.
- `GET /api/v1/decision/*` routes read Phase 6's `decision_engine_diagnostics.json` verbatim.
- `POST /api/v1/simulation/*` routes call the real Phase 7 `DigitalTwinSimulationEngine`, not a re-implementation.

## Run it

```bash
export PYTHONPATH=.:./backend
uvicorn app.main:app --app-dir backend --reload
# OpenAPI docs at /docs, ReDoc at /redoc
```

## Test it

```bash
export PYTHONPATH=.:./backend
python -m pytest backend/tests/ -q
```

## Roles (RBAC)
`viewer` < `analyst` < `healthcare_manager` < `administrator` -- each route declares its minimum role via `require_role(...)`.

## Phase 9 integration guide
- Every ML route returns the exact JSON shape Phases 3-7 already produce -- a Phase 9 Executive Command Center frontend can bind directly without a transformation layer.
- `/api/v1/readiness` and `/api/v1/model-status` are the health signals Phase 9 should poll before rendering any ML-derived panel.
- JWT role claims (`role` in the access token payload) are ready for frontend-side conditional rendering, not just backend enforcement.
