# Feature Documentation

## Acceleration

### `admissions_acceleration_7`

**Purpose:** Change in the week-over-week growth rate of 'admissions' (second derivative of level)

**Business Interpretation:** Whether growth itself is speeding up or slowing down — flags inflection points

**Mathematical Formula:** `diff(admissions_growth_rate_7)`

**Dependencies:** admissions_growth_rate_7

**Usage Notes:** Depends on the growth-rate feature; inherits its NaN pattern plus one additional row from differencing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Near zero most of the time; spikes at genuine inflection points.

### `discharges_acceleration_7`

**Purpose:** Change in the week-over-week growth rate of 'discharges' (second derivative of level)

**Business Interpretation:** Whether growth itself is speeding up or slowing down — flags inflection points

**Mathematical Formula:** `diff(discharges_growth_rate_7)`

**Dependencies:** discharges_growth_rate_7

**Usage Notes:** Depends on the growth-rate feature; inherits its NaN pattern plus one additional row from differencing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Near zero most of the time; spikes at genuine inflection points.

### `occupancy_rate_acceleration_7`

**Purpose:** Change in the week-over-week growth rate of 'occupancy_rate' (second derivative of level)

**Business Interpretation:** Whether growth itself is speeding up or slowing down — flags inflection points

**Mathematical Formula:** `diff(occupancy_rate_growth_rate_7)`

**Dependencies:** occupancy_rate_growth_rate_7

**Usage Notes:** Depends on the growth-rate feature; inherits its NaN pattern plus one additional row from differencing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Near zero most of the time; spikes at genuine inflection points.

### `transfers_acceleration_7`

**Purpose:** Change in the week-over-week growth rate of 'transfers' (second derivative of level)

**Business Interpretation:** Whether growth itself is speeding up or slowing down — flags inflection points

**Mathematical Formula:** `diff(transfers_growth_rate_7)`

**Dependencies:** transfers_growth_rate_7

**Usage Notes:** Depends on the growth-rate feature; inherits its NaN pattern plus one additional row from differencing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Near zero most of the time; spikes at genuine inflection points.

## Calendar

### `day_of_week`

**Purpose:** Calendar feature: 0=Monday..6=Sunday

**Business Interpretation:** 0=Monday..6=Sunday

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `is_holiday`

**Purpose:** Calendar feature: Configurable holiday flag — populated from FESchemaConfig.holiday_dates

**Business Interpretation:** Configurable holiday flag — populated from FESchemaConfig.holiday_dates

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `is_month_end`

**Purpose:** Calendar feature: Last calendar day of the month

**Business Interpretation:** Last calendar day of the month

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `is_month_start`

**Purpose:** Calendar feature: First calendar day of the month

**Business Interpretation:** First calendar day of the month

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `is_quarter_end`

**Purpose:** Calendar feature: Last calendar day of the quarter

**Business Interpretation:** Last calendar day of the quarter

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `is_quarter_start`

**Purpose:** Calendar feature: First calendar day of the quarter

**Business Interpretation:** First calendar day of the quarter

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `is_weekend`

**Purpose:** Calendar feature: Saturday or Sunday

**Business Interpretation:** Saturday or Sunday

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `month`

**Purpose:** Calendar feature: Calendar month (1-12)

**Business Interpretation:** Calendar month (1-12)

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `quarter`

**Purpose:** Calendar feature: Calendar quarter (1-4)

**Business Interpretation:** Calendar quarter (1-4)

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `week_of_year`

**Purpose:** Calendar feature: ISO week number (1-53)

**Business Interpretation:** ISO week number (1-53)

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

### `year`

**Purpose:** Calendar feature: Calendar year

**Business Interpretation:** Calendar year

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Fully defined for every row with a valid date; carries no NaNs barring a parsing failure in the date column itself.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Deterministic given the date; identical across any dataset with the same date range.

## Cumulative

### `admissions_cumulative_sum`

**Purpose:** Running cumulative sum of 'admissions' up to (not including) the current day

**Business Interpretation:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone

**Mathematical Formula:** `cumsum(admissions[:t-1])`

**Dependencies:** admissions

**Usage Notes:** Monotonically non-decreasing for non-negative metrics; naturally correlates strongly with time itself, so pair cautiously with a trend feature to avoid redundancy.

**Forecast Horizon Suitability:** 30_day, 90_day

**Expected Behaviour:** Strictly non-decreasing for non-negative metrics; slope mirrors the underlying daily level.

