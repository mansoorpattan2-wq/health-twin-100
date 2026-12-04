# HealthTwin AI — Phase 0.5 Pre-Implementation Audit
## Decision Intelligence & Scenario Simulation

**Audit Date:** 2026-12-04  
**Verified Checkpoint Before Edits:**
- **Git Commit:** `5bf8f58c9f7b4531f9df09cc91604c0dbad40442` (`feat(uac): implement ExplainX and forecast reliability`)
- **Working Tree:** Clean (verified via `git status --short`)
- **Recovery Archive:** `healthtwin-ai-phase0.4-recovery.zip` (`47,660,807` bytes, `941` tracked entries, CRC check `z.testzip() -> None`)
- **Pre-Phase Verification:** `259 / 259` tests reported passing (`221` ML/UAC + `38` backend)

---

## 1. Audited System Inventory & Reusable Components

### A. Existing UAC Platform (`src/uac/`)
1. **Forecast Serving (`src/uac/serving.py`):** `UACForecastServer` cleanly loads any of the `35` target × horizon champion manifests (`5` targets × `7` horizons: `obs_1, obs_2, obs_3, obs_6, cal_7d, cal_14d, cal_30d`) with origin `2025-12-21`, returning point forecasts, 80%/95% rolling OOS conformal intervals, and version provenance. Verified live across `obs_1` (`hhs_care_population=2486.62 [2405.33, 2567.91]`, `hhs_discharges=8.51 [-40.76, 57.79]`, `cbp_custody_population=23.43`, `cbp_transfers=7.51`, `transfer_discharge_imbalance_proxy=7.84`) and `cal_7d`.
2. **ExplainX (`src/uac/explainx.py` & `reports/uac_explainability/uac_explainx_summary.json`):** `35/35` ready model-specific explanations (`11` TreeSHAP with `0.0` reconstruction error, `3` Linear Ridge, `11` Statistical, `10` Baselines).
3. **Reliability & Interval Audits (`src/uac/reliability.py` & `reports/uac_explainability/uac_reliability_report.json`):** Explicit composite `reliability_indicator` (`0–100`, non-probability), small-sample warnings (`35/35` with `n=8–9` OOS evaluation origins), raw calibrated bounds vs non-negative constrained display bounds (never applied to signed `transfer_discharge_imbalance_proxy`).
4. **Residuals, Drift & Regimes (`src/uac/diagnostics_drift.py`):** `20` structured drift alerts (`1 INFO`, `5 WATCH`, `14 CRITICAL`), `27/35` 2024-vs-2025 winner shifts, Ljung–Box flag on `cbp_transfers:cal_7d` (`p=0.0116`), and `s=5` weekday alignment proof (`539/715 = 75.38%`).
5. **UAC Boundaries (`src/uac/domain.py`, `configs/uac_decision_config.yaml`):** Explicit flags `is_clinical_system: false`, `predicts_individual_children: false`, `official_capacity_known: false`, `official_staffing_known: false`.

### B. Legacy Prototype Modules Audited (Not Directly Reusable Without Domain Guardrails)
- `src/decision_engine/` (Phase 6) and `src/digital_twin/` (Phase 7): Designed around synthetic hospital metrics (`admissions`, `discharges`, `occupancy_rate`), bed capacity deltas, nurse staffing deltas, and hospital dollar cost engines. Reusing `bed_capacity_delta`, `nurse_delta`, or hospital cost tables on UAC data would violate Section 6 & Section 17 boundaries (inventing non-existent shelter capacity/staffing). Instead, we preserve legacy modules untouched for backward-compatible hospital tests (`backend/tests/test_ml_routes.py`) and build dedicated UAC decision intelligence and hypothetical scenario modules under `src/uac/`.

### C. Backend & Database Architecture Audited
- **ORM / Database (`backend/app/infrastructure/database/session.py`, `models.py`):** SQLAlchemy `DeclarativeBase` with `init_db()` -> `Base.metadata.create_all(bind=engine)` (`sqlite` by default via `settings.database_url`). Currently contains `users` (`UserModel`) and `audit_logs` (`AuditLogModel`), with no Alembic directory.
- **Compatibility:** Adding a `UACScenarioModel` (`uac_scenarios`) directly inside `models.py` reuses the single existing database engine, auto-initializes cleanly via existing `init_db()` in `create_app()` lifespan and test fixtures, requires zero separate database, and stores user identity, scenario assumptions, forecast/model/dataset/feature versions, and calculation outputs reproducibly.
- **API & RBAC (`backend/app/presentation/api/v1/uac_routes.py`, `dependencies/deps.py`, `entities/user.py`):** Role hierarchy (`viewer < analyst < healthcare_manager < administrator`), JWT auth, `AuditService.log_event`, and zero local path exposure conventions are established and tested (`38/38`).

