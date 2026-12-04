# Feature Registry

- Registry version: 1.0.0
- Total features: 183

## Acceleration (4)

### `admissions_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'admissions' (second derivative of level)
- **Formula:** `diff(admissions_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** admissions_growth_rate_7
- **Input columns:** admissions
- **Output column:** `admissions_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.507989+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `discharges_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'discharges' (second derivative of level)
- **Formula:** `diff(discharges_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** discharges_growth_rate_7
- **Input columns:** discharges
- **Output column:** `discharges_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.523532+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `occupancy_rate_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'occupancy_rate' (second derivative of level)
- **Formula:** `diff(occupancy_rate_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** occupancy_rate_growth_rate_7
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.553791+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `transfers_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'transfers' (second derivative of level)
- **Formula:** `diff(transfers_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** transfers_growth_rate_7
- **Input columns:** transfers
- **Output column:** `transfers_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.538442+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

## Calendar (11)

### `day_of_week`

- **Description:** Calendar feature: 0=Monday..6=Sunday
- **Formula:** `derived from 'date'`
- **Business meaning:** 0=Monday..6=Sunday
- **Data type:** int
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `day_of_week`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.561154+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar

### `is_holiday`

- **Description:** Calendar feature: Configurable holiday flag — populated from FESchemaConfig.holiday_dates
- **Formula:** `derived from 'date'`
- **Business meaning:** Configurable holiday flag — populated from FESchemaConfig.holiday_dates
- **Data type:** int (0/1)
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `is_holiday`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.565774+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, holiday

### `is_month_end`

- **Description:** Calendar feature: Last calendar day of the month
- **Formula:** `derived from 'date'`
- **Business meaning:** Last calendar day of the month
- **Data type:** int (0/1)
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `is_month_end`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.563397+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, flag

### `is_month_start`

- **Description:** Calendar feature: First calendar day of the month
- **Formula:** `derived from 'date'`
- **Business meaning:** First calendar day of the month
- **Data type:** int (0/1)
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `is_month_start`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.563234+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, flag

### `is_quarter_end`

- **Description:** Calendar feature: Last calendar day of the quarter
- **Formula:** `derived from 'date'`
- **Business meaning:** Last calendar day of the quarter
- **Data type:** int (0/1)
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `is_quarter_end`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.563741+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, flag

### `is_quarter_start`

- **Description:** Calendar feature: First calendar day of the quarter
- **Formula:** `derived from 'date'`
- **Business meaning:** First calendar day of the quarter
- **Data type:** int (0/1)
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `is_quarter_start`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.563585+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, flag

### `is_weekend`

- **Description:** Calendar feature: Saturday or Sunday
- **Formula:** `derived from 'date'`
- **Business meaning:** Saturday or Sunday
- **Data type:** int (0/1)
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `is_weekend`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.563023+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, flag

### `month`

- **Description:** Calendar feature: Calendar month (1-12)
- **Formula:** `derived from 'date'`
- **Business meaning:** Calendar month (1-12)
- **Data type:** int
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `month`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.561456+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar

### `quarter`

- **Description:** Calendar feature: Calendar quarter (1-4)
- **Formula:** `derived from 'date'`
- **Business meaning:** Calendar quarter (1-4)
- **Data type:** int
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `quarter`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.561550+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar

### `week_of_year`

- **Description:** Calendar feature: ISO week number (1-53)
- **Formula:** `derived from 'date'`
- **Business meaning:** ISO week number (1-53)
- **Data type:** int
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `week_of_year`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.561351+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar

### `year`

- **Description:** Calendar feature: Calendar year
- **Formula:** `derived from 'date'`
- **Business meaning:** Calendar year
- **Data type:** int
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `year`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.561640+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar

## Cumulative (4)

### `admissions_cumulative_sum`

- **Description:** Running cumulative sum of 'admissions' up to (not including) the current day
- **Formula:** `cumsum(admissions[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.510148+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `discharges_cumulative_sum`

- **Description:** Running cumulative sum of 'discharges' up to (not including) the current day
- **Formula:** `cumsum(discharges[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.525625+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `occupancy_rate_cumulative_sum`

- **Description:** Running cumulative sum of 'occupancy_rate' up to (not including) the current day
- **Formula:** `cumsum(occupancy_rate[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.555798+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `transfers_cumulative_sum`

- **Description:** Running cumulative sum of 'transfers' up to (not including) the current day
- **Formula:** `cumsum(transfers[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.540578+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

## Cyclical Encoding (4)

### `day_of_week_cos`

- **Description:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Formula:** `derived from 'date'`
- **Business meaning:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Data type:** float
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `day_of_week_cos`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.565451+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, cyclical_encoding

### `day_of_week_sin`

- **Description:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Formula:** `derived from 'date'`
- **Business meaning:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Data type:** float
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `day_of_week_sin`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.565441+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, cyclical_encoding

### `day_of_year_cos`

- **Description:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Formula:** `derived from 'date'`
- **Business meaning:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Data type:** float
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `day_of_year_cos`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.565458+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, cyclical_encoding

### `day_of_year_sin`

- **Description:** Calendar feature: Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Formula:** `derived from 'date'`
- **Business meaning:** Cyclical (sine/cosine) encoding so adjacent calendar points stay numerically adjacent
- **Data type:** float
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `day_of_year_sin`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.565455+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, cyclical_encoding

## Difference (8)

### `admissions_diff_1`

- **Description:** Simple difference of 'admissions' from 1 day(s) earlier
- **Formula:** `admissions[t-1] - admissions[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.510373+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `admissions_diff_7`

- **Description:** Simple difference of 'admissions' from 7 day(s) earlier
- **Formula:** `admissions[t-1] - admissions[t-1-7]`
- **Business meaning:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_diff_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.510516+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_7

### `discharges_diff_1`

- **Description:** Simple difference of 'discharges' from 1 day(s) earlier
- **Formula:** `discharges[t-1] - discharges[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.525804+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `discharges_diff_7`

- **Description:** Simple difference of 'discharges' from 7 day(s) earlier
- **Formula:** `discharges[t-1] - discharges[t-1-7]`
- **Business meaning:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_diff_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.525962+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_7

### `occupancy_rate_diff_1`

- **Description:** Simple difference of 'occupancy_rate' from 1 day(s) earlier
- **Formula:** `occupancy_rate[t-1] - occupancy_rate[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.555976+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `occupancy_rate_diff_7`

- **Description:** Simple difference of 'occupancy_rate' from 7 day(s) earlier
- **Formula:** `occupancy_rate[t-1] - occupancy_rate[t-1-7]`
- **Business meaning:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_diff_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.556224+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_7

### `transfers_diff_1`

- **Description:** Simple difference of 'transfers' from 1 day(s) earlier
- **Formula:** `transfers[t-1] - transfers[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.540743+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `transfers_diff_7`

- **Description:** Simple difference of 'transfers' from 7 day(s) earlier
- **Formula:** `transfers[t-1] - transfers[t-1-7]`
- **Business meaning:** Raw change over 7 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_diff_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.540902+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_7

## Ewma (8)

### `admissions_ewma_30`

- **Description:** Exponentially weighted moving average of 'admissions' with span=30
- **Formula:** `EWMA(admissions, span=30)`
- **Business meaning:** A recency-weighted average of admissions — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_ewma_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.492493+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_30

### `admissions_ewma_7`

- **Description:** Exponentially weighted moving average of 'admissions' with span=7
- **Formula:** `EWMA(admissions, span=7)`
- **Business meaning:** A recency-weighted average of admissions — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_ewma_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.492264+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_7

### `discharges_ewma_30`

- **Description:** Exponentially weighted moving average of 'discharges' with span=30
- **Formula:** `EWMA(discharges, span=30)`
- **Business meaning:** A recency-weighted average of discharges — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_ewma_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.492934+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_30

### `discharges_ewma_7`

- **Description:** Exponentially weighted moving average of 'discharges' with span=7
- **Formula:** `EWMA(discharges, span=7)`
- **Business meaning:** A recency-weighted average of discharges — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_ewma_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.492751+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_7

### `occupancy_rate_ewma_30`

- **Description:** Exponentially weighted moving average of 'occupancy_rate' with span=30
- **Formula:** `EWMA(occupancy_rate, span=30)`
- **Business meaning:** A recency-weighted average of occupancy_rate — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_ewma_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.493764+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_30

### `occupancy_rate_ewma_7`

- **Description:** Exponentially weighted moving average of 'occupancy_rate' with span=7
- **Formula:** `EWMA(occupancy_rate, span=7)`
- **Business meaning:** A recency-weighted average of occupancy_rate — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_ewma_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.493612+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_7

### `transfers_ewma_30`

- **Description:** Exponentially weighted moving average of 'transfers' with span=30
- **Formula:** `EWMA(transfers, span=30)`
- **Business meaning:** A recency-weighted average of transfers — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_ewma_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.493380+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_30

### `transfers_ewma_7`

- **Description:** Exponentially weighted moving average of 'transfers' with span=7
- **Formula:** `EWMA(transfers, span=7)`
- **Business meaning:** A recency-weighted average of transfers — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_ewma_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.493176+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_7

## Growth (4)

### `admissions_growth_rate_7`

- **Description:** Week-over-week percentage change in 'admissions'
- **Formula:** `(admissions[t-1] - admissions[t-8]) / admissions[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.507711+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `discharges_growth_rate_7`

- **Description:** Week-over-week percentage change in 'discharges'
- **Formula:** `(discharges[t-1] - discharges[t-8]) / discharges[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.523318+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `occupancy_rate_growth_rate_7`

- **Description:** Week-over-week percentage change in 'occupancy_rate'
- **Formula:** `(occupancy_rate[t-1] - occupancy_rate[t-8]) / occupancy_rate[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.553584+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `transfers_growth_rate_7`

- **Description:** Week-over-week percentage change in 'transfers'
- **Formula:** `(transfers[t-1] - transfers[t-8]) / transfers[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.538227+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

## Lag (20)

### `admissions_lag_1`

- **Description:** Value of 'admissions' observed 1 day(s) earlier
- **Formula:** `admissions[t - 1]`
- **Business meaning:** What admissions was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.458643+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `admissions_lag_14`

- **Description:** Value of 'admissions' observed 14 day(s) earlier
- **Formula:** `admissions[t - 14]`
- **Business meaning:** What admissions was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_lag_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.459578+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_14

### `admissions_lag_3`

- **Description:** Value of 'admissions' observed 3 day(s) earlier
- **Formula:** `admissions[t - 3]`
- **Business meaning:** What admissions was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.459035+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `admissions_lag_30`

- **Description:** Value of 'admissions' observed 30 day(s) earlier
- **Formula:** `admissions[t - 30]`
- **Business meaning:** What admissions was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_lag_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.459760+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_30

### `admissions_lag_7`

- **Description:** Value of 'admissions' observed 7 day(s) earlier
- **Formula:** `admissions[t - 7]`
- **Business meaning:** What admissions was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_lag_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.459288+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_7

### `discharges_lag_1`

- **Description:** Value of 'discharges' observed 1 day(s) earlier
- **Formula:** `discharges[t - 1]`
- **Business meaning:** What discharges was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.459937+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `discharges_lag_14`

- **Description:** Value of 'discharges' observed 14 day(s) earlier
- **Formula:** `discharges[t - 14]`
- **Business meaning:** What discharges was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_lag_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.460445+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_14

### `discharges_lag_3`

- **Description:** Value of 'discharges' observed 3 day(s) earlier
- **Formula:** `discharges[t - 3]`
- **Business meaning:** What discharges was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.460103+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `discharges_lag_30`

- **Description:** Value of 'discharges' observed 30 day(s) earlier
- **Formula:** `discharges[t - 30]`
- **Business meaning:** What discharges was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_lag_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.460594+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_30

### `discharges_lag_7`

- **Description:** Value of 'discharges' observed 7 day(s) earlier
- **Formula:** `discharges[t - 7]`
- **Business meaning:** What discharges was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_lag_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.460288+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_7

### `occupancy_rate_lag_1`

- **Description:** Value of 'occupancy_rate' observed 1 day(s) earlier
- **Formula:** `occupancy_rate[t - 1]`
- **Business meaning:** What occupancy_rate was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.461647+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `occupancy_rate_lag_14`

- **Description:** Value of 'occupancy_rate' observed 14 day(s) earlier
- **Formula:** `occupancy_rate[t - 14]`
- **Business meaning:** What occupancy_rate was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_lag_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.462122+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_14

### `occupancy_rate_lag_3`

- **Description:** Value of 'occupancy_rate' observed 3 day(s) earlier
- **Formula:** `occupancy_rate[t - 3]`
- **Business meaning:** What occupancy_rate was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.461819+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `occupancy_rate_lag_30`

- **Description:** Value of 'occupancy_rate' observed 30 day(s) earlier
- **Formula:** `occupancy_rate[t - 30]`
- **Business meaning:** What occupancy_rate was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_lag_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.462296+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_30

### `occupancy_rate_lag_7`

- **Description:** Value of 'occupancy_rate' observed 7 day(s) earlier
- **Formula:** `occupancy_rate[t - 7]`
- **Business meaning:** What occupancy_rate was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_lag_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.461980+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_7

### `transfers_lag_1`

- **Description:** Value of 'transfers' observed 1 day(s) earlier
- **Formula:** `transfers[t - 1]`
- **Business meaning:** What transfers was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.460737+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `transfers_lag_14`

- **Description:** Value of 'transfers' observed 14 day(s) earlier
- **Formula:** `transfers[t - 14]`
- **Business meaning:** What transfers was 14 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_lag_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.461235+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_14

### `transfers_lag_3`

- **Description:** Value of 'transfers' observed 3 day(s) earlier
- **Formula:** `transfers[t - 3]`
- **Business meaning:** What transfers was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.460916+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `transfers_lag_30`

- **Description:** Value of 'transfers' observed 30 day(s) earlier
- **Formula:** `transfers[t - 30]`
- **Business meaning:** What transfers was 30 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_lag_30`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.461387+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_30

### `transfers_lag_7`

- **Description:** Value of 'transfers' observed 7 day(s) earlier
- **Formula:** `transfers[t - 7]`
- **Business meaning:** What transfers was 7 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_lag_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.461065+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_7

## Momentum (4)

### `admissions_momentum_7`

- **Description:** Absolute change in 'admissions' over the trailing 7 day(s)
- **Formula:** `admissions[t-1] - admissions[t-1-7]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_momentum_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.508244+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `discharges_momentum_7`

- **Description:** Absolute change in 'discharges' over the trailing 7 day(s)
- **Formula:** `discharges[t-1] - discharges[t-1-7]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_momentum_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.523762+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `occupancy_rate_momentum_7`

- **Description:** Absolute change in 'occupancy_rate' over the trailing 7 day(s)
- **Formula:** `occupancy_rate[t-1] - occupancy_rate[t-1-7]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_momentum_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.554029+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `transfers_momentum_7`

- **Description:** Absolute change in 'transfers' over the trailing 7 day(s)
- **Formula:** `transfers[t-1] - transfers[t-1-7]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_momentum_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.538699+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

## Rate Of Change (8)

### `admissions_roc_1`

- **Description:** Percentage rate of change of 'admissions' over 1 day(s)
- **Formula:** `(admissions[t-1] - admissions[t-1-1]) / admissions[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.509046+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `admissions_roc_7`

- **Description:** Percentage rate of change of 'admissions' over 7 day(s)
- **Formula:** `(admissions[t-1] - admissions[t-1-7]) / admissions[t-1-7] * 100`
- **Business meaning:** Percent change over the last 7 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_roc_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.509463+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_7

### `discharges_roc_1`

- **Description:** Percentage rate of change of 'discharges' over 1 day(s)
- **Formula:** `(discharges[t-1] - discharges[t-1-1]) / discharges[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.524628+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `discharges_roc_7`

- **Description:** Percentage rate of change of 'discharges' over 7 day(s)
- **Formula:** `(discharges[t-1] - discharges[t-1-7]) / discharges[t-1-7] * 100`
- **Business meaning:** Percent change over the last 7 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_roc_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.524947+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_7

### `occupancy_rate_roc_1`

- **Description:** Percentage rate of change of 'occupancy_rate' over 1 day(s)
- **Formula:** `(occupancy_rate[t-1] - occupancy_rate[t-1-1]) / occupancy_rate[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.554902+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `occupancy_rate_roc_7`

- **Description:** Percentage rate of change of 'occupancy_rate' over 7 day(s)
- **Formula:** `(occupancy_rate[t-1] - occupancy_rate[t-1-7]) / occupancy_rate[t-1-7] * 100`
- **Business meaning:** Percent change over the last 7 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_roc_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.555230+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_7

### `transfers_roc_1`

- **Description:** Percentage rate of change of 'transfers' over 1 day(s)
- **Formula:** `(transfers[t-1] - transfers[t-1-1]) / transfers[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.539563+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `transfers_roc_7`

- **Description:** Percentage rate of change of 'transfers' over 7 day(s)
- **Formula:** `(transfers[t-1] - transfers[t-1-7]) / transfers[t-1-7] * 100`
- **Business meaning:** Percent change over the last 7 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_roc_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.539872+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_7

## Rolling Statistic (96)

### `admissions_rolling_14_max`

- **Description:** Rolling max of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `max(admissions[t-14:t-1])`
- **Business meaning:** The recent max level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.466681+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_14

### `admissions_rolling_14_mean`

- **Description:** Rolling mean of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `mean(admissions[t-14:t-1])`
- **Business meaning:** The recent mean level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.465415+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_14

### `admissions_rolling_14_median`

- **Description:** Rolling median of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `median(admissions[t-14:t-1])`
- **Business meaning:** The recent median level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.465838+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_14

### `admissions_rolling_14_min`

- **Description:** Rolling min of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `min(admissions[t-14:t-1])`
- **Business meaning:** The recent min level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.466472+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_14

### `admissions_rolling_14_q25`

- **Description:** Rolling quantile_0.25 of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.25(admissions[t-14:t-1])`
- **Business meaning:** The recent quantile_0.25 level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.466991+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_14

### `admissions_rolling_14_q75`

- **Description:** Rolling quantile_0.75 of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.75(admissions[t-14:t-1])`
- **Business meaning:** The recent quantile_0.75 level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.467326+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_14

### `admissions_rolling_14_std`

- **Description:** Rolling std of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `std(admissions[t-14:t-1])`
- **Business meaning:** The recent std level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.466065+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_14

### `admissions_rolling_14_var`

- **Description:** Rolling var of 'admissions' over the trailing 14 day(s), excluding the current day
- **Formula:** `var(admissions[t-14:t-1])`
- **Business meaning:** The recent var level of admissions over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_14_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.466285+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_14

### `admissions_rolling_30_max`

- **Description:** Rolling max of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `max(admissions[t-30:t-1])`
- **Business meaning:** The recent max level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.470470+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_30

### `admissions_rolling_30_mean`

- **Description:** Rolling mean of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `mean(admissions[t-30:t-1])`
- **Business meaning:** The recent mean level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.467518+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_30

### `admissions_rolling_30_median`

- **Description:** Rolling median of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `median(admissions[t-30:t-1])`
- **Business meaning:** The recent median level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.468800+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_30

### `admissions_rolling_30_min`

- **Description:** Rolling min of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `min(admissions[t-30:t-1])`
- **Business meaning:** The recent min level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.470283+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_30

### `admissions_rolling_30_q25`

- **Description:** Rolling quantile_0.25 of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.25(admissions[t-30:t-1])`
- **Business meaning:** The recent quantile_0.25 level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.470874+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_30

### `admissions_rolling_30_q75`

- **Description:** Rolling quantile_0.75 of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.75(admissions[t-30:t-1])`
- **Business meaning:** The recent quantile_0.75 level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.471308+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_30

### `admissions_rolling_30_std`

- **Description:** Rolling std of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `std(admissions[t-30:t-1])`
- **Business meaning:** The recent std level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.469112+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_30

### `admissions_rolling_30_var`

- **Description:** Rolling var of 'admissions' over the trailing 30 day(s), excluding the current day
- **Formula:** `var(admissions[t-30:t-1])`
- **Business meaning:** The recent var level of admissions over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_30_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.470012+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, var, time_series, window_30

### `admissions_rolling_7_max`

- **Description:** Rolling max of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `max(admissions[t-7:t-1])`
- **Business meaning:** The recent max level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.464574+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_7

### `admissions_rolling_7_mean`

- **Description:** Rolling mean of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `mean(admissions[t-7:t-1])`
- **Business meaning:** The recent mean level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.463322+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_7

### `admissions_rolling_7_median`

- **Description:** Rolling median of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `median(admissions[t-7:t-1])`
- **Business meaning:** The recent median level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.463705+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_7

### `admissions_rolling_7_min`

- **Description:** Rolling min of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `min(admissions[t-7:t-1])`
- **Business meaning:** The recent min level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.464401+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_7

### `admissions_rolling_7_q25`

- **Description:** Rolling quantile_0.25 of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.25(admissions[t-7:t-1])`
- **Business meaning:** The recent quantile_0.25 level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.464868+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_7

### `admissions_rolling_7_q75`

- **Description:** Rolling quantile_0.75 of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.75(admissions[t-7:t-1])`
- **Business meaning:** The recent quantile_0.75 level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.465144+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_7

### `admissions_rolling_7_std`

- **Description:** Rolling std of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `std(admissions[t-7:t-1])`
- **Business meaning:** The recent std level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.463954+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_7

### `admissions_rolling_7_var`

- **Description:** Rolling var of 'admissions' over the trailing 7 day(s), excluding the current day
- **Formula:** `var(admissions[t-7:t-1])`
- **Business meaning:** The recent var level of admissions over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_7_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.464154+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_7

### `discharges_rolling_14_max`

- **Description:** Rolling max of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `max(discharges[t-14:t-1])`
- **Business meaning:** The recent max level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.474748+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_14

### `discharges_rolling_14_mean`

- **Description:** Rolling mean of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `mean(discharges[t-14:t-1])`
- **Business meaning:** The recent mean level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.473581+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_14

### `discharges_rolling_14_median`

- **Description:** Rolling median of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `median(discharges[t-14:t-1])`
- **Business meaning:** The recent median level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.473913+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_14

### `discharges_rolling_14_min`

- **Description:** Rolling min of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `min(discharges[t-14:t-1])`
- **Business meaning:** The recent min level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.474517+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_14

### `discharges_rolling_14_q25`

- **Description:** Rolling quantile_0.25 of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.25(discharges[t-14:t-1])`
- **Business meaning:** The recent quantile_0.25 level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.475099+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_14

### `discharges_rolling_14_q75`

- **Description:** Rolling quantile_0.75 of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.75(discharges[t-14:t-1])`
- **Business meaning:** The recent quantile_0.75 level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.475460+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_14

### `discharges_rolling_14_std`

- **Description:** Rolling std of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `std(discharges[t-14:t-1])`
- **Business meaning:** The recent std level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.474110+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_14

### `discharges_rolling_14_var`

- **Description:** Rolling var of 'discharges' over the trailing 14 day(s), excluding the current day
- **Formula:** `var(discharges[t-14:t-1])`
- **Business meaning:** The recent var level of discharges over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_14_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.474323+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_14

### `discharges_rolling_30_max`

- **Description:** Rolling max of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `max(discharges[t-30:t-1])`
- **Business meaning:** The recent max level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.476852+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_30

### `discharges_rolling_30_mean`

- **Description:** Rolling mean of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `mean(discharges[t-30:t-1])`
- **Business meaning:** The recent mean level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.475718+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_30

### `discharges_rolling_30_median`

- **Description:** Rolling median of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `median(discharges[t-30:t-1])`
- **Business meaning:** The recent median level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.476057+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_30

### `discharges_rolling_30_min`

- **Description:** Rolling min of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `min(discharges[t-30:t-1])`
- **Business meaning:** The recent min level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.476680+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_30

### `discharges_rolling_30_q25`

- **Description:** Rolling quantile_0.25 of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.25(discharges[t-30:t-1])`
- **Business meaning:** The recent quantile_0.25 level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.477174+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_30

### `discharges_rolling_30_q75`

- **Description:** Rolling quantile_0.75 of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.75(discharges[t-30:t-1])`
- **Business meaning:** The recent quantile_0.75 level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.477583+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_30

### `discharges_rolling_30_std`

- **Description:** Rolling std of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `std(discharges[t-30:t-1])`
- **Business meaning:** The recent std level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.476287+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_30

### `discharges_rolling_30_var`

- **Description:** Rolling var of 'discharges' over the trailing 30 day(s), excluding the current day
- **Formula:** `var(discharges[t-30:t-1])`
- **Business meaning:** The recent var level of discharges over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_30_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.476499+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, var, time_series, window_30

### `discharges_rolling_7_max`

- **Description:** Rolling max of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `max(discharges[t-7:t-1])`
- **Business meaning:** The recent max level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.472791+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_7

### `discharges_rolling_7_mean`

- **Description:** Rolling mean of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `mean(discharges[t-7:t-1])`
- **Business meaning:** The recent mean level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.471753+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_7

### `discharges_rolling_7_median`

- **Description:** Rolling median of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `median(discharges[t-7:t-1])`
- **Business meaning:** The recent median level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.472043+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_7

### `discharges_rolling_7_min`

- **Description:** Rolling min of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `min(discharges[t-7:t-1])`
- **Business meaning:** The recent min level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.472634+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_7

### `discharges_rolling_7_q25`

- **Description:** Rolling quantile_0.25 of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.25(discharges[t-7:t-1])`
- **Business meaning:** The recent quantile_0.25 level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.473060+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_7

### `discharges_rolling_7_q75`

- **Description:** Rolling quantile_0.75 of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.75(discharges[t-7:t-1])`
- **Business meaning:** The recent quantile_0.75 level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.473368+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_7

### `discharges_rolling_7_std`

- **Description:** Rolling std of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `std(discharges[t-7:t-1])`
- **Business meaning:** The recent std level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.472269+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_7

### `discharges_rolling_7_var`

- **Description:** Rolling var of 'discharges' over the trailing 7 day(s), excluding the current day
- **Formula:** `var(discharges[t-7:t-1])`
- **Business meaning:** The recent var level of discharges over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_7_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.472458+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_7

### `occupancy_rate_rolling_14_max`

- **Description:** Rolling max of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `max(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent max level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.487346+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_14

### `occupancy_rate_rolling_14_mean`

- **Description:** Rolling mean of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `mean(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent mean level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.486159+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_14

### `occupancy_rate_rolling_14_median`

- **Description:** Rolling median of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `median(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent median level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.486514+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_14

### `occupancy_rate_rolling_14_min`

- **Description:** Rolling min of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `min(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent min level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.487143+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_14

### `occupancy_rate_rolling_14_q25`

- **Description:** Rolling quantile_0.25 of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.25(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent quantile_0.25 level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.487633+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_14

### `occupancy_rate_rolling_14_q75`

- **Description:** Rolling quantile_0.75 of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.75(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent quantile_0.75 level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.487997+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_14

### `occupancy_rate_rolling_14_std`

- **Description:** Rolling std of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `std(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent std level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.486766+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_14

### `occupancy_rate_rolling_14_var`

- **Description:** Rolling var of 'occupancy_rate' over the trailing 14 day(s), excluding the current day
- **Formula:** `var(occupancy_rate[t-14:t-1])`
- **Business meaning:** The recent var level of occupancy_rate over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_14_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.486962+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_14

### `occupancy_rate_rolling_30_max`

- **Description:** Rolling max of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `max(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent max level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.489659+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_30

### `occupancy_rate_rolling_30_mean`

- **Description:** Rolling mean of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `mean(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent mean level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.488312+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_30

### `occupancy_rate_rolling_30_median`

- **Description:** Rolling median of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `median(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent median level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.488713+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_30

### `occupancy_rate_rolling_30_min`

- **Description:** Rolling min of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `min(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent min level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.489443+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_30

### `occupancy_rate_rolling_30_q25`

- **Description:** Rolling quantile_0.25 of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.25(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent quantile_0.25 level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.490050+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_30

### `occupancy_rate_rolling_30_q75`

- **Description:** Rolling quantile_0.75 of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.75(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent quantile_0.75 level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.490432+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_30

### `occupancy_rate_rolling_30_std`

- **Description:** Rolling std of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `std(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent std level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.488999+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_30

### `occupancy_rate_rolling_30_var`

- **Description:** Rolling var of 'occupancy_rate' over the trailing 30 day(s), excluding the current day
- **Formula:** `var(occupancy_rate[t-30:t-1])`
- **Business meaning:** The recent var level of occupancy_rate over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_30_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.489224+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, var, time_series, window_30

### `occupancy_rate_rolling_7_max`

- **Description:** Rolling max of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `max(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent max level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.485343+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_7

### `occupancy_rate_rolling_7_mean`

- **Description:** Rolling mean of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `mean(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent mean level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.484232+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_7

### `occupancy_rate_rolling_7_median`

- **Description:** Rolling median of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `median(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent median level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.484533+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_7

### `occupancy_rate_rolling_7_min`

- **Description:** Rolling min of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `min(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent min level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.485134+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_7

### `occupancy_rate_rolling_7_q25`

- **Description:** Rolling quantile_0.25 of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.25(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent quantile_0.25 level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.485649+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_7

### `occupancy_rate_rolling_7_q75`

- **Description:** Rolling quantile_0.75 of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.75(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent quantile_0.75 level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.485956+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_7

### `occupancy_rate_rolling_7_std`

- **Description:** Rolling std of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `std(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent std level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.484764+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_7

### `occupancy_rate_rolling_7_var`

- **Description:** Rolling var of 'occupancy_rate' over the trailing 7 day(s), excluding the current day
- **Formula:** `var(occupancy_rate[t-7:t-1])`
- **Business meaning:** The recent var level of occupancy_rate over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_7_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.484963+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_7

### `transfers_rolling_14_max`

- **Description:** Rolling max of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `max(transfers[t-14:t-1])`
- **Business meaning:** The recent max level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.481101+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_14

### `transfers_rolling_14_mean`

- **Description:** Rolling mean of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `mean(transfers[t-14:t-1])`
- **Business meaning:** The recent mean level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.479899+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_14

### `transfers_rolling_14_median`

- **Description:** Rolling median of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `median(transfers[t-14:t-1])`
- **Business meaning:** The recent median level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.480232+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_14

### `transfers_rolling_14_min`

- **Description:** Rolling min of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `min(transfers[t-14:t-1])`
- **Business meaning:** The recent min level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.480924+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_14

### `transfers_rolling_14_q25`

- **Description:** Rolling quantile_0.25 of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.25(transfers[t-14:t-1])`
- **Business meaning:** The recent quantile_0.25 level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.481432+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_14

### `transfers_rolling_14_q75`

- **Description:** Rolling quantile_0.75 of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `quantile_0.75(transfers[t-14:t-1])`
- **Business meaning:** The recent quantile_0.75 level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.481735+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_14

### `transfers_rolling_14_std`

- **Description:** Rolling std of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `std(transfers[t-14:t-1])`
- **Business meaning:** The recent std level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.480436+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_14

### `transfers_rolling_14_var`

- **Description:** Rolling var of 'transfers' over the trailing 14 day(s), excluding the current day
- **Formula:** `var(transfers[t-14:t-1])`
- **Business meaning:** The recent var level of transfers over the last 14 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_14_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.480680+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_14

### `transfers_rolling_30_max`

- **Description:** Rolling max of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `max(transfers[t-30:t-1])`
- **Business meaning:** The recent max level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.483079+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_30

### `transfers_rolling_30_mean`

- **Description:** Rolling mean of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `mean(transfers[t-30:t-1])`
- **Business meaning:** The recent mean level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.481939+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_30

### `transfers_rolling_30_median`

- **Description:** Rolling median of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `median(transfers[t-30:t-1])`
- **Business meaning:** The recent median level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.482272+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_30

### `transfers_rolling_30_min`

- **Description:** Rolling min of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `min(transfers[t-30:t-1])`
- **Business meaning:** The recent min level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.482896+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_30

### `transfers_rolling_30_q25`

- **Description:** Rolling quantile_0.25 of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.25(transfers[t-30:t-1])`
- **Business meaning:** The recent quantile_0.25 level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.483455+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_30

### `transfers_rolling_30_q75`

- **Description:** Rolling quantile_0.75 of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `quantile_0.75(transfers[t-30:t-1])`
- **Business meaning:** The recent quantile_0.75 level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.483853+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_30

### `transfers_rolling_30_std`

- **Description:** Rolling std of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `std(transfers[t-30:t-1])`
- **Business meaning:** The recent std level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.482469+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_30

### `transfers_rolling_30_var`

- **Description:** Rolling var of 'transfers' over the trailing 30 day(s), excluding the current day
- **Formula:** `var(transfers[t-30:t-1])`
- **Business meaning:** The recent var level of transfers over the last 30 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_30_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.482693+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, var, time_series, window_30

### `transfers_rolling_7_max`

- **Description:** Rolling max of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `max(transfers[t-7:t-1])`
- **Business meaning:** The recent max level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.479048+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_7

### `transfers_rolling_7_mean`

- **Description:** Rolling mean of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `mean(transfers[t-7:t-1])`
- **Business meaning:** The recent mean level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.477937+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_7

### `transfers_rolling_7_median`

- **Description:** Rolling median of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `median(transfers[t-7:t-1])`
- **Business meaning:** The recent median level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.478279+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_7

### `transfers_rolling_7_min`

- **Description:** Rolling min of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `min(transfers[t-7:t-1])`
- **Business meaning:** The recent min level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.478879+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_7

### `transfers_rolling_7_q25`

- **Description:** Rolling quantile_0.25 of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.25(transfers[t-7:t-1])`
- **Business meaning:** The recent quantile_0.25 level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.479357+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_7

### `transfers_rolling_7_q75`

- **Description:** Rolling quantile_0.75 of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `quantile_0.75(transfers[t-7:t-1])`
- **Business meaning:** The recent quantile_0.75 level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.479688+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_7

### `transfers_rolling_7_std`

- **Description:** Rolling std of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `std(transfers[t-7:t-1])`
- **Business meaning:** The recent std level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.478480+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_7

### `transfers_rolling_7_var`

- **Description:** Rolling var of 'transfers' over the trailing 7 day(s), excluding the current day
- **Formula:** `var(transfers[t-7:t-1])`
- **Business meaning:** The recent var level of transfers over the last 7 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_7_var`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.478690+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, var, time_series, window_7

## Rolling Zscore (4)

### `admissions_rolling_zscore_14`

- **Description:** Standardized deviation of the most recent value of 'admissions' from its own trailing 14-day distribution
- **Formula:** `(admissions[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_rolling_zscore_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.509953+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `discharges_rolling_zscore_14`

- **Description:** Standardized deviation of the most recent value of 'discharges' from its own trailing 14-day distribution
- **Formula:** `(discharges[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_rolling_zscore_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.525370+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `occupancy_rate_rolling_zscore_14`

- **Description:** Standardized deviation of the most recent value of 'occupancy_rate' from its own trailing 14-day distribution
- **Formula:** `(occupancy_rate[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_rolling_zscore_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.555632+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `transfers_rolling_zscore_14`

- **Description:** Standardized deviation of the most recent value of 'transfers' from its own trailing 14-day distribution
- **Formula:** `(transfers[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_rolling_zscore_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.540395+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

## Trend (4)

### `admissions_trend_slope_14`

- **Description:** Slope of a linear fit to 'admissions' over the trailing 14 day(s)
- **Formula:** `OLS_slope(admissions[t-14:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_trend_slope_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.507142+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `discharges_trend_slope_14`

- **Description:** Slope of a linear fit to 'discharges' over the trailing 14 day(s)
- **Formula:** `OLS_slope(discharges[t-14:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_trend_slope_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.522865+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `occupancy_rate_trend_slope_14`

- **Description:** Slope of a linear fit to 'occupancy_rate' over the trailing 14 day(s)
- **Formula:** `OLS_slope(occupancy_rate[t-14:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_trend_slope_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.553148+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `transfers_trend_slope_14`

- **Description:** Slope of a linear fit to 'transfers' over the trailing 14 day(s)
- **Formula:** `OLS_slope(transfers[t-14:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_trend_slope_14`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.537662+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

## Volatility (4)

### `admissions_volatility_14`

- **Description:** Coefficient of variation of 'admissions' over the trailing 14 day(s)
- **Formula:** `std(admissions[t-14:t-1]) / mean(admissions[t-14:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** admissions
- **Input columns:** admissions
- **Output column:** `admissions_volatility_14`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.508683+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `discharges_volatility_14`

- **Description:** Coefficient of variation of 'discharges' over the trailing 14 day(s)
- **Formula:** `std(discharges[t-14:t-1]) / mean(discharges[t-14:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** discharges
- **Input columns:** discharges
- **Output column:** `discharges_volatility_14`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.524302+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `occupancy_rate_volatility_14`

- **Description:** Coefficient of variation of 'occupancy_rate' over the trailing 14 day(s)
- **Formula:** `std(occupancy_rate[t-14:t-1]) / mean(occupancy_rate[t-14:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** occupancy_rate
- **Input columns:** occupancy_rate
- **Output column:** `occupancy_rate_volatility_14`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.554492+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `transfers_volatility_14`

- **Description:** Coefficient of variation of 'transfers' over the trailing 14 day(s)
- **Formula:** `std(transfers[t-14:t-1]) / mean(transfers[t-14:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** transfers
- **Input columns:** transfers
- **Output column:** `transfers_volatility_14`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-07-18T15:57:52.539162+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series
