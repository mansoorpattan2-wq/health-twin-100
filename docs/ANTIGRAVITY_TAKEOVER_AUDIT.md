# HealthTwin AI — Antigravity Takeover Forensic Audit

**Audit Date:** 2026-12-03 (Updated after Phase 0.1 Repair: 2026-12-04; Updated after Phase 0.2 UAC Domain Adaptation: 2026-12-04)  
**Scope Transition:** Hospital-ward synthetic prototype (`admissions`, `discharges`, `transfers`, `occupancy_rate`) -> **Predictive Forecasting of Care Load & Placement Demand** on aggregated **U.S. HHS Unaccompanied Alien Children (UAC) Program** operational data.  
**Rule Adherence:** Phase 0.1 stabilized infrastructure/security/serving; Phase 0.2 completed official UAC dataset integration, UAC feature engineering, statistical research/readiness, Phase 0.3 benchmark preparation configs, and UAC backend API endpoints while preserving legacy synthetic tests in isolation and keeping benchmarking (Phase 0.3) and Streamlit dashboard (future phase) unexecuted.

---

## Executive Summary

The inherited repository (`healthtwin-ai/`) contains a Python modular monolith spanning Phases 1–8 (`src/` + `backend/`), backed by 7 YAML configuration files, unit/regression tests in `tests/` and `backend/tests/`, and pre-generated diagnostic artifacts from a prior run against `data/raw/sample_operational_data.csv` (398 rows of synthetic hospital data).