### `discharges_cumulative_sum`

**Purpose:** Running cumulative sum of 'discharges' up to (not including) the current day

**Business Interpretation:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone

**Mathematical Formula:** `cumsum(discharges[:t-1])`

**Dependencies:** discharges

**Usage Notes:** Monotonically non-decreasing for non-negative metrics; naturally correlates strongly with time itself, so pair cautiously with a trend feature to avoid redundancy.

**Forecast Horizon Suitability:** 30_day, 90_day

**Expected Behaviour:** Strictly non-decreasing for non-negative metrics; slope mirrors the underlying daily level.

### `occupancy_rate_cumulative_sum`

**Purpose:** Running cumulative sum of 'occupancy_rate' up to (not including) the current day

**Business Interpretation:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone

**Mathematical Formula:** `cumsum(occupancy_rate[:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Monotonically non-decreasing for non-negative metrics; naturally correlates strongly with time itself, so pair cautiously with a trend feature to avoid redundancy.

**Forecast Horizon Suitability:** 30_day, 90_day

**Expected Behaviour:** Strictly non-decreasing for non-negative metrics; slope mirrors the underlying daily level.

### `transfers_cumulative_sum`

**Purpose:** Running cumulative sum of 'transfers' up to (not including) the current day

**Business Interpretation:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone

**Mathematical Formula:** `cumsum(transfers[:t-1])`

**Dependencies:** transfers

**Usage Notes:** Monotonically non-decreasing for non-negative metrics; naturally correlates strongly with time itself, so pair cautiously with a trend feature to avoid redundancy.

**Forecast Horizon Suitability:** 30_day, 90_day

**Expected Behaviour:** Strictly non-decreasing for non-negative metrics; slope mirrors the underlying daily level.

## Cyclical Encoding

### `day_of_week_cos`

**Purpose:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Business Interpretation:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Bounded in [-1, 1] by construction; always used as a sin/cos pair together, never individually.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Traces a smooth unit circle across the calendar cycle when sin/cos are plotted against each other.

### `day_of_week_sin`

**Purpose:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Business Interpretation:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Bounded in [-1, 1] by construction; always used as a sin/cos pair together, never individually.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Traces a smooth unit circle across the calendar cycle when sin/cos are plotted against each other.

### `day_of_year_cos`

**Purpose:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Business Interpretation:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Bounded in [-1, 1] by construction; always used as a sin/cos pair together, never individually.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Traces a smooth unit circle across the calendar cycle when sin/cos are plotted against each other.

### `day_of_year_sin`

**Purpose:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Business Interpretation:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent

**Mathematical Formula:** `derived from 'date'`

**Dependencies:** date

**Usage Notes:** Bounded in [-1, 1] by construction; always used as a sin/cos pair together, never individually.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day, 90_day

**Expected Behaviour:** Traces a smooth unit circle across the calendar cycle when sin/cos are plotted against each other.

## Difference

### `admissions_diff_1`

**Purpose:** Simple difference of 'admissions' from 1 day(s) earlier

**Business Interpretation:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `admissions[t-1] - admissions[t-1-1]`

**Dependencies:** admissions

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

### `admissions_diff_7`

**Purpose:** Simple difference of 'admissions' from 7 day(s) earlier

**Business Interpretation:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `admissions[t-1] - admissions[t-1-7]`

**Dependencies:** admissions

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

### `discharges_diff_1`

**Purpose:** Simple difference of 'discharges' from 1 day(s) earlier

**Business Interpretation:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `discharges[t-1] - discharges[t-1-1]`

**Dependencies:** discharges

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

### `discharges_diff_7`

**Purpose:** Simple difference of 'discharges' from 7 day(s) earlier

**Business Interpretation:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `discharges[t-1] - discharges[t-1-7]`

**Dependencies:** discharges

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

### `occupancy_rate_diff_1`

**Purpose:** Simple difference of 'occupancy_rate' from 1 day(s) earlier

**Business Interpretation:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `occupancy_rate[t-1] - occupancy_rate[t-1-1]`

**Dependencies:** occupancy_rate

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

### `occupancy_rate_diff_7`

**Purpose:** Simple difference of 'occupancy_rate' from 7 day(s) earlier

**Business Interpretation:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `occupancy_rate[t-1] - occupancy_rate[t-1-7]`

**Dependencies:** occupancy_rate

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

### `transfers_diff_1`

**Purpose:** Simple difference of 'transfers' from 1 day(s) earlier

**Business Interpretation:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `transfers[t-1] - transfers[t-1-1]`

**Dependencies:** transfers

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

### `transfers_diff_7`

**Purpose:** Simple difference of 'transfers' from 7 day(s) earlier

**Business Interpretation:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change

**Mathematical Formula:** `transfers[t-1] - transfers[t-1-7]`

**Dependencies:** transfers

**Usage Notes:** In raw units; first `period` rows are undefined.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero for a stable series.

## Ewma

### `admissions_ewma_30`

**Purpose:** Exponentially weighted moving average of 'admissions' with span=30

**Business Interpretation:** A recency-weighted average of admissions — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(admissions, span=30)`

