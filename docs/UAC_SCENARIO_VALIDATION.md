# HealthTwin AI — Scenario Validation & Safety Specification (Phase 0.5)

Implemented jointly in Pydantic schemas ([`backend/app/presentation/schemas/uac_schemas.py`](../backend/app/presentation/schemas/uac_schemas.py)) and core domain validator ([`src/uac/scenario_simulation.py`](../src/uac/scenario_simulation.py)).

---

## 1. Enforced Validation Rules (No Silent Clamping)

| Validation Dimension | Rule / Bound | Behavior on Violation |
| :--- | :--- | :--- |
| **Target Validation** | Must be in official `5` `UAC_TARGET_NAMES` | `ValueError` -> HTTP `400 Bad Request` |
| **Horizon Validation** | `obs` in `{1, 2, 3, 6}`; `cal` in `{7, 14, 30}` | `ValueError` -> HTTP `400 Bad Request` |
| **Finite Numbers** | Rejects `NaN`, `+inf`, `-inf` | `422 Unprocessable Entity` / `ValueError` |
| **Percentage Bounds** | Strictly `[-95.0%, +500.0%]` | Rejected with `ValueError` -> HTTP `400` (**NEVER silently clamped**) |
| **Absolute Bounds** | `\|delta\| <= 10,000` (stocks) / `<= 5,000` (flows & proxy) | Rejected with `ValueError` -> HTTP `400` (**NEVER silently clamped**) |
| **Duration Window** | `duration_obs` in `[1, 30]` | `422` / `ValueError` |
| **Parameter Exclusivity** | Single-target templates require **exactly ONE** of `adjustment_percentage` or `absolute_adjustment` | `ValueError` -> HTTP `400` |
| **Template Sign / Target Lock** | `transfer_increase` requires `cbp_transfers` & `> 0`; `discharge_decrease` requires `hhs_discharges` & `< 0`, etc. | `ValueError` -> HTTP `400` |
| **Non-Negative Physical Count Targets** | Resulting `adjusted_indicator < 0` rejected on `hhs_care_population`, `hhs_discharges`, `cbp_custody_population`, `cbp_transfers` | `ValueError` -> HTTP `400` |
| **Signed Proxy Exception** | Negative outputs (`adjusted_indicator < 0`) explicitly **permitted** on `transfer_discharge_imbalance_proxy` | Allowed (`signed_negative_allowed = True`) |
| **Missing Baseline Forecast** | Missing registry manifest / artifact checked cleanly | `RuntimeError` -> HTTP `404` (**never substitutes another model/horizon**) |
| **Comparison Size** | `1 <= len(scenarios) <= 10` | `ValueError` -> HTTP `400` / `422` |

All validation branches are explicitly verified in [`tests/uac/test_uac_decision_and_scenarios.py`](../tests/uac/test_uac_decision_and_scenarios.py) and [`backend/tests/test_uac_routes.py`](../backend/tests/test_uac_routes.py).
