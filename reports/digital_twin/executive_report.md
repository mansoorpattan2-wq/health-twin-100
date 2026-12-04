# HealthTwin AI — Digital Twin Executive Report

*Generated: 2026-07-26T09:51:13.544731+00:00 | Run ID: b55a524a63dd | Pipeline version: 1.0.0*

## Executive Summary

Simulated 5 scenario(s) (including baseline). Best scenario: **baseline** (composite score 0.787).

## Scenarios Simulated

- `baseline`: No changes applied — current operational trajectory.
- `flu_season`: Seasonal flu surge - sustained admissions increase.
- `emergency_surge`: Sudden emergency surge event.
- `resource_expansion`: Facility expands bed capacity and staffing.
- `staff_shortage`: Unplanned staff shortage (illness, attrition).

## Simulation Methodology

Every scenario is propagated through the identical Phase 6 decision chain (Capacity -> Risk -> Resource Planning -> Recommendations -> Priority -> Confidence -> Policy), reusing those engines directly rather than reimplementing decision logic. Baseline is scenario zero, computed via the same code path as every other scenario.

## Forecast Comparison

| Scenario | Admissions | Occupancy | Capacity | Risk | Confidence | Cost/day | Shortfall | Recs | Alerts |
|---|---|---|---|---|---|---|---|---|---|
| baseline | 47.6 | 68.0% | normal | moderate | 72 | $8,300 | -9.1% | 1 | 3 |
| flu_season | 61.9 | 93.0% | critical | moderate | 68 | $14,748 | +24.4% | 4 | 4 |
| emergency_surge | 76.2 | 120.8% | critical | high | 52 | $60,681 | +61.6% | 4 | 5 |
| resource_expansion | 47.6 | 54.4% | normal | moderate | 72 | $23,300 | -31.8% | 1 | 3 |
| staff_shortage | 47.6 | 68.0% | normal | moderate | 67 | $11,240 | +36.4% | 2 | 3 |

## Risk Comparison

- `baseline`: moderate (score=0.267)
- `flu_season`: moderate (score=0.458)
- `emergency_surge`: high (score=0.649)
- `resource_expansion`: moderate (score=0.267)
- `staff_shortage`: moderate (score=0.397)

## Capacity Analysis

- `baseline`: normal (health=90.2%)
- `flu_season`: critical (health=56.9%)
- `emergency_surge`: critical (health=56.9%)
- `resource_expansion`: normal (health=90.2%)
- `staff_shortage`: normal (health=90.2%)

## Resource Analysis

### Resource Simulation — `baseline`

**Utilization:**

- medical_staff_nurses: 90.9%
- case_workers: 90.9%
- support_staff: 90.9%
- beds: 72.7%

**Optimization suggestions:**

  None needed — no shortfalls detected.

All resource types are adequately provisioned for projected peak demand.

### Resource Simulation — `flu_season`

**Utilization:**

- medical_staff_nurses: 124.4%
- case_workers: 124.4%
- support_staff: 124.4%
- beds: 99.5%

**Optimization suggestions:**

- medical_staff_nurses: add 2.9 to resolve shortfall (utilization after fix: 100.0%)
- case_workers: add 1.0 to resolve shortfall (utilization after fix: 100.0%)
- support_staff: add 1.5 to resolve shortfall (utilization after fix: 100.0%)

3 resource type(s) require adjustment to fully meet projected peak demand.

### Resource Simulation — `emergency_surge`

**Utilization:**

- medical_staff_nurses: 161.6%
- case_workers: 161.6%
- support_staff: 161.6%
- beds: 129.3%

**Optimization suggestions:**

- medical_staff_nurses: add 7.4 to resolve shortfall (utilization after fix: 100.0%)
- case_workers: add 2.5 to resolve shortfall (utilization after fix: 100.0%)
- support_staff: add 3.7 to resolve shortfall (utilization after fix: 100.0%)
- beds: add 17.6 to resolve shortfall (utilization after fix: 100.0%)

4 resource type(s) require adjustment to fully meet projected peak demand.

### Resource Simulation — `resource_expansion`

**Utilization:**

- medical_staff_nurses: 68.2%
- case_workers: 60.6%
- support_staff: 68.2%
- beds: 58.2%

**Optimization suggestions:**

  None needed — no shortfalls detected.

All resource types are adequately provisioned for projected peak demand.

### Resource Simulation — `staff_shortage`

**Utilization:**

- medical_staff_nurses: 136.4%
- case_workers: 90.9%
- support_staff: 136.4%
- beds: 72.7%

**Optimization suggestions:**

- medical_staff_nurses: add 2.9 to resolve shortfall (utilization after fix: 100.0%)
- support_staff: add 1.5 to resolve shortfall (utilization after fix: 100.0%)

2 resource type(s) require adjustment to fully meet projected peak demand.


## Cost Analysis

### Cost Breakdown — `baseline` (per day)

- Staffing: $8,300
- Capacity expansion: $0
- Emergency response: $0
- Unresolved shortfall penalty: $0
- **Total: $8,300/day**
- Cost per occupied bed: $203.56

### Cost Breakdown — `flu_season` (per day)

- Staffing: $8,300
- Capacity expansion: $0
- Emergency response: $0
- Unresolved shortfall penalty: $6,448
- **Total: $14,748/day**
- Cost per occupied bed: $264.31

### Cost Breakdown — `emergency_surge` (per day)