**Dependencies:** admissions

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

### `admissions_ewma_7`

**Purpose:** Exponentially weighted moving average of 'admissions' with span=7

**Business Interpretation:** A recency-weighted average of admissions — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(admissions, span=7)`

**Dependencies:** admissions

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

### `discharges_ewma_30`

**Purpose:** Exponentially weighted moving average of 'discharges' with span=30

**Business Interpretation:** A recency-weighted average of discharges — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(discharges, span=30)`

**Dependencies:** discharges

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

### `discharges_ewma_7`

**Purpose:** Exponentially weighted moving average of 'discharges' with span=7

**Business Interpretation:** A recency-weighted average of discharges — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(discharges, span=7)`

**Dependencies:** discharges

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

### `occupancy_rate_ewma_30`

**Purpose:** Exponentially weighted moving average of 'occupancy_rate' with span=30

**Business Interpretation:** A recency-weighted average of occupancy_rate — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(occupancy_rate, span=30)`

**Dependencies:** occupancy_rate

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

### `occupancy_rate_ewma_7`

**Purpose:** Exponentially weighted moving average of 'occupancy_rate' with span=7

**Business Interpretation:** A recency-weighted average of occupancy_rate — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(occupancy_rate, span=7)`

**Dependencies:** occupancy_rate

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

### `transfers_ewma_30`

**Purpose:** Exponentially weighted moving average of 'transfers' with span=30

**Business Interpretation:** A recency-weighted average of transfers — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(transfers, span=30)`

**Dependencies:** transfers

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

### `transfers_ewma_7`

**Purpose:** Exponentially weighted moving average of 'transfers' with span=7

**Business Interpretation:** A recency-weighted average of transfers — reacts faster to recent shifts than an equal-weight rolling mean of the same length

**Mathematical Formula:** `EWMA(transfers, span=7)`

**Dependencies:** transfers

**Usage Notes:** Defined from the first observation onward (unlike a rolling stat) but least reliable during the first `span` observations while the average is still stabilizing.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Smoother than the raw series and more reactive to recent shifts than an equal-length rolling mean.

## Growth

### `admissions_growth_rate_7`

**Purpose:** Week-over-week percentage change in 'admissions'

**Business Interpretation:** Normalized growth rate — comparable across facilities of different baseline size

**Mathematical Formula:** `(admissions[t-1] - admissions[t-8]) / admissions[t-8]`

**Dependencies:** admissions

**Usage Notes:** Undefined if the denominator (value 8 days prior) is zero or missing — check for NaN/inf before use in ratio-sensitive models.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Centered near zero for a stable series; consistently positive/negative during sustained growth/decline.

### `discharges_growth_rate_7`

**Purpose:** Week-over-week percentage change in 'discharges'

**Business Interpretation:** Normalized growth rate — comparable across facilities of different baseline size

**Mathematical Formula:** `(discharges[t-1] - discharges[t-8]) / discharges[t-8]`

**Dependencies:** discharges

**Usage Notes:** Undefined if the denominator (value 8 days prior) is zero or missing — check for NaN/inf before use in ratio-sensitive models.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Centered near zero for a stable series; consistently positive/negative during sustained growth/decline.

### `occupancy_rate_growth_rate_7`

**Purpose:** Week-over-week percentage change in 'occupancy_rate'

**Business Interpretation:** Normalized growth rate — comparable across facilities of different baseline size

**Mathematical Formula:** `(occupancy_rate[t-1] - occupancy_rate[t-8]) / occupancy_rate[t-8]`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined if the denominator (value 8 days prior) is zero or missing — check for NaN/inf before use in ratio-sensitive models.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Centered near zero for a stable series; consistently positive/negative during sustained growth/decline.

### `transfers_growth_rate_7`

**Purpose:** Week-over-week percentage change in 'transfers'

