# Data Validation Report

- Total rows: 398
- Total columns: 7
- Errors: 3
- Warnings: 4

## Issues

- **[WARNING] missing_values** — Column 'admissions' has 1.3% nulls (affected rows: 5, columns: ['admissions'])
- **[WARNING] duplicate_rows** — 1 duplicate row(s) found based on columns ['date', 'facility_id'] (affected rows: 1)
- **[ERROR] invalid_dates** — 1 value(s) in 'date' could not be parsed as dates (affected rows: 1, columns: ['date'])
- **[ERROR] negative_counts** — Column 'admissions' contains 1 negative value(s), which is invalid for an operational count metric (affected rows: 1, columns: ['admissions'])
- **[ERROR] negative_counts** — Column 'occupancy_rate' contains 1 negative value(s), which is invalid for an operational count metric (affected rows: 1, columns: ['occupancy_rate'])
- **[WARNING] chronological_order** — 'date' is not sorted in strictly increasing order; preprocessing will sort before feature engineering (affected rows: 0, columns: ['date'])
- **[WARNING] time_gaps** — 1 gap(s) in 'date' exceed the 3-day threshold (largest gap: 4 days) (affected rows: 1, columns: ['date'])