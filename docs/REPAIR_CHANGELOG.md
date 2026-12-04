# HealthTwin AI — Phase 0.1 Repair Changelog

**Date:** 2026-12-04  
**Stage:** Phase 0.1 — Critical Repair & Backend Stabilization (prior to UAC domain adaptation)

---

## Summary of Repairs

### Task 1 — Backend Environment & Portability
- **`backend/requirements-backend.txt`**: Added `email-validator>=2.1` (required by `pydantic.EmailStr` in `auth_schemas.py`) and removed unused `passlib[bcrypt]>=1.7` (replaced directly by `bcrypt>=4.1` in `password_hasher.py`). Installed `email-validator 2.4.0` into `healthtwin-ai/.venv`.
- **`backend/tests/conftest.py`**: Removed hardcoded `/home/claude/healthtwin-ai` `sys.path` and `os.chdir()` calls; replaced with dynamic `Path(__file__).resolve().parents[2]` project-root discovery and portable SQLite test DB path under `backend/data/test_healthtwin_backend.db`.
- **`backend/app/infrastructure/database/session.py`**: Added `_ensure_sqlite_dir()` so SQLite parent directory creation happens automatically at engine initialization and `init_db()`.
- **`backend/app/infrastructure/integrations/simulation_integration.py`**: Removed process-wide `os.chdir(project_root())` side effect by resolving config paths against `project_root()` via `_resolve_paths()`.

### Task 2 — Authentication & RBAC Security
- **`backend/app/application/services/auth_service.py`**: Added `allow_elevated: bool = False` guard to `AuthService.register()`, rejecting any non-`viewer` role unless explicitly authorized internally.
- **`backend/app/presentation/api/v1/auth_routes.py`**: Restricted `POST /api/v1/auth/register` to `UserRole.VIEWER` only; requests attempting to self-register as `administrator`, `analyst`, or `healthcare_manager` now fail with `403 Forbidden` and write a security audit event.
- **`backend/tests/conftest.py`**: Updated `admin_headers` fixture to seed the administrator account via `AuthService(..., allow_elevated=True)` instead of exploiting public `/auth/register`.
- **Regression tests (`backend/tests/test_auth.py`)**: Added tests for default `viewer` registration, `administrator`/`analyst`/`healthcare_manager` privilege escalation rejection, non-admin role assignment rejection (`403`), and deactivated user blocking.

### Task 3 — Data Preprocessing & Validation Integrity
- **`src/utils/config.py`**: Added `rate_bounds` (default `{"occupancy_rate": [0.0, 1.0]}`) to `ValidationConfig` and `PreprocessingConfig`, plus `duplicate_check_columns`, `drop_invalid_dates`, and `allow_negative_counts` on `PreprocessingConfig`.
- **`src/validation/validation.py` & `src/quality/quality.py`**: Added `_check_rate_bounds()` (`rule="out_of_bounds"`, `Severity.ERROR`) and included `"out_of_bounds"` in `DataQualityEngine._validity()`.
- **`src/preprocessing/preprocessing.py` & `src/pipelines/pipeline.py`**:
  - Wired `validation_config` into `Preprocessor.__init__`.
  - Fixed `_handle_duplicates()` to respect `duplicate_check_columns` (`subset=subset`) rather than only checking full-row equality.
  - Updated `_parse_dates()` to drop rows with unparseable `NaT` dates (when `drop_invalid_dates=True`) and log `rows_dropped_invalid_date` instead of keeping `NaT` in the time-series index.
  - Added `_flag_invalid_observations()` to detect negative counts and out-of-bounds rates into `<col>_is_invalid` flags and `summary.details["invalid_observations"]` **without silently overwriting invalid observations with plausible values**.
- **Regression tests (`tests/test_preprocessing.py`, `tests/test_validation.py`)**: Added tests covering `duplicate_check_columns`, `NaT` date dropping without date fabrication, non-destructive flagging of negative/`>1.0` occupancy values, and `DataValidator` out-of-bounds detection.

### Task 4 — Date-Based Feature Alignment
- **`src/utils/feature_alignment.py` (new)**: Implemented shared `align_features_and_target()` helper that aligns target observations and Feature Store matrices strictly by normalized `date_column` key (inner join, chronological sort, deterministic deduplication on duplicate dates, explicit exclusion of `date_column` and `target_column` from `X`, and dropping invalid/unmatched dates).
- **`src/benchmarking/forecasting_pipeline/benchmark_pipeline.py` & `src/explainability/pipelines/explainability_pipeline.py`**: Replaced positional `feature_df[engineered_cols].iloc[: len(df)]` slicing with `align_features_and_target()`.
- **Regression tests (`tests/test_feature_alignment.py`)**: Added 5 tests covering reordered dates, missing/unmatched dates, duplicate dates without Cartesian row explosion, target/date leakage prevention, and empty-overlap failure.