**Business Interpretation:** Normalized growth rate — comparable across facilities of different baseline size

**Mathematical Formula:** `(transfers[t-1] - transfers[t-8]) / transfers[t-8]`

**Dependencies:** transfers

**Usage Notes:** Undefined if the denominator (value 8 days prior) is zero or missing — check for NaN/inf before use in ratio-sensitive models.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Centered near zero for a stable series; consistently positive/negative during sustained growth/decline.

## Lag

### `admissions_lag_1`

**Purpose:** Value of 'admissions' observed 1 day(s) earlier

**Business Interpretation:** What admissions was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `admissions[t - 1]`

**Dependencies:** admissions

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `admissions_lag_14`

**Purpose:** Value of 'admissions' observed 14 day(s) earlier

**Business Interpretation:** What admissions was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `admissions[t - 14]`

**Dependencies:** admissions

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `admissions_lag_3`

**Purpose:** Value of 'admissions' observed 3 day(s) earlier

**Business Interpretation:** What admissions was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `admissions[t - 3]`

**Dependencies:** admissions

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `admissions_lag_30`

**Purpose:** Value of 'admissions' observed 30 day(s) earlier

**Business Interpretation:** What admissions was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `admissions[t - 30]`

**Dependencies:** admissions

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `admissions_lag_7`

**Purpose:** Value of 'admissions' observed 7 day(s) earlier

**Business Interpretation:** What admissions was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `admissions[t - 7]`

**Dependencies:** admissions

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `discharges_lag_1`

**Purpose:** Value of 'discharges' observed 1 day(s) earlier

**Business Interpretation:** What discharges was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `discharges[t - 1]`

**Dependencies:** discharges

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `discharges_lag_14`

**Purpose:** Value of 'discharges' observed 14 day(s) earlier

**Business Interpretation:** What discharges was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `discharges[t - 14]`

**Dependencies:** discharges

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `discharges_lag_3`

**Purpose:** Value of 'discharges' observed 3 day(s) earlier

**Business Interpretation:** What discharges was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `discharges[t - 3]`

**Dependencies:** discharges

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `discharges_lag_30`

**Purpose:** Value of 'discharges' observed 30 day(s) earlier

**Business Interpretation:** What discharges was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `discharges[t - 30]`

**Dependencies:** discharges

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `discharges_lag_7`

**Purpose:** Value of 'discharges' observed 7 day(s) earlier

**Business Interpretation:** What discharges was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `discharges[t - 7]`

**Dependencies:** discharges

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `occupancy_rate_lag_1`

**Purpose:** Value of 'occupancy_rate' observed 1 day(s) earlier

**Business Interpretation:** What occupancy_rate was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `occupancy_rate[t - 1]`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `occupancy_rate_lag_14`

**Purpose:** Value of 'occupancy_rate' observed 14 day(s) earlier

**Business Interpretation:** What occupancy_rate was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `occupancy_rate[t - 14]`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `occupancy_rate_lag_3`

**Purpose:** Value of 'occupancy_rate' observed 3 day(s) earlier

**Business Interpretation:** What occupancy_rate was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `occupancy_rate[t - 3]`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `occupancy_rate_lag_30`

**Purpose:** Value of 'occupancy_rate' observed 30 day(s) earlier

**Business Interpretation:** What occupancy_rate was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `occupancy_rate[t - 30]`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `occupancy_rate_lag_7`

**Purpose:** Value of 'occupancy_rate' observed 7 day(s) earlier

**Business Interpretation:** What occupancy_rate was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `occupancy_rate[t - 7]`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `transfers_lag_1`

**Purpose:** Value of 'transfers' observed 1 day(s) earlier

**Business Interpretation:** What transfers was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `transfers[t - 1]`

**Dependencies:** transfers

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `transfers_lag_14`

**Purpose:** Value of 'transfers' observed 14 day(s) earlier

**Business Interpretation:** What transfers was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `transfers[t - 14]`

**Dependencies:** transfers

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `transfers_lag_3`

**Purpose:** Value of 'transfers' observed 3 day(s) earlier

**Business Interpretation:** What transfers was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `transfers[t - 3]`

**Dependencies:** transfers

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `transfers_lag_30`

**Purpose:** Value of 'transfers' observed 30 day(s) earlier

**Business Interpretation:** What transfers was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `transfers[t - 30]`

**Dependencies:** transfers

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

### `transfers_lag_7`

**Purpose:** Value of 'transfers' observed 7 day(s) earlier