- **Phase 0.1 Repairs Completed (2026-12-04):** See [REPAIR_CHANGELOG.md](file:///c:/Users/manso/Downloads/healthtwin-ai-phase1-through-8/healthtwin-ai/docs/REPAIR_CHANGELOG.md).
  1. Added `email-validator>=2.1` to `backend/requirements-backend.txt`, removed hardcoded `/home/claude/healthtwin-ai` from `backend/tests/conftest.py`, removed `os.chdir()` from `simulation_integration.py`, and ensured SQLite DB parent directory creation.
  2. Locked down `POST /api/v1/auth/register` to `viewer` only (returning `403` on privilege escalation attempts) and wired `AuditLogModel` persistence across auth, user-management, and ML routes without storing secrets or tokens.
  3. Fixed `Preprocessor._handle_duplicates` to respect `duplicate_check_columns`, dropped `NaT` date rows cleanly, added `DataValidator._check_rate_bounds`, and flagged invalid negative/out-of-bounds values non-destructively.
  4. Replaced positional `iloc[:len(df)]` feature alignment in `ForecastBenchmarkPipeline` and `ExplainabilityPipeline` with date-keyed `align_features_and_target()`.
  5. Extended `BenchmarkModelRegistry` with `joblib` model persistence/loading and extended `ForecastGenerator` (plus Phase 6, 7, and 8 callers) to support baseline, classical (`ARIMA`, `SARIMA`, `ETS`), and ML (`LinearRegression`, `RandomForest`, `XGBoost`, `LightGBM`, `CatBoost`) models while refusing to fabricate predictions when `X_future` is missing.
- **Phase 0.2 UAC Adaptation Completed (2026-12-04):** See [PHASE_0_2_IMPLEMENTATION_REPORT.md](file:///c:/Users/manso/Downloads/healthtwin-ai-phase1-through-8/healthtwin-ai/docs/PHASE_0_2_IMPLEMENTATION_REPORT.md).
  1. Integrated `HHS_Unaccompanied_Alien_Children_Program.csv` (`1,170` raw rows, `450` blank rows audited, `720` populated Sun–Thu observations from `2023-01-12` to `2025-12-21`) in `src/uac/data_engineering.py` (`99.06%` quality score, zero interpolation/zero-fill).
  2. Built `src/uac/feature_engineering.py` (`268` leakage-free features in Feature Store `54f594bc1b-2026-12-04`, aligned across all 5 UAC targets via `align_features_and_target`) and `src/uac/research.py` (`0.6978` composite readiness, per-target readiness `66.62%`–`73.29%`, `28` figures).
  3. Adapted backend Clean Architecture under `/api/v1/uac/*` (`domain`, `quality`, `research`, `readiness`, `features`, `boundaries`, `history/{metric}`, `forecast/{target}`) with RBAC and audit logging (`status="pending_phase_0_3_benchmark"` before Phase 0.3 benchmarking).
- **Verified Post-Phase 0.2 Test Totals:** `206/206` passing in `tests/` + `37/37` passing in `backend/tests/` (**243/243 total passing**), plus FastAPI import & lifespan smoke check passing (`/api/v1/health` and `/api/v1/readiness`).
- **Remaining Work (Phase 0.3+):** Multi-target UAC walk-forward benchmarking & Optuna tuning (`configs/uac_benchmark_config.yaml`), UAC explainability/drift/interval calibration, UAC decision & scenario simulation calibration, PDF reporting (`FR-9`), and Streamlit dashboard (`dashboard/`, `FR-8`).

**Go/No-Go Verdict for Phase 0.3 UAC Benchmarking:** **GO for Phase 0.3 Benchmarking & Champion Selection** — All Phase 0.2 data, feature, research, boundary, and API readiness gates are verified.

---

## 1. Existing Architecture

The repository implements a layered modular monolith in `healthtwin-ai/`:

- **ML & Decision Platform (`src/` — Phases 1–7):**
  - **Phase 1 (`ingestion`, `validation`, `quality`, `profiling`, `preprocessing`, `metadata`, `pipelines`, `utils`):** Read-only raw observation (`DataIngestor`, `DataValidator`, `DataQualityEngine`, `DataProfiler`) separated from mutation (`Preprocessor`), orchestrated by `DataIntelligencePipeline`.
  - **Phase 2 (`feature_engineering`):** Anti-leakage `.shift(1)` feature generators (`LagFeatureGenerator`, `RollingStatisticsGenerator`, `EWMAFeatureGenerator`, `TrendDynamicsGenerator`, `CalendarFeatureGenerator`), `FeatureRegistry`, `FeatureValidator`, `FeatureSelector`, `FeatureVersioning`, filesystem-backed `FeatureStore`, `FeatureLineageBuilder`, and `FeatureIntelligencePipeline`.
  - **Phase 3 (`research`):** `DatasetIntelligenceEngine`, 8 statistical labs (`TrendLab`, `SeasonalityLab`, `StationarityLab`, `AutocorrelationLab`, `ChangePointLab`, `AnomalyLab`, `CorrelationLab`, `DistributionLab`), `ForecastReadinessEngine`, `ForecastStrategyEngine`, `VisualizationStudio`, and `ForecastLabPipeline`.
  - **Phase 4 (`benchmarking`):** Unified `BaseForecaster` contract across 4 baselines, 3 classical models (`ARIMA`, `SARIMA`, `ETS`), and 5 ML models (`LinearRegression`/Ridge, `RandomForest`, `XGBoost`, `LightGBM`, `CatBoost`), plus `OptunaOptimizer`, `DeepLearningGate`, `WalkForwardValidator`, `MLflowExperimentTracker`, `BenchmarkModelRegistry`, `ChampionSelectionEngine`, `ForecastReliabilityCenter`, `SHAPExplainer`, `ModelCardGenerator`, and `ForecastBenchmarkPipeline`.
  - **Phase 5 (`explainability`):** `GlobalExplainer`, `InteractionLab`, `LocalExplainer`, `SensitivityLab`, `CounterfactualEngine`, `DriftLab` (PSI + importance/concept drift), `TrustEngine`, `ResponsibleAIChecker`, `MonitoringSnapshotStore`, and `ExplainabilityPipeline`.
  - **Phase 6 (`capacity_engine`, `risk_engine`, `resource_planner`, `alert_engine`, `recommendation_engine`, `priority_engine`, `scenario_rules`, `confidence_engine`, `policy_engine`, `decision_engine`):** `ForecastGenerator` + 9 decision engines orchestrated by `DecisionIntelligencePipeline`.
  - **Phase 7 (`digital_twin`):** `ScenarioBuilder`, 10 built-in templates in `scenario_library`, `DigitalTwinSimulationEngine` (reusing Phase 6 engines), `ImpactAnalysisEngine`, `ScenarioComparisonLab`, `CostEfficiencyEngine`, `ResourceSimulator`, `RecommendationOptimizer`, `UncertaintyEngine`, `TimelineLab`, `PolicySimulator`, `ExecutiveReportGenerator`, and `DigitalTwinPipeline`.
- **FastAPI Backend (`backend/app/` — Phase 8):**
  - Clean Architecture layers: `domain/entities/user.py`, `application/interfaces` & `application/services`, `infrastructure/` (`config`, `database`, `repositories`, `security`, `integrations`), and `presentation/` (`api/v1`, `dependencies`, `middleware`, `schemas`).
  - `app/infrastructure/integrations/` is the sole boundary into `src/` and `reports/`.

### Module Classification Summary (A–E)

| Phase / Domain | Module(s) | Status | Notes |
|---|---|---|---|
| **Phase 1: Data Engineering** | `ingestion`, `validation`, `quality`, `profiling`, `metadata`, `pipelines`, `utils` | **B (Working, needs adaptation)** | Solid on synthetic CSV; needs UAC schema/columns & bounds checks. |
| **Phase 1: Preprocessing** | `preprocessing/preprocessing.py` | **B (Working, needs adaptation/fix)** | `_handle_duplicates` ignores `duplicate_check_columns` (`drop_duplicates()` checks all columns); `outlier_action: flag` leaves invalid negative counts (`-5.0`) and `occupancy_rate=1.4` and `1` `NaT` date in `processed_latest.csv`. |
| **Phase 2: Feature Platform** | `generators/*`, `registry`, `validators`, `versioning`, `store`, `lineage`, `reports`, `pipelines` | **A (Working and reusable)** | Anti-leakage `.shift(1)` verified; 183 features generated & stored. `Pandas4Warning` on `.dt.dayofweek` / `.dt.dayofyear` in `calendar_features.py`. |
| **Phase 2: Feature Selection & Metadata** | `selectors/feature_selector.py`, `feature_engineering/metadata/` | **C (Incomplete)** | `tree_based_importance()` raises `NotImplementedError`; `feature_engineering/metadata/` is an empty directory. |
| **Phase 3: Research & EDA** | `src/research/*` (all 13 modules) | **A (Working and reusable)** | Comprehensive labs + readiness + strategy engine + 30 charts. `statsmodels` `FutureWarning` on `acf`/`adfuller`/`kpss` `result_object`. |
| **Phase 4: Forecasting & Validation** | `baselines`, `classical`, `machine_learning`, `validation`, `evaluation`, `champion_selection`, `optimization`, `reporting`, `visualization` | **B (Working, needs adaptation)** | Works end-to-end for `target_columns[0]` (`admissions`) only; `ForecastBenchmarkPipeline` aligns `X` to `y` by positional `.iloc[:len(df)]` rather than date join; multi-target benchmarking requires separate config edits. |
| **Phase 4: Model Registry & MLflow** | `model_registry/benchmark_registry.py`, `experiment_tracking/mlflow_tracker.py` | **C (Incomplete) / Missing artifacts** | Registry stores JSON metrics only (no serialized trained model binaries for inference). `mlruns/` and `mlflow.db` referenced in JSON records do not exist on disk. |
| **Phase 4: Deep Learning Gate** | `deep_learning/deep_learning_gate.py` | **C (Incomplete)** | Gate evaluation logic works; `ExperimentalLSTMForecaster.fit()` raises `ModelTrainingError("... not implemented in this phase")` even if PyTorch is installed and gate passes. |
| **Phase 5: Explainability & Drift** | `src/explainability/*` (all 12 modules) | **A (Working, needs UAC adaptation)** | SHAP global/local/interaction/sensitivity/counterfactual + PSI drift + Trust + Responsible AI all pass tests; ethical copy references hospital admissions/discharges. |
| **Phase 6: Forecast Generator** | `src/decision_engine/forecast_generator.py` | **C (Incomplete) / Blocker** | Only supports the 4 baseline models; raises `HealthTwinError` for classical or ML champions. |
| **Phase 6: Decision Engines** | `capacity_engine`, `risk_engine`, `resource_planner`, `alert_engine`, `recommendation_engine`, `priority_engine`, `scenario_rules`, `confidence_engine`, `policy_engine` | **B (Working, needs adaptation)** | Logic & coherence regression tests pass, but thresholds/ratios/vocabulary are hospital-specific; `capacity_intelligence.py` `_health_subscores` clamps headroom to `1.0` below 80% and `0.0` above 95% (masking scenario differences). |
| **Phase 7: Digital Twin** | `scenario_builder`, `scenario_library`, `simulation_engine`, `impact_engine`, `comparison_engine`, `cost_engine`, `resource_simulator`, `recommendation_optimizer`, `uncertainty_engine`, `timeline_engine`, `policy_simulator`, `executive_reporting`, `visualization` | **B (Working, needs adaptation)** | Reuses Phase 6 cleanly; regression test passes. `data/scenarios/` missing on disk; templates/costs are hospital-themed (`flu_season`, `nurse_delta`, `bed_capacity_delta`). |
| **Phase 7: Placeholders** | `digital_twin/decision_simulator/`, `digital_twin/optimization_engine/` | **E / Empty placeholders** | Empty `__init__.py` only; logic lives in `simulation_engine/` and `recommendation_optimizer/`. |
| **Phase 8: FastAPI Backend** | `backend/app/*` | **D (Broken at startup/tests) & C (Incomplete)** | Fails to import (`email-validator` missing); tests fail (`os.chdir("/home/claude/healthtwin-ai")`); security bug on `/auth/register` role; `AuditLogModel` unused; no ingestion, PDF report, or multi-tenant facility support; `_VALID_METRICS` hardcoded to hospital columns. |
| **Phase 7/8/PRD: Dashboard UI** | `dashboard/` (Streamlit) | **E (Missing)** | Directory and Streamlit app do not exist. |
| **PRD FR-9: PDF Reporting** | `src/reporting/` / PDF export | **E (Missing)** | Only Markdown & JSON reports exist; no PDF generation (WeasyPrint/ReportLab). |

---

## 2. Working Components

Verified by code inspection and actual execution of `pytest tests/`:
1. **Phases 1–7 Core Pipelines & Engines:** All 182 unit and regression tests in `tests/` passed (`182 passed, 26 warnings in 8.75s`) when executed inside `healthtwin-ai/.venv` with a writable `--basetemp`.
2. **Anti-Leakage Feature Engineering:** Lag, rolling, EWMA, trend, and calendar generators consistently apply `.shift(1)` before window aggregations; `FeatureValidator` independently checks leakage correlation, infinite values, duplicates, and near-constant variance.
3. **Walk-Forward Validation & Metrics:** `WalkForwardValidator` enforces `train_end == test_start` without lookahead leakage across both `expanding` and `rolling` windows; `compute_metrics` guards against near-zero `MAPE` distortion and reports `sMAPE`, `MAE`, `RMSE`, and fold `CV`.
4. **ExplainX AI & Interaction Fix:** `GlobalExplainer`, `LocalExplainer` (additive consistency verified), `InteractionLab` (computes `shap_interaction_values` on full feature matrix before slicing top-K, pinned by regression test), `DriftLab`, `TrustEngine`, and `ResponsibleAIChecker`.
5. **Coherence Regression Guards (Phases 6–7):**
   - `test_capacity_engine_status_coherent_with_health_score`
   - `test_recommendation_engine_critical_dimension_not_masked_by_moderate_overall`
   - `test_confidence_reflects_resource_shortfall_not_just_forecast_interval`
6. **Pre-existing Synthetic Artifacts:** Processed data (`data/processed/processed_latest.csv`), Feature Store (`67ca844c23-2026-07-18`, 183 features), 12 registry JSONs (`2884a868b34e_*.json`), monitoring snapshot (`snapshot_20260720T093049.json`), model cards (`docs/model_cards/*.md`), and JSON/MD/PNG reports under `reports/`. *(Note: all metrics in these reports reflect synthetic hospital data, NOT official HHS UAC data.)*

---

## 3. Incomplete Components

1. **`ForecastGenerator` (`src/decision_engine/forecast_generator.py`):** Only instantiates and fits baseline models (`_BASELINE_FACTORIES`). Cannot generate forward forecasts when a classical or ML model wins champion selection.
2. **`BenchmarkModelRegistry` (`src/benchmarking/model_registry/benchmark_registry.py`):** Persists `BenchmarkRunRecord` JSON metadata only; does not persist fitted model artifacts (`.joblib`/`.pkl`/native booster) or feature schemas needed for reproducible inference.
3. **`DeepLearningGate` / `ExperimentalLSTMForecaster` (`src/benchmarking/deep_learning/deep_learning_gate.py`):** Gate evaluation works, but `ExperimentalLSTMForecaster.fit()` is an unimplemented stub raising `ModelTrainingError`.
4. **`FeatureSelector.tree_based_importance()` (`src/feature_engineering/selectors/feature_selector.py`):** Raises `NotImplementedError`.
5. **Single-Target Benchmarking (`src/benchmarking/forecasting_pipeline/benchmark_pipeline.py`):** Only benchmarks `target_columns[0]` (`admissions`) per run.
6. **Backend Database Schema (`backend/app/infrastructure/database/models.py`):** Defines only `users` and `audit_logs` on SQLite (PRD specifies 14 Postgres tables including `facilities`, `raw_data_records`, `feature_store`, `models`, `experiments`, `forecasts`, `predictions`, `explanations`, `scenarios`, `recommendations`, `reports`, `settings`).
7. **Audit Logging (`AuditLogModel`):** Table exists in SQLite schema, but **0 code paths** insert audit records (`Select-String` across `backend/` found zero references outside `models.py`).
8. **Empty Placeholder Packages:** `src/feature_engineering/metadata/`, `src/digital_twin/decision_simulator/`, `src/digital_twin/optimization_engine/`.

---

## 4. Broken Components

1. **FastAPI Application Startup (`backend/app/main.py`):**
   - Importing `app.main` fails immediately with `ImportError: email-validator is not installed, run pip install 'pydantic[email]'` because `backend/app/presentation/schemas/auth_schemas.py` uses `pydantic.EmailStr`, while `backend/requirements-backend.txt` omits `email-validator`.
2. **Backend Test Suite (`backend/tests/conftest.py`):**
   - Lines 2–4 hardcode `sys.path.insert(0, "/home/claude/healthtwin-ai")`, `sys.path.insert(0, "/home/claude/healthtwin-ai/backend")`, and `os.chdir("/home/claude/healthtwin-ai")`.
   - Raises `FileNotFoundError: [WinError 3] The system cannot find the path specified: '/home/claude/healthtwin-ai'` on Windows / any non-container path.
3. **RBAC / Auth Privilege Escalation (`backend/app/presentation/api/v1/auth_routes.py` & `auth_schemas.py`):**
   - `POST /api/v1/auth/register` accepts an arbitrary `role` field (`UserRole`, including `administrator`) from an unauthenticated caller (`backend/tests/conftest.py` relies on this to seed `admin@x.com`).
4. **Process-Wide Working Directory Mutation (`backend/app/infrastructure/integrations/simulation_integration.py`):**
   - Line 13 calls `os.chdir(project_root())` inside `_get_pipeline_components()`.
5. **Preprocessor Duplicate & Data-Hygiene Gaps (`src/preprocessing/preprocessing.py` & `configs/pipeline_config.yaml`):**
   - `_handle_duplicates` runs `df.drop_duplicates()` across all columns instead of `validation.duplicate_check_columns`.
   - `processed_latest.csv` still contains `1` `NaT` date row (surviving `_parse_dates`), `-5.0` admissions, and `1.4` occupancy_rate because `outlier_action: flag` leaves invalid/out-of-domain values unmodified.
6. **Positional Feature Alignment (`benchmark_pipeline.py` line 124, `explainability_pipeline.py` line 132):**
   - Slices `feature_df[engineered_cols].iloc[: len(df)]` positionally rather than joining on the date key, risking silent misalignment if rows are filtered or reordered differently.

---

## 5. Test Results

All commands were executed inside `healthtwin-ai/` using the restored virtual environment `healthtwin-ai\.venv\Scripts\python.exe` (Python 3.14.3, `pytest 9.2.0`).

### Summary Table

| Suite | Discovered | Passing | Failing | Errors | Skipped | Command / Condition |
|---|---|---|---|---|---|---|
| **ML Platform (`tests/`) — Default Windows `%LOCALAPPDATA%\Temp`** | 182 | 164 | 0 | 18 | 0 | `.\.venv\Scripts\python.exe -m pytest tests/ --tb=short` — 18 tests failed at fixture setup (`PermissionError: [WinError 5] Access is denied` on `C:\Users\manso\AppData\Local\Temp\pytest-of-manso` in sandbox). |
| **ML Platform (`tests/`) — Writable `--basetemp`** | 182 | **182** | **0** | **0** | **0** | `.\.venv\Scripts\python.exe -m pytest tests/ --basetemp="...\scratch\pytest_tmp" --tb=short -q` — `182 passed, 26 warnings in 8.75s`. |
| **FastAPI Backend (`backend/tests/`)** | 26 (11 in `test_auth.py`, 15 in `test_ml_routes.py`, counted from files) | 0 (not executed) | 0 | Collection Error | 0 | `.\.venv\Scripts\python.exe -m pytest backend/tests/ --tb=short` — aborted in `backend/tests/conftest.py:4` (`FileNotFoundError: '/home/claude/healthtwin-ai'`). |

### Observed Warnings (`tests/`, 26 warnings)
- `Pandas4Warning` in `src/feature_engineering/generators/calendar_features.py` (`dt.dayofweek`, `dt.dayofyear` deprecated in favor of `day_of_week`, `day_of_year`).
- `FutureWarning` in `src/research/autocorrelation_lab/autocorrelation_lab.py` (`acf`) and `src/research/stationarity_lab/stationarity_lab.py` (`adfuller`, `kpss`) regarding `result_object=True/False` in statsmodels 0.16+.
- `InterpolationWarning` (`kpss`) and `RuntimeWarning` (`invalid value encountered in subtract` in `test_infinite_values_detected`).
- `UserWarning` on date format inference in `test_invalid_dates_detected`.

---

## 6. API Verification

Static inspection + import check of `backend/app/main.py`:

| Check | Status | Findings |
|---|---|---|
| **FastAPI App Startup (`from app.main import app`)** | **FAILED** | `ImportError: email-validator is not installed` triggered by `auth_schemas.RegisterRequest.email: EmailStr`. |
| **Database Connection (`session.py`)** | **Configured (SQLite), Unverified at Runtime** | Defaults to `sqlite:///./backend/data/healthtwin_backend.db`; `backend/data/` is currently empty (`init_db()` runs on lifespan). |
| **Authentication & JWT (`jwt_handler.py`)** | **Implemented, Needs Hardening** | HS256 access/refresh tokens with `"type"` claim check (`access` vs `refresh`). Default `secret_key = "CHANGE_ME_IN_PRODUCTION_ENV_VAR"` in `settings.py` has no production guard. |
| **Password Hashing (`password_hasher.py`)** | **Implemented** | Uses `bcrypt` directly (`hashpw`/`checkpw`), intentionally bypassing `passlib` 1.7.x / `bcrypt` 4.x+ incompatibility. |
| **RBAC (`deps.py`, `auth_routes.py`, `ml_routes.py`)** | **Implemented with Critical Flaw** | `require_role(UserRole.*)` enforces `viewer < analyst < healthcare_manager < administrator` on routes, **but** `POST /api/v1/auth/register` permits self-assigning any role (including `administrator`). |
| **Dependency Injection (`deps.py`)** | **Implemented** | FastAPI `Depends()` wires `SqlAlchemyUserRepository` -> `AuthService` / `UserService`. ML services (`_forecast_service`, etc.) are module-level singletons in `ml_routes.py`. |
| **Existing API Routes (`auth_routes.py`, `ml_routes.py`)** | **29 routes defined (10 auth/user + 19 ML/health)** | Routes cover `/auth/*`, `/users/*`, `/forecast/*`, `/explainability/*`, `/decision/*`, `/simulation/*`, `/reports/*`, `/health`, `/readiness`, `/version`, `/model-status`. |
| **Forecast Integration (`forecast_integration.py`)** | **Partially Coupled / Fragile** | Calls `ForecastGenerator.generate()`, which fails if champion is not a baseline model; `_VALID_METRICS` hardcodes hospital columns (`admissions`, `discharges`, `transfers`, `occupancy_rate`). |
| **Explainability Integration (`diagnostics_loader.py`)** | **Read-Only JSON** | Serves pre-computed `reports/explainability/explainability_diagnostics.json`; cannot compute fresh explanations on newly ingested data via API. |
| **Decision Integration (`diagnostics_loader.py`)** | **Read-Only JSON** | Serves pre-computed `reports/decision_engine/decision_engine_diagnostics.json`. |
| **Simulation Integration (`simulation_integration.py`)** | **Live Engine (Cached Baseline)** | Caches Phase 7 `DigitalTwinPipeline` + `BaselineContext` in `@lru_cache(maxsize=1)`; calls `os.chdir(project_root())`. |
| **Report Integration (`ml_routes.py`)** | **JSON Only (No PDF)** | `/reports/executive`, `/reports/decision`, `/reports/forecast` return raw JSON diagnostics; no PDF export endpoint exists. |

---

## 7. Missing Functionality

Compared against **PRD/SRS**, **ML Research Blueprint**, and the **Official UAC Program Scope**:

1. **UAC Domain Adaptation (Critical):**
   - No UAC ingestion adapter/schema mapping (children in HHS care, transfers from CBP, discharges/placements, transfer-discharge imbalance, care-load pressure).
   - `configs/*.yaml`, `ml_services.py`, `capacity_intelligence.py`, `resource_planning.py`, `scenario_library.py`, `cost_engine.py`, and `responsible_ai_checks.py` are still hospital-domain-specific.
2. **Non-Baseline Champion Live Forecasting:** `ForecastGenerator` cannot serve classical (`SARIMA`, `ETS`, `ARIMA`) or ML (`XGBoost`, `LightGBM`, `CatBoost`, `RandomForest`, `Ridge`) models, and `BenchmarkModelRegistry` does not persist trained model binaries.
3. **Streamlit Dashboard (`dashboard/`):** Completely missing (all 8 screens in PRD UI/UX Design).
4. **PDF Report Generation (`FR-9`):** Missing WeasyPrint/ReportLab executive PDF export.
5. **Operational Audit Logging (`FR-11`):** `AuditLogModel` is never populated by auth or ML endpoints.
6. **Ingestion / Retraining / Monitoring Endpoints:** No API endpoints to upload datasets, trigger pipelines, or run live drift/actuals tracking (`predictions` table missing).
7. **Multi-Tenancy (`facility_id`):** Absent from `UserModel`, backend APIs, and Phase 2–7 pipelines.
8. **CI/CD & Containerization:** No `Dockerfile`s, `docker-compose.yml`, `.github/workflows/`, or `.env.example` exist in `healthtwin-ai/`.
9. **Design Docs on Disk:** `docs/HealthTwin_AI_PRD_SRS.md` and `docs/HealthTwin_AI_ML_Research_Blueprint.md` were not present inside `healthtwin-ai/docs/` on disk (only module READMEs and model cards exist).

---

## 8. Dependencies and Environment

- **Virtual Environment Created:** `healthtwin-ai/.venv` (Python `3.14.3`, Windows 64-bit).
- **Installed Packages:** All packages from `requirements.txt` and `backend/requirements-backend.txt` installed cleanly; `pip check` reports `No broken requirements found.`
  - Key installed versions: `pandas 3.1.2`, `numpy 2.5.5`, `scikit-learn 1.9.1`, `statsmodels 0.15.0`, `scipy 1.18.1`, `ruptures 1.1.9` (built wheel from source), `xgboost 3.4.1`, `lightgbm 4.7.0`, `catboost 1.2.10`, `optuna 5.1.0`, `mlflow 3.18.0`, `shap 0.54.1`, `fastapi 0.165.1`, `uvicorn 0.55.0`, `sqlalchemy 2.1.9`, `pydantic 2.14.4`, `pydantic-settings 2.16.4`, `python-jose 3.5.0`, `bcrypt 5.1.0`, `httpx 0.29.0`, `pytest 9.2.0`.
- **Dependency File Issues:**
  1. **Missing dependency:** `email-validator` (or `pydantic[email]`) is missing from `backend/requirements-backend.txt`, causing `ImportError` on `app.main` import.
  2. **Unused dependency:** `passlib[bcrypt]>=1.7` is pinned in `backend/requirements-backend.txt` even though `password_hasher.py` explicitly calls `bcrypt` directly due to `passlib`/`bcrypt` 4.x+ incompatibility.
  3. **Missing optional/planned dependencies (for future stages):** `streamlit`, `plotly` (installed transitively via `mlflow`/`optuna`, not declared in `requirements.txt`), `weasyprint`/`reportlab` (for PDF export), `torch` (intentionally optional for `DeepLearningGate`), `ruff`/`mypy`.
- **Missing Runtime Artifacts on Disk:**
  - `mlruns/` and `mlflow.db` (referenced by `mlflow_run_id` in `data/model_registry/*.json`) are not present on disk.
  - `data/scenarios/` does not exist yet.
  - `backend/data/healthtwin_backend.db` does not exist yet (created on app lifespan startup).

---

## 9. Risks

1. **Champion-to-Serving Breakage Risk (High):** On real UAC time-series data, ML or classical models (`XGBoost`, `LightGBM`, `SARIMA`, `ETS`) are likely to beat `seasonal_naive`. Currently `ForecastGenerator` will raise `HealthTwinError` for any non-baseline champion, breaking Phase 6, Phase 7, and the FastAPI `/forecast` API.
2. **Domain Misalignment Risk (High):** Using hospital parameters (`total_bed_capacity: 60`, `patients_per_nurse: 4.0`, `flu_season`, `admissions > 0` without UAC definitions) on HHS UAC data will produce meaningless capacity/resource/cost recommendations or silently fail schema validation.
3. **Security & Compliance Risk (High):** Unauthenticated self-registration with `role="administrator"`, default JWT `secret_key`, and empty `audit_logs` block any staging/production deployment.
4. **Synthetic-to-Real Leakage / Data Quality Risk (Medium):** `outlier_action: flag` in `pipeline_config.yaml` allows negative counts (`-5.0`) and invalid rates (`1.4`) into `processed_latest.csv`, and `Preprocessing._handle_duplicates` ignores `duplicate_check_columns`. Additionally, `processed_latest.csv` has 1 `NaT` date row.
5. **Cross-Platform Portability Risk (Medium):** Hardcoded `/home/claude/healthtwin-ai` in `backend/tests/conftest.py` and process-wide `os.chdir()` in `simulation_integration.py`.
6. **Python 3.14 / Pandas 3.1 Compatibility Risk (Low–Medium):** `CalendarFeatureGenerator` emits `Pandas4Warning` on `dayofweek`/`dayofyear`; `statsmodels` emits `FutureWarning` on tuple returns.

---

## 10. Recommended Execution Sequence

1. **Step 1 — Stabilize Phase 8 Environment & Security Repairs (Immediate Prerequisite):**
   - Add `email-validator` to `backend/requirements-backend.txt` (and remove unused `passlib` or document removal) and install into `.venv`.
   - Fix `backend/tests/conftest.py` to resolve project root dynamically via `Path(__file__).resolve().parents[2]` instead of `/home/claude/healthtwin-ai`.
   - Run and verify all 26 `backend/tests/` pass.
   - Lock down `POST /api/v1/auth/register` (force `VIEWER` on public registration; admin-only role creation/elevation) and wire `AuditLogModel` persistence via middleware or service hook.
   - Fix `Preprocessing._handle_duplicates` to respect `duplicate_check_columns` and drop/reject unparseable `NaT` dates; add regression tests.
2. **Step 2 — Generalize Model Serving & Registry Before UAC Modeling:**
   - Extend `BenchmarkModelRegistry` (or sibling artifact store) to persist fitted champion/challenger models and feature lists.
   - Extend `ForecastGenerator` to support classical (`ARIMA`, `SARIMA`, `ETS`) and feature-based ML champions (recursive feature updating for multi-step horizon forecasting) with proper uncertainty intervals.
   - Fix positional `X` alignment in `benchmark_pipeline.py` and `explainability_pipeline.py` to align on date index.
   - Support multi-target benchmarking across all configured UAC metrics (not just `target_columns[0]`).
3. **Step 3 — UAC Domain & Dataset Integration:**
   - Define the official UAC dataset schema, target metrics (children in HHS care, discharge/placement demand, CBP-to-HHS transfer vs. discharge imbalance, care-load pressure), and domain-appropriate capacity/resource/policy configs in dedicated YAML configs.
   - Re-run Phases 1–5 on the official UAC dataset (keeping synthetic reports separate and never mixing synthetic metrics with UAC metrics).
4. **Step 4 — Decision Intelligence, Digital Twin & Backend Alignment:**
   - Adapt Phase 6–7 engines (`capacity_engine`, `resource_planner`, `scenario_library`, `cost_engine`, `responsible_ai_checks`) and Phase 8 `_VALID_METRICS` / routes to UAC operational semantics.
   - Remove `os.chdir()` side effects from `simulation_integration.py`.
5. **Step 5 — Complete Missing PRD Deliverables:**
   - Implement PDF executive report generation (`FR-9`) and wire `/api/v1/reports/*/pdf`.
   - Build Streamlit Dashboard (`dashboard/`, `FR-8`) backed exclusively by the FastAPI API.
   - Add `Dockerfile`s, `docker-compose.yml`, `.env.example`, and CI workflow (`ruff`, `mypy`, `pytest`).