### Task 5 — Forecasting Model Compatibility & Artifact Persistence
- **`src/benchmarking/model_registry/benchmark_registry.py`**:
  - Added `build_forecaster()` and `supported_forecaster_names()` supporting all 12 baseline, classical (`arima`, `sarima`, `ets`), and ML (`linear_regression`, `random_forest`, `xgboost`, `lightgbm`, `catboost`) models (including `SARIMA` `order`/`seasonal_order` unpacking and `NaN`/extra-kwarg filtering).
  - Added `save_model()`, `load_model()`, `find_latest_record()`, and `load_latest_model()` using `joblib` bundles under `data/model_registry/artifacts/`, plus optional `target_column`, `feature_columns`, and `artifact_path` fields on `BenchmarkRunRecord`. Existing `2884a868b34e_*.json` files were preserved untouched.
- **`src/benchmarking/forecasting_pipeline/benchmark_pipeline.py`**: Updated `run()` to fit full-history models and persist them via `registry.save_model()`.
- **`src/decision_engine/forecast_generator.py`**: Extended `ForecastGenerator.generate()` to support all baseline, classical, and ML models (either via persisted `fitted_model` or `build_forecaster` + `fit`), preserving native confidence intervals (`interval_is_approximate=False` for `ARIMA`/`SARIMA`), using residual-based approximate intervals where native intervals are unavailable, and raising `ModelPredictionError` instead of fabricating predictions when an ML model lacks `X_train`/`X_future`.
- **`src/decision_engine/pipelines/decision_pipeline.py`, `src/digital_twin/pipelines/digital_twin_pipeline.py`, `src/decision_engine/configuration/decision_config.py`, `backend/app/infrastructure/integrations/forecast_integration.py`**: Resolved `model_params` and persisted `fitted_model` from `BenchmarkModelRegistry` and aligned non-null target/date series per metric.
- **Regression tests (`tests/benchmarking/test_gate_champion_registry.py`, `tests/decision_engine/test_forecast_capacity_resource.py`, `backend/tests/test_ml_routes.py`)**: Added persistence roundtrip tests for all 9+ families, `ForecastGenerator` tests for all 4 baselines, 3 classical models, and 5 ML models (including non-fabrication assertion), and a backend `/api/v1/forecast/admissions` test with `sarima` as champion.

### Task 6 — Audit Logging
- **`backend/app/application/interfaces/audit_repository.py`**, **`backend/app/application/services/audit_service.py`**, **`backend/app/infrastructure/repositories/sqlalchemy_audit_repository.py`**: Implemented Clean Architecture audit repository & service persisting to `AuditLogModel` (`audit_logs` table).
- **`backend/app/presentation/dependencies/deps.py`, `auth_routes.py`, `ml_routes.py`**: Wired `AuditService` into auth (`register`, blocked privilege escalation, `login`, failed `login`, `refresh`, `logout`), user management (`change-password`, `list`, `assign_role`, `set_status`), ML operations (`forecast.generate`, `simulation.run_template`, `simulation.run_custom`, `simulation.compare`, `reports.*`), and admin-only `GET /api/v1/audit-logs`. Verified passwords, secrets, and raw JWTs are never persisted.
- **Regression tests (`backend/tests/test_auth.py`, `backend/tests/test_ml_routes.py`)**: Verified DB persistence of auth, privilege-escalation rejection, role-change, forecast, and simulation audit entries without secret leakage.

---

## Verification Results After Phase 0.1 Repairs

| Suite / Check | Discovered | Passed | Failed | Skipped | Notes |
|---|---:|---:|---:|---:|---|
| ML Platform (`tests/`) | 195 | **195** | 0 | 0 | Executed in `.venv` (`122.21s`) |
| FastAPI Backend (`backend/tests/`) | 34 | **34** | 0 | 0 | Executed in `.venv` (`115.31s`) |
| **Combined Total** | **229** | **229** | **0** | **0** | All original + new regression tests pass |
| FastAPI Import & Lifespan Smoke | — | Passed | — | — | `GET /api/v1/health` -> `200`, `GET /api/v1/readiness` -> `200 (ready=True)` |