**Business Interpretation:** What transfers was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison

**Mathematical Formula:** `transfers[t - 7]`

**Dependencies:** transfers

**Usage Notes:** Undefined (NaN) for the first `lag` rows of any series. Safe to use directly in tree-based models; linear models may need imputation for the warm-up period.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Should track the target series shape, offset by the lag period; high correlation with the target at short lags is expected and desired, not a leakage signal.

## Momentum

### `admissions_momentum_7`

**Purpose:** Absolute change in 'admissions' over the trailing 7 day(s)

**Business Interpretation:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)

**Mathematical Formula:** `admissions[t-1] - admissions[t-1-7]`

**Dependencies:** admissions

**Usage Notes:** In the metric's raw units, not normalized — do not compare momentum values directly across facilities of different scale.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Same sign as the recent trend direction; magnitude scales with the metric's own units.

### `discharges_momentum_7`

**Purpose:** Absolute change in 'discharges' over the trailing 7 day(s)

**Business Interpretation:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)

**Mathematical Formula:** `discharges[t-1] - discharges[t-1-7]`

**Dependencies:** discharges

**Usage Notes:** In the metric's raw units, not normalized — do not compare momentum values directly across facilities of different scale.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Same sign as the recent trend direction; magnitude scales with the metric's own units.

### `occupancy_rate_momentum_7`

**Purpose:** Absolute change in 'occupancy_rate' over the trailing 7 day(s)

**Business Interpretation:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)

**Mathematical Formula:** `occupancy_rate[t-1] - occupancy_rate[t-1-7]`

**Dependencies:** occupancy_rate

**Usage Notes:** In the metric's raw units, not normalized — do not compare momentum values directly across facilities of different scale.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Same sign as the recent trend direction; magnitude scales with the metric's own units.

### `transfers_momentum_7`

**Purpose:** Absolute change in 'transfers' over the trailing 7 day(s)

**Business Interpretation:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)

**Mathematical Formula:** `transfers[t-1] - transfers[t-1-7]`

**Dependencies:** transfers

**Usage Notes:** In the metric's raw units, not normalized — do not compare momentum values directly across facilities of different scale.

**Forecast Horizon Suitability:** 7_day, 14_day

**Expected Behaviour:** Same sign as the recent trend direction; magnitude scales with the metric's own units.

## Rate Of Change

### `admissions_roc_1`

**Purpose:** Percentage rate of change of 'admissions' over 1 day(s)

**Business Interpretation:** Percent change over the last 1 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(admissions[t-1] - admissions[t-1-1]) / admissions[t-1-1] * 100`

**Dependencies:** admissions

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

### `admissions_roc_7`

**Purpose:** Percentage rate of change of 'admissions' over 7 day(s)

**Business Interpretation:** Percent change over the last 7 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(admissions[t-1] - admissions[t-1-7]) / admissions[t-1-7] * 100`

**Dependencies:** admissions

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

### `discharges_roc_1`

**Purpose:** Percentage rate of change of 'discharges' over 1 day(s)

**Business Interpretation:** Percent change over the last 1 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(discharges[t-1] - discharges[t-1-1]) / discharges[t-1-1] * 100`

**Dependencies:** discharges

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

### `discharges_roc_7`

**Purpose:** Percentage rate of change of 'discharges' over 7 day(s)

**Business Interpretation:** Percent change over the last 7 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(discharges[t-1] - discharges[t-1-7]) / discharges[t-1-7] * 100`

**Dependencies:** discharges

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

### `occupancy_rate_roc_1`

**Purpose:** Percentage rate of change of 'occupancy_rate' over 1 day(s)

**Business Interpretation:** Percent change over the last 1 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(occupancy_rate[t-1] - occupancy_rate[t-1-1]) / occupancy_rate[t-1-1] * 100`

**Dependencies:** occupancy_rate

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

### `occupancy_rate_roc_7`

**Purpose:** Percentage rate of change of 'occupancy_rate' over 7 day(s)

**Business Interpretation:** Percent change over the last 7 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(occupancy_rate[t-1] - occupancy_rate[t-1-7]) / occupancy_rate[t-1-7] * 100`

**Dependencies:** occupancy_rate

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

### `transfers_roc_1`

**Purpose:** Percentage rate of change of 'transfers' over 1 day(s)