---

## 2. Missing Capabilities (To Deliver in Phase 0.5)

1. Dedicated `src/uac/decision_intelligence.py` transforming Phase 0.1–0.4 artifacts into uncertainty-aware forecast interpretations, categorized operational signals, and evidence-linked review recommendations.
2. Dedicated `src/uac/scenario_simulation.py` supporting validated what-if scenarios (`transfer_increase`, `transfer_decrease`, `discharge_increase`, `discharge_decrease`, `combined_transfer_discharge`, `custom_percentage`, and `custom_absolute`), explicit validation bounds (no silent input clamping), baseline/scenario comparisons, and persisted storage contracts.
3. Dedicated orchestration & chart generation (`src/uac/decision_pipeline.py`) exporting JSON artifacts, `8` Streamlit-ready dashboard contracts, and research figures under `reports/uac_decision_engine/`.
4. Persistent `UACScenarioModel` + repository helper in the existing SQLAlchemy DB and `7` new FastAPI endpoints under `/api/v1/uac/*` with Pydantic schemas, RBAC, and audit logging.
5. `8` Phase 0.5 documentation deliverables + comprehensive tests across all decision, scenario, validation, DB, API, RBAC, and regression requirements.

---

## 3. Data Availability & Scenario Simulation Limitations

1. **No Shelter Capacity, Staffing, or Budget Data:** Thresholds and signals MUST rely exclusively on empirical UAC series percentiles, recent rolling baselines (`20`-obs / `2025` regime), interval widths, reliability scores, and drift alerts—never fabricated bed counts or occupancy ratios.
2. **Non-Identity Proxy Boundary:** `transfer_discharge_imbalance_proxy = cbp_transfers - hhs_discharges` is NOT a closed HHS mass-balance identity (`cbp_transfers` need not equal total HHS admissions, and HHS exits other than standard discharges are unrecorded). Scenario arithmetic MUST explicitly state that adjusting CBP transfers does NOT determine HHS care population.
3. **Linear Arithmetic vs Structural Equilibrium:** What-if scenario outputs represent deterministic baseline arithmetic (`baseline * (1 + pct/100)` or `baseline + abs_delta`), NOT retrained causal models or policy forecasts.
4. **Wide Low-Volume 2025 Intervals:** Because 2024 high-volume residuals produce `obs_1` 80% conformal half-widths around `±49` to `±84` against `2025-12-21` flow levels of `7.5–23.4`, high-uncertainty signals (`relative_width > 0.30`) trigger genuinely across low-volume flows and must be communicated cleanly alongside non-negative presentation vs raw bounds.

---

## 4. Implementation Risks & Mitigations

| Risk | Impact | Mitigation |
| :--- | :--- | :--- |
| Confusing scenario arithmetic with live forecast | Operational misinterpretation | Separate `output_type: "hypothetical_scenario_arithmetic"` from `"persisted_champion_forecast"`, enforce disclaimers and limitations on every record. |
| Invalid negative scenario counts | Physically impossible count outputs | Reject inputs producing negative scenario counts for the 4 non-negative targets with clear HTTP `400`/`422` validation errors (while allowing negative values on `transfer_discharge_imbalance_proxy`). |
| Silent input clamping | Hidden user intent distortion | Validate finite numeric bounds (`[-95%, +500%]` etc.) strictly; raise explicit `ValueError` instead of clamping user inputs. |
| Separate conflicting DB file | Broken persistence / tests | Extend existing `models.py` (`UACScenarioModel`) on existing `SessionLocal` / `Base.metadata.create_all`. |

---

## 5. Planned Execution Sequence

1. Add `configs/uac_decision_intelligence_config.yaml` with explicit empirical thresholds and scenario validation limits.
2. Build `src/uac/decision_intelligence.py` (forecast interpretation, operational signals, rule-based review recommendations, uncertainty context).
3. Build `src/uac/scenario_simulation.py` (6 scenario modes, strict validation, combined proxy arithmetic, multi-scenario comparison).
4. Build `src/uac/decision_pipeline.py` & execute it to persist reports, 8 dashboard contracts, and research figures (`reports/uac_decision_engine/`).
5. Extend `models.py` (`UACScenarioModel`), Pydantic schemas, `UACArtifactRepository`, `UACDomainService`, and add all 7 `/api/v1/uac/*` routes.
6. Build thorough ML, validation, DB, API, RBAC, and regression tests; execute all test suites + health/serving smoke verification.
7. Write all 8 required docs + update `docs/IMPLEMENTATION_STATUS.md`, commit cleanly, and build `healthtwin-ai-phase0.5-recovery.zip`.
