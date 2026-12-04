# UAC Forecast Serving & Integration Specification (`src/uac/serving.py`)

## 1. Persisted Artifact Layout (`data/uac_model_registry/`)
- **`champion_{target}__{horizon_key}.json`:** Deterministic lookup manifest storing `target`, `horizon_key`, `horizon_type`, `horizon_value`, `champion_model`, `model_version`, `dataset_fingerprint`, `feature_version`, relative `artifact_path` (`artifacts/{run_id}_{model}_{target}__{horizon_key}.joblib`), walk-forward & locked metrics, and `80%`/`95%` conformal calibration metadata.
- **Standardized `BenchmarkModelRegistry` Compatibility:** All `35` `.joblib` bundles and `{run_id}_{target}__{h}_{model}.json` records deserialize via `BenchmarkModelRegistry.load_model(...)`.

## 2. Serving Contracts
- **`UACForecastServer(project_root).forecast(target, horizon_type, horizon_value)`:**
  - Validates `target` (`5` UAC targets), `horizon_type ∈ {"obs", "cal"}`, and `horizon_value` (`obs ∈ {1,2,3,6}`, `cal ∈ {7,14,30}`).
  - Computes next target timestamp and `horizon_obs` deterministically from Sun–Thu agency cadence.
  - Loads origin features via `build_origin_strict_features` for ML champions or `predict(horizon=horizon_obs)` for target-only champions, reconstructing residual deltas automatically for stock champions (`UACDirectHorizonForecaster`).
  - Returns `status = "unavailable"` cleanly (never fabricating predictions or substituting another target/horizon) if an artifact is missing.
- **Downstream Bridges Integrated:**
  - `ForecastGenerator.generate_uac(...)` in `src/decision_engine/forecast_generator.py` (raises `ModelPredictionError` if unavailable)
  - `generate_uac_forecast(...)` & `get_uac_champion_metadata()` in `backend/app/infrastructure/integrations/forecast_integration.py`

## 3. FastAPI Endpoints (`backend/app/presentation/api/v1/uac_routes.py`)
- `GET /api/v1/uac/champions` (`VIEWER+`): Lists all `35` champions without exposing internal paths.
- `GET /api/v1/uac/benchmarks` (`VIEWER+`): Exposes sanitized multi-horizon research rankings, DL exclusion, and cross-target diagnostics.
- `GET /api/v1/uac/forecast/{target}?horizon_type=obs|cal&horizon=1|2|3|6|7|14|30` (`ANALYST+`, audited via `AuditLogModel` as `uac.forecast.serve:{target}:{horizon_type}_{horizon}`): Serves point forecast, `80%` & `95%` bounds, timestamps, model/dataset versions, and evaluation/calibration metadata.
