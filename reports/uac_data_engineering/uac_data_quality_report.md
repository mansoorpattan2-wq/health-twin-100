# UAC Official Dataset Data Quality Report

- **Run ID:** `d7a5dd8eba65`
- **Generated (UTC):** `2026-12-04T09:46:45.951806+00:00`
- **Overall Quality Score (Populated Observations):** **99.06%**
- **Source SHA256:** `061af0a97a1b3bda7a36f0ce8df08b6994847b0a4c402828cf2ef835d4947198`

## Structural Audit

- Raw CSV rows: `1170`
- Completely blank rows removed: `450`
- Populated observations retained: `720`
- Date span: `2023-01-12` to `2025-12-21` (`1075` calendar days, `355` missing calendar days)

## Dimension Scores

- **completeness:** `100.00%`
- **validity:** `100.00%`
- **uniqueness:** `100.00%`
- **consistency:** `100.00%`
- **timeliness_vs_5day_cadence:** `93.75%`

## Cadence & Accounting Policy Notes

- Agency reporting follows an irregular ~5-day/week schedule (predominantly Sun-Thu; Fri=2, Sat=0).
- 450 trailing blank rows (indices 720-1169) were removed with audit tracking.
- 355 calendar days without observations were NOT zero-filled, forward-filled, or interpolated.
- Raw file was stored newest-to-oldest (descending) and sorted ascending chronologically.
- All 720 populated HHS Care values were parsed from comma-formatted strings cleanly.

## Empirical Balance Accounting Check (1-Day Consecutive Steps)

- Consecutive 1-day steps evaluated: `558`
- Exact identity matches (`delta_hhs_care == cbp_transfers - hhs_discharges`): `18` (0.0323)
- Residual mean / median / std: `67.71` / `9.0` / `107.51`
- Pearson correlation (`delta_hhs_care` vs proxy): `0.2166`
