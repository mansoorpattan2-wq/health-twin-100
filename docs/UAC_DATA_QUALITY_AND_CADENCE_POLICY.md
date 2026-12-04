# UAC Data Quality & Irregular Cadence Policy

## 1. Data Quality Assessment (`d7a5dd8eba65`)
Persisted outputs: `reports/uac_data_engineering/uac_data_quality_report.{json,md}`, `data/uac_processed/uac_processed_latest.csv`, `data/uac_processed/uac_metadata_latest.json`.

- **Overall Quality Score (Populated Observations):** `99.06%`
  - `completeness`: `100.00%` (0 missing values across all `720 × 6` populated core cells)
  - `validity`: `100.00%` (0 invalid dates, 0 unparseable numeric strings after comma normalization, 0 negatives)
  - `uniqueness`: `100.00%` (0 duplicate dates across populated rows)
  - `consistency`: `100.00%` (0 fractional counts across integer program populations/flows)
  - `timeliness_vs_5day_cadence`: `93.75%` (`720` observations vs expected ~`768` 5-day reporting days across `1,075` calendar days)

## 2. Strict Cadence & Cleaning Policies
1. **Trailing Blank Rows:** `450` completely blank rows (`720`–`1169`) stripped by `UACDataIngestionPipeline` and audited in `UACPreprocessingAudit`.
2. **Comma-Formatted Strings:** `UACDataValidator.parse_comma_numeric` parses comma-separated integers cleanly while preserving `raw_*` source string columns inside processed outputs for traceability.
3. **Chronological Sorting:** Raw file was sorted newest-to-oldest (`descending`); `UACDataPreprocessor` sorts chronologically ascending (`2023-01-12` -> `2025-12-21`) prior to computing lag/gap derivatives.
4. **No Zero-Filling Missing Dates:** The `355` unreported calendar days are NEVER converted to `0` (`zero_fill_missing_dates: false`). Absence of a Friday/Saturday release means no report was published — NOT zero children in HHS Care or zero discharges.
5. **No Blind Interpolation or Forward-Filling:** `UACDataPreprocessor` raises `PreprocessingError` if `zero_fill_missing_dates`, `blind_interpolation`, or `forward_fill_variables` is enabled.
6. **Fail-Fast Validation:** Invalid dates or negative counts raise `DataValidationError` and are NEVER silently replaced with plausible values.
7. **Explicit Cadence Indicators Added:** Every observation carries `observation_gap_days`, `is_post_multi_day_gap`, `reporting_weekday`, and `reporting_day_of_week`.