**Business Interpretation:** Percent change over the last 1 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(transfers[t-1] - transfers[t-1-1]) / transfers[t-1-1] * 100`

**Dependencies:** transfers

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

### `transfers_roc_7`

**Purpose:** Percentage rate of change of 'transfers' over 7 day(s)

**Business Interpretation:** Percent change over the last 7 day(s) — a normalized short-term momentum signal

**Mathematical Formula:** `(transfers[t-1] - transfers[t-1-7]) / transfers[t-1-7] * 100`

**Dependencies:** transfers

**Usage Notes:** Expressed as a percentage; same zero-denominator caveat as growth rate applies.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Bounded in practice by realistic day-to-day operational swings; extreme values warrant a data-quality check.

## Rolling Statistic

### `admissions_rolling_14_max`

**Purpose:** Rolling max of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent max level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_14_mean`

**Purpose:** Rolling mean of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent mean level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_14_median`

**Purpose:** Rolling median of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent median level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_14_min`

**Purpose:** Rolling min of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent min level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_14_q25`

**Purpose:** Rolling quantile_0.25 of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_14_q75`

**Purpose:** Rolling quantile_0.75 of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_14_std`

**Purpose:** Rolling std of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent std level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_14_var`

**Purpose:** Rolling var of 'admissions' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent var level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_max`

**Purpose:** Rolling max of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent max level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_mean`

**Purpose:** Rolling mean of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent mean level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_median`

**Purpose:** Rolling median of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent median level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_min`

**Purpose:** Rolling min of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent min level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_q25`

**Purpose:** Rolling quantile_0.25 of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_q75`

**Purpose:** Rolling quantile_0.75 of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_std`

**Purpose:** Rolling std of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent std level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_30_var`

