# HealthTwin AI — Executive PDF Reporting Specification (Phase 0.6)

**Generator Service:** [`src/uac/pdf_reporting.py`](../src/uac/pdf_reporting.py) (`UACPDFReportGenerator`, powered by ReportLab `5.1.3`)  
**API Endpoint:** `GET /api/v1/uac/reports/pdf` (`VIEWER+`, audit-logged `uac.reports.pdf:{report_type}:{target}`)

---

## 1. Supported Report Templates

1. **`executive`** — Full 14-section operational brief (title/date, provenance, non-clinical/non-probability disclaimers, `cal_7d` historical/forecast summary across all 5 targets, `5 × 7` multi-horizon matrix, reliability & small-sample `n=8–9` conformal audit, ExplainX attribution posture, `2024 vs 2025` drift PSI & `s=5` weekday alignment (`539/715 = 75.38%`), priority decision recommendations, saved/reference scenarios labeled `HYPOTHETICAL SCENARIO — NOT AN ACTUAL FORECAST`, and methodology/caveats). Verified live PDF output: **`187,914` bytes** via FastAPI.
2. **`forecast_summary`** — Multi-horizon matrix & historical-to-forecast trend visual.
3. **`reliability`** — Composite `reliability_indicator` audit, `5 × 7` heatmap, and Wilson 95% CI coverage chart.
4. **`drift_regime`** — Drift PSI tables, regime rank shift analysis (`27/35`), and `s=5` alignment chart.
5. **`scenario_comparison`** — Side-by-side table of saved DB scenarios (or reference suite) + comparison chart.
6. **`target_focus`** — Deep-dive filtered by single `target` and optional observed `date_start` / `date_end`.

---

## 2. Print Quality & Governance Controls

- Consistent institutional top chrome and bottom footer with **`Page X of Y`** numbering (`_NumberedCanvas`).
- Strict epistemic accuracy: never calls a scenario a forecast, never calls `reliability_indicator` a probability, and never fabricates facility beds, staffing, or costs.
