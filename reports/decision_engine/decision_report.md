# HealthTwin AI — Decision Intelligence Report

*Generated: 2026-07-22T03:44:28.068951+00:00 | Run ID: 55c0187ee88f | Pipeline version: 1.0.0*

## Executive Summary

Capacity status: NORMAL. Overall risk: MODERATE. Decision Confidence: 72/100 (Reliable — recommendations are actionable with routine review). Top priority action: review_model. Forecast generated using Phase 4 champion model `seasonal_naive`, Trust Score 81/100 (Phase 5).

## Forecast Summary

Admissions forecast (next 30 days): 52.0 to 53.0, historical mean 43.4. Confidence bands are approximate (derived from historical residual spread; `seasonal_naive` does not natively support intervals).

## Capacity Overview

# Capacity Intelligence Report

**Status: NORMAL** (Health Score: 90.2%)

- Current occupancy: 65.0%
- Available capacity: 21 beds
- Capacity buffer: 35.0%
- Rolling trend: rising (slope=0.0059/day)
- Peak forecast occupancy: 72.7% on 2025-02-09
- Expected stress day(s): none

## Health Subscores

- Current Headroom: 100.0%
- Forecast Headroom: 100.0%
- Trend Stability: 70.7%

## Operational Summary

Capacity is NORMAL: current 65.0%, forecast peak 72.7%; trend is rising.


## Risk Assessment

# Risk Assessment

**Overall Risk: MODERATE** (score=0.27)

Overall risk is MODERATE, driven most by operational_risk (critical, score=0.90). Evidence: {'drift_severity': 'significant'}.

## Risk Dimensions

- **capacity_risk**: low (0.10) — {'capacity_health_score': 0.9024}
- **forecast_risk**: moderate (0.29) — {'interval_width_ratio': 0.2885}
- **operational_risk**: critical (0.90) — {'drift_severity': 'significant'}
- **staffing_risk**: low (0.00) — {'staffing_shortfall_ratio': -0.0907}
- **resource_risk**: low (0.00) — {'resource_shortfall_ratio': -0.0907}
- **prediction_uncertainty**: moderate (0.30) — {'prediction_stability_cv': 0.3033}

## Operational Recommendations

### Review Model — severity: critical

- **Reason:** operational_risk rated CRITICAL even though overall composite risk is moderate — an individually critical dimension should not be averaged away by other low-risk dimensions.
- **Evidence:** {'operational_risk': {'drift_severity': 'significant'}}
- **Confidence:** 70%
- **Expected impact:** Ensures a critical individual risk factor (e.g. significant drift) is not silently masked by an otherwise-moderate overall score.


## Priority Actions

1. **review_model** (urgent, score=78) — Immediate (within 24-48 hours)

## Confidence Analysis

# Decision Confidence

**71.5 / 100** — Reliable — recommendations are actionable with routine review

## Components

- Forecast Confidence: 71.1%
- Trust Score: 80.6%
- Interval Width: 71.1%
- Drift: 20.0%
- Data Quality: 99.7%
- Explainability Stability: 99.7%

Decision Confidence is 71.5/100 (Reliable — recommendations are actionable with routine review). The weakest contributing factor is drift (20.0%) — improving this would raise confidence in this decision cycle's recommendations the most.

## Resource Planning

# Resource Planning Report

No resource shortages projected within the forecast horizon at current staffing/bed assumptions.

## Projections

- **medical_staff_nurses**: current=12.0, peak need=10.9 on 2025-02-09, shortfall=-1.1 (-9.1%) — Current medical_staff_nurses allocation is adequate for projected need
- **case_workers**: current=4.0, peak need=3.6 on 2025-02-09, shortfall=-0.4 (-9.1%) — Current case_workers allocation is adequate for projected need
- **support_staff**: current=6.0, peak need=5.5 on 2025-02-09, shortfall=-0.5 (-9.1%) — Current support_staff allocation is adequate for projected need
- **beds**: current=60.0, peak need=43.6 on 2025-02-09, shortfall=-16.4 (-27.3%) — Current beds allocation exceeds projected need by 27.3% — no action needed

## Early Warnings

⚠️ **[WARNING] admission_surge_detected**: Admissions forecast to rise 24.5% above historical average, peaking at 54.0 on 2025-02-07. — *Action: Verify staffing coverage for the peak date; consider pre-positioning additional resources.*
⚠️ **[WARNING] feature_drift_detected**: 119 feature(s) show significant distributional drift versus earlier history. — *Action: Review Phase 5's drift report; consider retraining the champion/challenger models.*
🚨 **[CRITICAL] prediction_drift_detected**: Model output distribution has shifted significantly between early and late history. — *Action: Schedule a model review; do not increase reliance on this forecast until reviewed.*

## Policy Evaluation

**1 policy triggered.**

- **capacity_threshold_policy** [🟢 not triggered]: If capacity utilization exceeds the configured stress threshold → no action required
- **confidence_floor_policy** [🟢 not triggered]: If Decision Confidence Score drops below the autonomy floor → no action required
- **drift_review_policy** [🔴 TRIGGERED]: If significant prediction drift is detected → Suspend automated recommendation delivery pending model review.
- **staffing_shortage_policy** [🟢 not triggered]: If a staffing shortage is predicted above the configured threshold → no action required

## Responsible AI Notes

All recommendations in this report are decision-support only, generated by transparent, evidence-linked rules — not a black-box model. This system informs operational capacity and staffing planning; it must never be used for clinical or patient-level decisions. Every recommendation cites the specific evidence that triggered it (see Operational Recommendations above) and carries an explicit confidence level so a human reviewer can weigh how much to rely on it.

## Future Monitoring Recommendations

- Re-run this pipeline whenever Phase 4 promotes a new champion or Phase 5's Trust Score changes materially.
- Track Decision Confidence Score trend cycle-over-cycle; a sustained decline should trigger the same review the confidence_floor_policy would require in a single cycle.
- Feed the dashboard payload from this run into Phase 7's Scenario Simulation Engine as the baseline against which simulated interventions are compared.
