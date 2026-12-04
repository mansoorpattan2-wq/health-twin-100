# UAC Operational Decision Boundaries & Non-Claims (`configs/uac_decision_config.yaml`)

## 1. Purpose
This document defines strict operational guardrails separating empirical data from hypothetical planning assumptions across the HHS Unaccompanied Alien Children (UAC) domain.

## 2. Missing Capacity & Staffing Data in Official Dataset
The official dataset `HHS_Unaccompanied_Alien_Children_Program.csv` contains **zero columns** describing:
- HHS emergency or standard shelter bed capacity
- Utilization percentages (`occupied_beds / total_beds`)
- Case-manager, clinician, or care-provider staffing headcounts or ratios
- Individual child placement Wait Times or Length-of-Stay distributions

## 3. Mandatory Phase 0.3 / 0.4 Decision Engine Guardrails
1. **Never fabricate real shortages:** HealthTwin AI must NEVER claim "real shelter bed shortage" or "staffing deficit" as an empirical fact derived from the official CSV.
2. **Label hypothetical scenario inputs explicitly:** Any downstream capacity pressure alerts (`care_load_elevated_percentile: 0.85`, `care_load_high_percentile: 0.95`, `sustained_positive_imbalance_obs: 5`, or user-entered bed ceilings in Digital Twin simulations) MUST carry `is_hypothetical_assumption: true` and UI/API disclaimers (`official_capacity_known: false`, `official_staffing_known: false`).
3. **Imbalance Proxy Caveat:** Operational alerts triggered by `transfer_discharge_imbalance_proxy` (`cbp_transfers - hhs_discharges`) must disclose that `cbp_transfers` does not identically match total HHS inflows on a 1:1 daily basis (`exact_identity_rate = 3.23%`, `corr = 0.2166`).
4. **Hard Exclusions:** Zero clinical diagnosis, zero individual child predictions, zero PII/child profiling.