**Purpose:** Rolling var of 'admissions' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent var level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(admissions[t-30:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_max`

**Purpose:** Rolling max of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent max level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_mean`

**Purpose:** Rolling mean of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent mean level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_median`

**Purpose:** Rolling median of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent median level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_min`

**Purpose:** Rolling min of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent min level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_q25`

**Purpose:** Rolling quantile_0.25 of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_q75`

**Purpose:** Rolling quantile_0.75 of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_std`

**Purpose:** Rolling std of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent std level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `admissions_rolling_7_var`

**Purpose:** Rolling var of 'admissions' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent var level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(admissions[t-7:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_max`

**Purpose:** Rolling max of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent max level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_mean`

**Purpose:** Rolling mean of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent mean level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_median`

**Purpose:** Rolling median of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent median level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_min`

**Purpose:** Rolling min of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent min level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_q25`

**Purpose:** Rolling quantile_0.25 of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_q75`

**Purpose:** Rolling quantile_0.75 of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_std`

**Purpose:** Rolling std of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent std level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_14_var`

**Purpose:** Rolling var of 'discharges' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent var level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_max`

**Purpose:** Rolling max of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent max level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_mean`

**Purpose:** Rolling mean of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent mean level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_median`

**Purpose:** Rolling median of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent median level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_min`

**Purpose:** Rolling min of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent min level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_q25`

**Purpose:** Rolling quantile_0.25 of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_q75`

**Purpose:** Rolling quantile_0.75 of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_std`

**Purpose:** Rolling std of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent std level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_30_var`

**Purpose:** Rolling var of 'discharges' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent var level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(discharges[t-30:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_max`

**Purpose:** Rolling max of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent max level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_mean`

**Purpose:** Rolling mean of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent mean level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_median`

**Purpose:** Rolling median of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent median level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_min`

**Purpose:** Rolling min of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent min level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_q25`

**Purpose:** Rolling quantile_0.25 of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_q75`

**Purpose:** Rolling quantile_0.75 of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_std`

**Purpose:** Rolling std of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent std level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `discharges_rolling_7_var`

**Purpose:** Rolling var of 'discharges' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent var level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(discharges[t-7:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_max`

**Purpose:** Rolling max of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent max level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_mean`

**Purpose:** Rolling mean of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent mean level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_median`

**Purpose:** Rolling median of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent median level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_min`

**Purpose:** Rolling min of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent min level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_q25`

**Purpose:** Rolling quantile_0.25 of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_q75`

**Purpose:** Rolling quantile_0.75 of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_std`

**Purpose:** Rolling std of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent std level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_14_var`

**Purpose:** Rolling var of 'occupancy_rate' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent var level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_max`

**Purpose:** Rolling max of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent max level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_mean`

**Purpose:** Rolling mean of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent mean level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_median`

**Purpose:** Rolling median of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent median level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_min`

**Purpose:** Rolling min of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent min level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_q25`

**Purpose:** Rolling quantile_0.25 of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_q75`

**Purpose:** Rolling quantile_0.75 of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_std`

**Purpose:** Rolling std of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent std level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_30_var`

**Purpose:** Rolling var of 'occupancy_rate' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent var level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(occupancy_rate[t-30:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_max`

**Purpose:** Rolling max of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent max level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_mean`

**Purpose:** Rolling mean of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent mean level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_median`

**Purpose:** Rolling median of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent median level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_min`

**Purpose:** Rolling min of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent min level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_q25`

**Purpose:** Rolling quantile_0.25 of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_q75`

**Purpose:** Rolling quantile_0.75 of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_std`

**Purpose:** Rolling std of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent std level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `occupancy_rate_rolling_7_var`

**Purpose:** Rolling var of 'occupancy_rate' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent var level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(occupancy_rate[t-7:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_max`

**Purpose:** Rolling max of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent max level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_mean`

**Purpose:** Rolling mean of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent mean level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_median`

**Purpose:** Rolling median of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent median level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_min`

**Purpose:** Rolling min of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent min level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_q25`

**Purpose:** Rolling quantile_0.25 of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_q75`

**Purpose:** Rolling quantile_0.75 of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_std`

**Purpose:** Rolling std of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent std level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_14_var`

**Purpose:** Rolling var of 'transfers' over the trailing 14 day(s), excluding the current day

**Business Interpretation:** The recent var level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_max`

**Purpose:** Rolling max of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent max level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_mean`

**Purpose:** Rolling mean of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent mean level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_median`

**Purpose:** Rolling median of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent median level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_min`

**Purpose:** Rolling min of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent min level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_q25`

**Purpose:** Rolling quantile_0.25 of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_q75`

**Purpose:** Rolling quantile_0.75 of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_std`

**Purpose:** Rolling std of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent std level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_30_var`

**Purpose:** Rolling var of 'transfers' over the trailing 30 day(s), excluding the current day

**Business Interpretation:** The recent var level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(transfers[t-30:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 14_day, 30_day, 90_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_max`

**Purpose:** Rolling max of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent max level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `max(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_mean`

**Purpose:** Rolling mean of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent mean level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `mean(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_median`

**Purpose:** Rolling median of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent median level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `median(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_min`

**Purpose:** Rolling min of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent min level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `min(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_q25`

**Purpose:** Rolling quantile_0.25 of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.25 level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.25(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_q75`

**Purpose:** Rolling quantile_0.75 of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent quantile_0.75 level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `quantile_0.75(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_std`

**Purpose:** Rolling std of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent std level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `std(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

### `transfers_rolling_7_var`

**Purpose:** Rolling var of 'transfers' over the trailing 7 day(s), excluding the current day

**Business Interpretation:** The recent var level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread

**Mathematical Formula:** `var(transfers[t-7:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined until `window` prior observations exist. Computed on data shifted by one day, so it never includes the current day's value.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Smoother than the raw series; larger windows should show visibly less day-to-day noise.

## Rolling Zscore

### `admissions_rolling_zscore_14`

**Purpose:** Standardized deviation of the most recent value of 'admissions' from its own trailing 14-day distribution

**Business Interpretation:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal

**Mathematical Formula:** `(admissions[t-1] - rolling_mean) / rolling_std`

**Dependencies:** admissions

**Usage Notes:** Undefined when rolling std is zero (a locally constant window) — treat resulting NaN/inf as 'no meaningful deviation to measure,' not missing data.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero; |value| > ~2-3 flags an unusual recent observation relative to its own history.

### `discharges_rolling_zscore_14`

**Purpose:** Standardized deviation of the most recent value of 'discharges' from its own trailing 14-day distribution

**Business Interpretation:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal

**Mathematical Formula:** `(discharges[t-1] - rolling_mean) / rolling_std`

**Dependencies:** discharges

**Usage Notes:** Undefined when rolling std is zero (a locally constant window) — treat resulting NaN/inf as 'no meaningful deviation to measure,' not missing data.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero; |value| > ~2-3 flags an unusual recent observation relative to its own history.

### `occupancy_rate_rolling_zscore_14`

**Purpose:** Standardized deviation of the most recent value of 'occupancy_rate' from its own trailing 14-day distribution

**Business Interpretation:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal

**Mathematical Formula:** `(occupancy_rate[t-1] - rolling_mean) / rolling_std`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined when rolling std is zero (a locally constant window) — treat resulting NaN/inf as 'no meaningful deviation to measure,' not missing data.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero; |value| > ~2-3 flags an unusual recent observation relative to its own history.

### `transfers_rolling_zscore_14`

**Purpose:** Standardized deviation of the most recent value of 'transfers' from its own trailing 14-day distribution

**Business Interpretation:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal

**Mathematical Formula:** `(transfers[t-1] - rolling_mean) / rolling_std`

**Dependencies:** transfers

**Usage Notes:** Undefined when rolling std is zero (a locally constant window) — treat resulting NaN/inf as 'no meaningful deviation to measure,' not missing data.

**Forecast Horizon Suitability:** 7_day

**Expected Behaviour:** Centered near zero; |value| > ~2-3 flags an unusual recent observation relative to its own history.

## Trend

### `admissions_trend_slope_14`

**Purpose:** Slope of a linear fit to 'admissions' over the trailing 14 day(s)

**Business Interpretation:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate

**Mathematical Formula:** `OLS_slope(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Requires at least a handful of non-null points within the trend window to fit a slope; returns NaN otherwise.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Near zero during stable periods; consistently signed during sustained rises/falls.

### `discharges_trend_slope_14`

**Purpose:** Slope of a linear fit to 'discharges' over the trailing 14 day(s)

**Business Interpretation:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate

**Mathematical Formula:** `OLS_slope(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Requires at least a handful of non-null points within the trend window to fit a slope; returns NaN otherwise.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Near zero during stable periods; consistently signed during sustained rises/falls.

### `occupancy_rate_trend_slope_14`

**Purpose:** Slope of a linear fit to 'occupancy_rate' over the trailing 14 day(s)

**Business Interpretation:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate

**Mathematical Formula:** `OLS_slope(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Requires at least a handful of non-null points within the trend window to fit a slope; returns NaN otherwise.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Near zero during stable periods; consistently signed during sustained rises/falls.

### `transfers_trend_slope_14`

**Purpose:** Slope of a linear fit to 'transfers' over the trailing 14 day(s)

**Business Interpretation:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate

**Mathematical Formula:** `OLS_slope(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Requires at least a handful of non-null points within the trend window to fit a slope; returns NaN otherwise.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Near zero during stable periods; consistently signed during sustained rises/falls.

## Volatility

### `admissions_volatility_14`

**Purpose:** Coefficient of variation of 'admissions' over the trailing 14 day(s)

**Business Interpretation:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load

**Mathematical Formula:** `std(admissions[t-14:t-1]) / mean(admissions[t-14:t-1])`

**Dependencies:** admissions

**Usage Notes:** Undefined or unstable when the rolling mean is near zero (division amplifies noise) — inspect for extreme values.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Higher during irregular/surge periods, lower during steady operations.

### `discharges_volatility_14`

**Purpose:** Coefficient of variation of 'discharges' over the trailing 14 day(s)

**Business Interpretation:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load

**Mathematical Formula:** `std(discharges[t-14:t-1]) / mean(discharges[t-14:t-1])`

**Dependencies:** discharges

**Usage Notes:** Undefined or unstable when the rolling mean is near zero (division amplifies noise) — inspect for extreme values.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Higher during irregular/surge periods, lower during steady operations.

### `occupancy_rate_volatility_14`

**Purpose:** Coefficient of variation of 'occupancy_rate' over the trailing 14 day(s)

**Business Interpretation:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load

**Mathematical Formula:** `std(occupancy_rate[t-14:t-1]) / mean(occupancy_rate[t-14:t-1])`

**Dependencies:** occupancy_rate

**Usage Notes:** Undefined or unstable when the rolling mean is near zero (division amplifies noise) — inspect for extreme values.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Higher during irregular/surge periods, lower during steady operations.

### `transfers_volatility_14`

**Purpose:** Coefficient of variation of 'transfers' over the trailing 14 day(s)

**Business Interpretation:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load

**Mathematical Formula:** `std(transfers[t-14:t-1]) / mean(transfers[t-14:t-1])`

**Dependencies:** transfers

**Usage Notes:** Undefined or unstable when the rolling mean is near zero (division amplifies noise) — inspect for extreme values.

**Forecast Horizon Suitability:** 7_day, 14_day, 30_day

**Expected Behaviour:** Higher during irregular/surge periods, lower during steady operations.