- Staffing: $8,300
- Capacity expansion: $0
- Emergency response: $15,000
- Unresolved shortfall penalty: $37,381
- **Total: $60,681/day**
- Cost per occupied bed: $837.11

### Cost Breakdown — `resource_expansion` (per day)

- Staffing: $11,300
- Capacity expansion: $12,000
- Emergency response: $0
- Unresolved shortfall penalty: $0
- **Total: $23,300/day**
- Cost per occupied bed: $571.43

### Cost Breakdown — `staff_shortage` (per day)

- Staffing: $6,000
- Capacity expansion: $0
- Emergency response: $0
- Unresolved shortfall penalty: $5,240
- **Total: $11,240/day**
- Cost per occupied bed: $275.65


## Recommendation Comparison

### Impact of `flu_season` vs. baseline

- Admissions forecast change: +30.0%
- Occupancy forecast change: +0.3 percentage points
- Capacity health delta: -33.3% (status changed)
- Risk score delta: +0.191
- Confidence score delta: -3.6
- Cost delta: $+6,448/day
- Resource shortfall delta: +33.5%
- New alerts: 1, new recommendations: 3

**Operational impact:** A 30.0% increase in admissions demand shifts average occupancy by +0.3 percentage points. Capacity status shifts to **CRITICAL**.

**Decision impact:** Decision Confidence decreases by 3.6 points. 3 additional recommendation(s) are triggered relative to baseline.

### Impact of `emergency_surge` vs. baseline

- Admissions forecast change: +60.0%
- Occupancy forecast change: +0.5 percentage points
- Capacity health delta: -33.3% (status changed)
- Risk score delta: +0.382 (level changed)
- Confidence score delta: -19.4
- Cost delta: $+52,381/day
- Resource shortfall delta: +70.7%
- New alerts: 2, new recommendations: 3

**Operational impact:** A 60.0% increase in admissions demand shifts average occupancy by +0.5 percentage points. Capacity status shifts to **CRITICAL**.

**Decision impact:** Decision Confidence decreases by 19.4 points. Overall risk level changes to **HIGH**. 3 additional recommendation(s) are triggered relative to baseline.

### Impact of `resource_expansion` vs. baseline

- Admissions forecast change: +0.0%
- Occupancy forecast change: -0.1 percentage points
- Capacity health delta: +0.0%
- Risk score delta: +0.000
- Confidence score delta: +0.0
- Cost delta: $+15,000/day
- Resource shortfall delta: -22.7%
- New alerts: 0, new recommendations: 0

**Operational impact:** A 0.0% no change in admissions demand shifts average occupancy by -0.1 percentage points.

**Decision impact:** Decision Confidence is unchanged by 0.0 points. 0 additional recommendation(s) are triggered relative to baseline.

### Impact of `staff_shortage` vs. baseline

- Admissions forecast change: +0.0%
- Occupancy forecast change: +0.0 percentage points
- Capacity health delta: +0.0%
- Risk score delta: +0.130
- Confidence score delta: -4.2
- Cost delta: $+2,940/day
- Resource shortfall delta: +45.5%
- New alerts: 0, new recommendations: 1

**Operational impact:** A 0.0% no change in admissions demand shifts average occupancy by +0.0 percentage points.

**Decision impact:** Decision Confidence decreases by 4.2 points. 1 additional recommendation(s) are triggered relative to baseline.


## Best Scenario

# Recommendation Optimizer

## Best Scenario: `baseline`

- Composite score: 0.787
- Highest composite score (0.787) among viable scenarios; strongest component: feasibility.

## Runner-up Scenarios

- `resource_expansion` (score=0.738): Viable (score=0.738) but below the top-ranked scenario.
- `staff_shortage` (score=0.671): Viable (score=0.671) but below the top-ranked scenario.
- `flu_season` (score=0.587): Viable (score=0.587) but below the top-ranked scenario.

## Rejected Scenarios

- `emergency_surge`: Composite score 0.339 falls below the rejection threshold (0.35); weakest component: risk.

## Decision Confidence

- `baseline`: 72/100
- `flu_season`: 68/100
- `emergency_surge`: 52/100
- `resource_expansion`: 72/100
- `staff_shortage`: 67/100

## Responsible AI Notes

This Digital Twin is decision-support only. All scenario outputs are transparent, formula-based recalculations of Phase 6's real engines — never a new black-box model. It must never be used to justify clinical or patient-level decisions, only operational capacity/resource planning.

## Limitations

- Forecast recalculation under scenarios uses a documented, transparent net-flow multiplier model, not a re-trained forecasting model — extreme multipliers push it outside the range it was designed for.
- Cost figures are illustrative unit-cost x quantity estimates, not a certified financial model.
# Policy Compliance Across Scenarios

- `baseline`: 1/4 POLICIES TRIGGERED — drift_review_policy
- `flu_season`: 3/4 POLICIES TRIGGERED — confidence_floor_policy, drift_review_policy, staffing_shortage_policy
- `emergency_surge`: 3/4 POLICIES TRIGGERED — confidence_floor_policy, drift_review_policy, staffing_shortage_policy
- `resource_expansion`: 1/4 POLICIES TRIGGERED — drift_review_policy
- `staff_shortage`: 3/4 POLICIES TRIGGERED — confidence_floor_policy, drift_review_policy, staffing_shortage_policy

## Future Monitoring

- Re-run this pipeline whenever Phase 6's baseline forecast or Trust Score changes materially.
- Feed the best scenario back into Phase 6 as a candidate policy update for Phase 8 review.
