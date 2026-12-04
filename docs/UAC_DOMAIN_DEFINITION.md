# UAC Domain Definition — HealthTwin AI

## 1. Official Project Identity
- **Project Name:** HealthTwin AI
- **Official Title:** Predictive Forecasting of Care Load & Placement Demand
- **Application Domain:** U.S. Department of Health and Human Services (HHS) — Unaccompanied Alien Children (UAC) Program
- **System Class:** Aggregated operational planning, demand forecasting, and scenario decision-support platform.

## 2. Canonical Data Mapping (`src/uac/domain.py`)

| Raw CSV Header | Canonical Identifier | Agency | Measure Type | Role | Caveat |
|---|---|---|---|---|---|
| `Date` | `date` | Shared | Observation Date | Time key | Sorted descending in raw CSV; irregular ~5-day Sun–Thu cadence |
| `Children apprehended and placed in CBP custody*` | `cbp_apprehensions` | CBP | Flow | Upstream driver | Retains footnote asterisk (`*`) in source header |
| `Children in CBP custody` | `cbp_custody_population` | CBP | Stock | Secondary target | Upstream CBP holding load |
| `Children transferred out of CBP custody` | `cbp_transfers` | CBP | Flow | Secondary target | Not 1:1 equivalent to total HHS inflows on daily balance |
| `Children in HHS Care` | `hhs_care_population` | HHS | Stock | **Primary target** | Comma-formatted integers in raw CSV (`"6,566"`) |
| `Children discharged from HHS Care` | `hhs_discharges` | HHS | Flow | **Primary target** | Daily sponsor/placement discharge volume |
| *(Derived)* `cbp_transfers - hhs_discharges` | `transfer_discharge_imbalance_proxy` | CBP/HHS | Derived Proxy | **Derived target** | Operational pressure proxy only (see accounting validation) |

## 3. Operational Forecasting Targets (Modeled Separately in Phase 0.3)
1. `hhs_care_population`
2. `hhs_discharges`
3. `cbp_custody_population`
4. `cbp_transfers`
5. `transfer_discharge_imbalance_proxy`

## 4. Explicit Domain Exclusions & Non-Claims
- **NOT a clinical diagnosis system:** Must NOT diagnose children or infer medical/clinical status.
- **NOT individual child-level prediction:** Must NOT predict individual children's behavior, length of stay, placement outcome, or risk.
- **NO individual profiling / PII:** Uses strictly aggregated program-level daily counts.
- **NO demographic inference:** Must NOT infer sensitive personal or protected characteristics.
- **NO unverified capacity/staffing shortage claims:** The official CSV provides **zero** HHS shelter bed capacity or staffing data; any downstream scenario planning threshold MUST be explicitly labeled a user-supplied hypothetical assumption.
