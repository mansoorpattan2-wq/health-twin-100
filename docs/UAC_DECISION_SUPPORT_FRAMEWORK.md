# HealthTwin AI — Decision Support & Governance Framework (Phase 0.5)

## 1. Evidence-Linked Review Rules (Non-Autonomous)

`UACDecisionIntelligenceEngine.generate_recommendations()` converts verified forecasts, reliability metrics, and monitoring signals into **planner review suggestions**, strictly bounded away from autonomous policy directives or fabricated operational resources.

Across the `35` target × horizon pairs executed in `uac_decision_insights_summary.json`, **`80` review recommendations** were generated:
1. **High Forecast Uncertainty / Small Conformal Window (`rec_*_interval_range`):** Triggered whenever `relative_width_80 >= 0.30` or `evaluated_sample_size < 15`, advising analysts to present full 80%/95% interval bounds alongside point estimates.
2. **Elevated-Caution Reliability (`rec_*_weak_reliability`):** Triggered whenever `reliability_indicator < 60.0` (e.g., `hhs_discharges cal_7d = 58.38`, `cbp_custody_population cal_7d = 59.06`, `transfer_discharge_imbalance_proxy cal_7d = 58.56`), prominently disclosing the reliability band and recommending short-horizon cross-checks.
3. **Distribution Shift & Degradation Alert (`rec_*_drift_review`):** Triggered by critical `2024 vs 2025` target PSI shifts or residual autocorrelation flags (`cbp_transfers:cal_7d`, Ljung–Box `p = 0.0116`), recommending inspection of Phase 0.4 drift/regime reports before relying on multi-week horizons.
4. **Routine Cadence Monitoring (`rec_*_routine`):** Emitted when no acute uncertainty/drift trigger fires.
5. **Missing Artifact Safety Rule (`rec_*_unavailable`):** Explicitly advises restoring missing champion manifests rather than substituting models.

---

## 2. Hard Non-Fabrication Guardrails

Every recommendation carries `supporting_references` (`champion_model`, `model_version`, `dataset_version`, `reliability_indicator`, `calibration_sample_size`, `evaluated_sample_size`) and `limitations`. The engine **never invents or references**:
- Shelter bed capacity or facility occupancy rates
- Nurse / case-worker staffing headcounts
- Monetary costs or budget ceilings
- Individual child risk, demographics, or clinical diagnoses
- Unobserved government policy changes
