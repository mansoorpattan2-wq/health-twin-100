# UAC Official Dataset Audit (`HHS_Unaccompanied_Alien_Children_Program.csv`)

## 1. Source Provenance
- **Located Path:** `C:\Users\manso\Downloads\HHS_Unaccompanied_Alien_Children_Program.csv` (retained in-place without duplication or modification)
- **File Size:** `32,960` bytes
- **SHA-256 Checksum:** `061af0a97a1b3bda7a36f0ce8df08b6994847b0a4c402828cf2ef835d4947198`
- **Pipeline Run ID:** `d7a5dd8eba65`

## 2. Re-Calculated Dataset Characteristics (Verified Against File)
- **Raw CSV Rows:** `1,170` rows × `6` columns
- **Completely Blank Rows:** `450` (contiguous trailing empty rows at zero-based indices `720`–`1169`), removed solely during UAC preprocessing with full audit record.
- **Populated Observation Rows:** `720` (indices `0`–`719`)
- **Raw Chronological Order:** **Descending** (`December 21, 2025` at top row `0` to `January 12, 2023` at row `719`), re-sorted ascending during UAC preprocessing.
- **Unique Populated Dates:** `720` (`0` duplicate dates; `0` unparseable dates)
- **Observed Date Range:** `2023-01-12` through `2025-12-21`
- **Calendar Span vs Missing Calendar Days:** `1,075` total calendar days; `355` calendar dates without observations (`720` populated dates).
- **Comma-Formatted Strings:** `720/720` populated rows of `Children in HHS Care` are comma-formatted strings (e.g., `"2,484"`, `"6,566"`). All other numeric columns contain `0` commas.
- **Nulls / Negatives / Non-Integers Among Populated Rows:** `0` empty cells, `0` negative values, `0` fractional values.

## 3. Empirical Summary Statistics (720 Populated Observations)

| Canonical Metric | Min | P25 | Median | Mean | P75 | Max | Std | Zeros |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `cbp_apprehensions` | 0 | 12.00 | 99.0 | 93.52 | 147.25 | 333 | 72.65 | 2 |
| `cbp_custody_population` | 7 | 36.00 | 193.0 | 171.49 | 263.25 | 531 | 126.35 | 0 |
| `cbp_transfers` | 0 | 14.00 | 157.0 | 128.67 | 199.25 | 440 | 97.32 | 3 |
| `hhs_care_population` | 1,972 | 2,467.75 | 6,406.5 | 6,061.27 | 8,010.25 | 11,516 | 2,833.07 | 0 |
| `hhs_discharges` | 0 | 19.75 | 181.0 | 173.41 | 267.00 | 505 | 125.70 | 1 |
| `transfer_discharge_imbalance_proxy` | -465 | -94.25 | -11.5 | -44.74 | 5.25 | 206 | 95.86 | 7 |

## 4. Reporting Cadence & Weekday Pattern
Reporting follows an irregular ~5-day/week schedule (`Sun`–`Thu`), typically omitting Friday and Saturday releases plus occasional holidays:
- **Weekday counts:** `Mon=145`, `Tue=149`, `Wed=147`, `Thu=147`, `Fri=2` (`2024-09-13`, `2025-04-11`), `Sat=0`, `Sun=130`.
- **Inter-observation gap distribution (`719` transitions):** `1 day=558`, `2 days=10`, `3 days=122`, `4 days=23`, `5 days=3` (`2023-03-07`, `2024-08-27`, `2025-05-27`), `6 days=1` (`2023-08-16`), `7 days=1` (`2025-06-17`), `10 days=1` (`2023-01-12 -> 2023-01-22`).

## 5. Balance-Accounting Verification
Across all `558` consecutive `1-day` observation steps (`observation_gap_days == 1`):
- Exact population accounting identity $\Delta(\text{Children in HHS Care}) = \text{CBP Transfers} - \text{HHS Discharges}$ holds on only **`18` / `558` (`3.23%`)** observations.
- Accounting residual mean = `+67.71` (`median = +9.0`, `std = 107.51`, `min = -170.0`, `max = +541.0`).
- Pearson correlation between same-day `delta_hhs_care` and `cbp_transfers - hhs_discharges` is `0.2166` (lagged ±1 correlations `0.0399` and `0.0243`).
- **Conclusion:** `transfer_discharge_imbalance_proxy = cbp_transfers - hhs_discharges` is retained explicitly as an operational flow proxy, NEVER an exact HHS inflow/outflow identity.
