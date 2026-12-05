# Phase 0.6 Live UI & Visual Quality Review Checklist

**Inspection Environment:** Local FastAPI (`http://127.0.0.1:8000`) + Streamlit (`http://127.0.0.1:8501`) driven via headless Google Chrome (`1440×900` desktop + `768×1024` responsive tablet) using dev Demo Viewer & Demo Analyst authentication (`captured_at_utc: 2026-12-05T12:01:01Z`).  
**Metrics File:** `ui_review_metrics.json` (`9` full views + `5` warm switches verified cleanly, **`0` console errors**, **`0` Streamlit runtime exceptions**, **`6/6` automated UX/data-integrity assertions passing**).

---

## Visual & Functional Verification Checklist

| Item | Status | Observed Verification Notes & Fixes Applied |
| :--- | :---: | :--- |
| **Typography & Hierarchy** | PASS | Elevated readable typography (`.ht-kpi-value: 1.62rem`, `.ht-body-text: 0.90rem`, `.ht-kpi-sub: 0.83rem`), restrained solid obsidian dark canvas (`#070E17`) and institutional light mode (`#F3F6FA`), crisp `tabular-nums`, and 6px architectural card corners. |
| **Left Sidebar & Navigation** | PASS | All 8 Mission Control modules stay fixed in the expanded left sidebar (`01 · Executive Overview` .. `08 · Reports & Admin`), reset cleanly to Overview on sign-out, and sync target/horizon across screens via `synced_selectbox()` (fixing Streamlit's dynamic `index=` mount bug). |
| **Executive Overview Separation** | PASS | Clear 3-column division: Left Target Roster (`Latest Obs`, Raw vs Display Floor PI, `Rel. Index (0–100, Not Prob)` without `%`), Center Dominant Trajectory (`415px`, Origin + Target Obs vertical markers, explicit raw vs display toggle), Right Model Interpretation & Review Actions + collapsed `Technical Evidence & Traceability` expander. |
| **Forecast Explorer & Data Integrity** | PASS | Dominant `460px` trajectory with Origin marker, Target Observation marker, unified hover tooltips, `%b %d, %Y` dates, obs-step (`1,2,3,6`) vs calendar (`7,14,30d`) offset clarity, separate Raw vs Non-Negative Display Floor (`>=0`) readout (`[-45.2, 82.2]` vs `[0.0, 82.2]` on `hhs_discharges`), signed `transfer_discharge_imbalance_proxy`, and explicit small-sample conformal disclosures. |
| **ExplainX 4-Section Redesign** | PASS | Cleanly organized into **A. Forecast Explanation** (explicitly distinguishing SHAP Base Value from Latest Observed value), **B. Model Methodology & SHAP Applicability** (explaining why TreeSHAP applies to trees while SHAP is never invented for SARIMA/statistical/baseline models), **C. Supporting Evidence** (recent observations, residual bias/Ljung–Box, consistency check), and **D. Reliability & Limitations**, with raw JSON collapsed inside `Advanced Technical Details`. |
| **Reliability & Drift Refinement** | PASS | Screen 04 displays metric definitions, historical vs locked 2025 MAE, calibration/evaluation sample sizes (`n_cal`, `n_eval`), zero probability `%` on 0–100 index, and explicit non-guarantee disclosure. Screen 05 identifies affected variables, comparison periods, measurement cutoff dates, and supporting PSI/KS evidence on every CRITICAL card. |
| **Dark / Light Theme Support** | PASS | Sidebar `Dark Theme` toggle switches canvas, cards, typography, and Plotly chart backgrounds cleanly without extra reruns (`09b_light_theme.png`); Streamlit BaseWeb selectboxes retain dark contrast from `[theme] base="dark"` in `.streamlit/config.toml` with legible white text. |
| **RBAC, Scenarios, Reports & `768px`** | PASS | `Demo Viewer` verified read-only on Screen 06 (`viewer_rbac_read_only: true`), `Demo Analyst` persisted live scenario + generated live ReportLab PDF, and `09_responsive_768w.png` rendered cleanly with zero horizontal clipping. |

---

## Measured Live Performance (`ui_review_metrics.json`)
- `01_executive_overview_2d`: **`1,336.0 ms`** cold / **`701.8 ms`** warm switch
- `02_forecast_explorer` *(incl. Discharges -> Care switch)*: **`2,015.9 ms`** / **`729.2 ms`** warm switch
- `03_explainx`: **`774.1 ms`** (`830.7 ms` warm)
- `04_reliability_intelligence`: **`841.3 ms`** (`729.2 ms` warm)
- `05_drift_regime_monitoring`: **`812.8 ms`** (`715.4 ms` warm)
- `06_scenario_simulator` *(incl. live `POST /scenarios` SQLite persist)*: **`1,424.6 ms`**
- `07_decision_intelligence`: **`719.5 ms`**
- `08_reports_and_admin` *(incl. live ReportLab PDF export)*: **`1,551.8 ms`**