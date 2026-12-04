# HealthTwin AI — Explainability API & Dashboard Payload Contracts (Phase 0.4)

## 1. FastAPI ExplainX & Reliability Endpoints

Mounted under `/api/v1/uac` in `backend/app/presentation/api/v1/uac_routes.py`, delegating to `UACDomainService` (`backend/app/application/services/uac_services.py`) and `UACArtifactRepository` (`backend/app/infrastructure/integrations/uac_integration.py`).

| Endpoint | Minimum Role | Audit Logged | Query Params | Behavior & Validation |
| :--- | :---: | :---: | :--- | :--- |
| `GET /api/v1/uac/explain/{target}` | **`ANALYST`** | Yes (`uac.explain.serve:{target}:{type}_{h}`) | `horizon` (`1..30`), `horizon_type` (`obs\|cal`), `use_cache` (`bool`) | Returns `ExplainXResult` (`400` invalid target/horizon, `403` viewer, `status="unavailable"` if artifact missing). |
| `GET /api/v1/uac/reliability` | **`VIEWER`** | — | None | Compact reliability indicator summary (`0–100`, non-probability) across all `35` target × horizon pairs + empirical validation. |
| `GET /api/v1/uac/reliability/{target}` | **`VIEWER`** | — | Optional `horizon`, `horizon_type` | Detailed component breakdown (`accuracy`, `stability`, `bias`, `interval`, `freshness`) for target or single horizon. |
| `GET /api/v1/uac/diagnostics/{target}` | **`ANALYST`** | Yes (`uac.diagnostics.view:{target}:{...}`) | Optional `horizon`, `horizon_type` | Out-of-sample residual stats, ACF/PACF, Ljung–Box, heteroscedasticity, `|z|>2` outliers, `2024 vs 2025` split. |
| `GET /api/v1/uac/drift` | **`VIEWER`** | — | None | Reference (`2024`) vs Current (`2025`) PSI/KS/Levene drift, cadence invariance, error contraction, and `20` structured alerts. |
| `GET /api/v1/uac/regimes` | **`VIEWER`** | — | None | `2024 vs 2025` target regimes, PELT breaks, `27/35` model rank shifts, and `s=5` weekday alignment (`539/715 = 75.38%`). |
| `GET /api/v1/uac/interval-calibration/{target}` | **`VIEWER`** | — | Optional `horizon`, `horizon_type` | Rolling OOS conformal 80%/95% coverage + Wilson 95% CI, raw vs constrained bounds, and adaptive scaled comparison. |

**Security Guarantee:** Every response omits raw local filesystem paths (`C:\...`, `/home/...`) and credentials/secrets, and is verified by `backend/tests/test_uac_routes.py`.

---

## 2. Persisted Dashboard Payload Contracts (No Streamlit Built in Phase 0.4)

`reports/uac_explainability/uac_dashboard_contracts.json` defines 10 ready-to-consume schemas for Phase 0.5 Streamlit UI screens:
1. `1_champion_summary_card`
2. `2_explanation_waterfall_local`
3. `3_global_feature_importance_bar`
4. `4_reliability_gauge_breakdown`
5. `5_prediction_interval_band_chart`
6. `6_residual_diagnostics_panel`
7. `7_drift_alerts_table`
8. `8_regime_shift_comparison`
9. `9_seasonal_alignment_audit`
10. `10_causal_limitations_banner`
