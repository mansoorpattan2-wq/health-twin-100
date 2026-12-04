# Feature Registry

- Registry version: 1.0.0
- Total features: 268

## Acceleration (6)

### `cbp_apprehensions_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'cbp_apprehensions' (second derivative of level)
- **Formula:** `diff(cbp_apprehensions_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** cbp_apprehensions_growth_rate_7
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.371505+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `cbp_custody_population_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'cbp_custody_population' (second derivative of level)
- **Formula:** `diff(cbp_custody_population_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** cbp_custody_population_growth_rate_7
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.919965+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `cbp_transfers_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'cbp_transfers' (second derivative of level)
- **Formula:** `diff(cbp_transfers_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** cbp_transfers_growth_rate_7
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.141848+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `hhs_care_population_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'hhs_care_population' (second derivative of level)
- **Formula:** `diff(hhs_care_population_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** hhs_care_population_growth_rate_7
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.422828+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `hhs_discharges_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'hhs_discharges' (second derivative of level)
- **Formula:** `diff(hhs_discharges_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** hhs_discharges_growth_rate_7
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.706268+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

### `transfer_discharge_imbalance_proxy_acceleration_7`

- **Description:** Change in the week-over-week growth rate of 'transfer_discharge_imbalance_proxy' (second derivative of level)
- **Formula:** `diff(transfer_discharge_imbalance_proxy_growth_rate_7)`
- **Business meaning:** Whether growth itself is speeding up or slowing down — flags inflection points
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy_growth_rate_7
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_acceleration_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.585256+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** acceleration, inflection, time_series

## Calendar (15)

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
- **Created:** 2026-12-04T09:51:14.701159+00:00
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
- **Created:** 2026-12-04T09:51:15.017348+00:00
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
- **Created:** 2026-12-04T09:51:14.903849+00:00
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
- **Created:** 2026-12-04T09:51:14.886919+00:00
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
- **Created:** 2026-12-04T09:51:14.931347+00:00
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
- **Created:** 2026-12-04T09:51:14.917118+00:00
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
- **Created:** 2026-12-04T09:51:14.851902+00:00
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
- **Created:** 2026-12-04T09:51:14.719850+00:00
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
- **Created:** 2026-12-04T09:51:14.721159+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar

### `uac_days_since_series_start`

- **Description:** Cumulative calendar days elapsed since first official observation (2023-01-12).
- **Formula:** `(date[t] - date[0]).days`
- **Business meaning:** Deterministic calendar time index invariant to reporting gaps.
- **Data type:** float64
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `uac_days_since_series_start`
- **Expected range:** (0.0, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.727818+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, cadence, leakage_free

### `uac_is_post_multi_day_gap`

- **Description:** Binary indicator equal to 1 when uac_obs_gap_days > 1 (e.g. post-weekend/holiday).
- **Formula:** `int(uac_obs_gap_days > 1)`
- **Business meaning:** Flags backlog accumulation across non-reporting days.
- **Data type:** float64
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `uac_is_post_multi_day_gap`
- **Expected range:** (0.0, 1.0)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.727763+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, cadence, leakage_free

### `uac_is_sunday_resumption`

- **Description:** Binary indicator equal to 1 when observation date falls on Sunday.
- **Formula:** `int(dayofweek(date[t]) == 6)`
- **Business meaning:** Captures weekly reporting resumption after Friday/Saturday non-reporting window.
- **Data type:** float64
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `uac_is_sunday_resumption`
- **Expected range:** (0.0, 1.0)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.727804+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, cadence, leakage_free

### `uac_obs_gap_days`

- **Description:** Calendar days elapsed between previous reported observation and date t.
- **Formula:** `(date[t] - date[t-1]).days`
- **Business meaning:** Quantifies weekend/holiday reporting pauses before day t's release.
- **Data type:** float64
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `uac_obs_gap_days`
- **Expected range:** (1.0, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.727717+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, cadence, leakage_free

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
- **Created:** 2026-12-04T09:51:14.709594+00:00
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
- **Created:** 2026-12-04T09:51:14.734989+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar

## Cumulative (8)

### `cbp_apprehensions_cumulative_sum`

- **Description:** Running cumulative sum of 'cbp_apprehensions' up to (not including) the current day
- **Formula:** `cumsum(cbp_apprehensions[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.386925+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `cbp_custody_population_cumulative_sum`

- **Description:** Running cumulative sum of 'cbp_custody_population' up to (not including) the current day
- **Formula:** `cumsum(cbp_custody_population[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.934111+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `cbp_transfers_cumulative_sum`

- **Description:** Running cumulative sum of 'cbp_transfers' up to (not including) the current day
- **Formula:** `cumsum(cbp_transfers[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.157472+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `hhs_care_population_cumulative_sum`

- **Description:** Running cumulative sum of 'hhs_care_population' up to (not including) the current day
- **Formula:** `cumsum(hhs_care_population[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.443345+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `hhs_discharges_cumulative_sum`

- **Description:** Running cumulative sum of 'hhs_discharges' up to (not including) the current day
- **Formula:** `cumsum(hhs_discharges[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.721997+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `transfer_discharge_imbalance_proxy_cumulative_sum`

- **Description:** Running cumulative sum of 'transfer_discharge_imbalance_proxy' up to (not including) the current day
- **Formula:** `cumsum(transfer_discharge_imbalance_proxy[:t-1])`
- **Business meaning:** Total accumulated volume to date — useful for capacity/budget-style tracking rather than daily-level forecasting alone
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_cumulative_sum`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.602135+00:00
- **Forecast horizon relevance:** 30_day, 90_day
- **Tags:** cumulative, time_series

### `uac_cum_imbalance_proxy_20obs_lag1`

- **Description:** Trailing 20-observation cumulative sum of transfer_discharge_imbalance_proxy (lagged).
- **Formula:** `sum_{i=1..20} transfer_discharge_imbalance_proxy[t-i]`
- **Business meaning:** Approximates ~1 reporting month of sustained transfer-discharge imbalance pressure.
- **Data type:** float64
- **Dependencies:** transfer_discharge_imbalance_proxy[t-1]
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `uac_cum_imbalance_proxy_20obs_lag1`
- **Expected range:** (None, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.762063+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

### `uac_cum_imbalance_proxy_5obs_lag1`

- **Description:** Trailing 5-observation cumulative sum of transfer_discharge_imbalance_proxy (lagged).
- **Formula:** `sum_{i=1..5} transfer_discharge_imbalance_proxy[t-i]`
- **Business meaning:** Approximates ~1 reporting week of cumulative transfer-discharge imbalance pressure.
- **Data type:** float64
- **Dependencies:** transfer_discharge_imbalance_proxy[t-1]
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `uac_cum_imbalance_proxy_5obs_lag1`
- **Expected range:** (None, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.762048+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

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
- **Created:** 2026-12-04T09:51:15.013632+00:00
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
- **Created:** 2026-12-04T09:51:15.013567+00:00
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
- **Created:** 2026-12-04T09:51:15.013739+00:00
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
- **Created:** 2026-12-04T09:51:15.013719+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day, 90_day
- **Tags:** calendar, cyclical_encoding

## Difference (14)

### `cbp_apprehensions_diff_1`

- **Description:** Simple difference of 'cbp_apprehensions' from 1 day(s) earlier
- **Formula:** `cbp_apprehensions[t-1] - cbp_apprehensions[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.388786+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `cbp_apprehensions_diff_5`

- **Description:** Simple difference of 'cbp_apprehensions' from 5 day(s) earlier
- **Formula:** `cbp_apprehensions[t-1] - cbp_apprehensions[t-1-5]`
- **Business meaning:** Raw change over 5 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_diff_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.390372+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_5

### `cbp_custody_population_diff_1`

- **Description:** Simple difference of 'cbp_custody_population' from 1 day(s) earlier
- **Formula:** `cbp_custody_population[t-1] - cbp_custody_population[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.935286+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `cbp_custody_population_diff_5`

- **Description:** Simple difference of 'cbp_custody_population' from 5 day(s) earlier
- **Formula:** `cbp_custody_population[t-1] - cbp_custody_population[t-1-5]`
- **Business meaning:** Raw change over 5 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_diff_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.936618+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_5

### `cbp_transfers_diff_1`

- **Description:** Simple difference of 'cbp_transfers' from 1 day(s) earlier
- **Formula:** `cbp_transfers[t-1] - cbp_transfers[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.159075+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `cbp_transfers_diff_5`

- **Description:** Simple difference of 'cbp_transfers' from 5 day(s) earlier
- **Formula:** `cbp_transfers[t-1] - cbp_transfers[t-1-5]`
- **Business meaning:** Raw change over 5 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_diff_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.160943+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_5

### `hhs_care_population_diff_1`

- **Description:** Simple difference of 'hhs_care_population' from 1 day(s) earlier
- **Formula:** `hhs_care_population[t-1] - hhs_care_population[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.447148+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `hhs_care_population_diff_5`

- **Description:** Simple difference of 'hhs_care_population' from 5 day(s) earlier
- **Formula:** `hhs_care_population[t-1] - hhs_care_population[t-1-5]`
- **Business meaning:** Raw change over 5 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_diff_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.448954+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_5

### `hhs_discharges_diff_1`

- **Description:** Simple difference of 'hhs_discharges' from 1 day(s) earlier
- **Formula:** `hhs_discharges[t-1] - hhs_discharges[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.723428+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `hhs_discharges_diff_5`

- **Description:** Simple difference of 'hhs_discharges' from 5 day(s) earlier
- **Formula:** `hhs_discharges[t-1] - hhs_discharges[t-1-5]`
- **Business meaning:** Raw change over 5 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_diff_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.724866+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_5

### `transfer_discharge_imbalance_proxy_diff_1`

- **Description:** Simple difference of 'transfer_discharge_imbalance_proxy' from 1 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t-1] - transfer_discharge_imbalance_proxy[t-1-1]`
- **Business meaning:** Raw change over 1 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_diff_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.603818+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_1

### `transfer_discharge_imbalance_proxy_diff_5`

- **Description:** Simple difference of 'transfer_discharge_imbalance_proxy' from 5 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t-1] - transfer_discharge_imbalance_proxy[t-1-5]`
- **Business meaning:** Raw change over 5 day(s) — the un-normalized counterpart to rate of change
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_diff_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.606218+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** difference, time_series, period_5

### `uac_care_delta_per_obs_day_lag1`

- **Description:** Lagged daily-normalized rate of change in HHS care population.
- **Formula:** `(hhs_care_population[t-1] - hhs_care_population[t-2]) / max(gap[t-1], 1)`
- **Business meaning:** Captures true velocity of HHS care load across irregular reporting gaps.
- **Data type:** float64
- **Dependencies:** hhs_care_population[t-1]
- **Input columns:** hhs_care_population
- **Output column:** `uac_care_delta_per_obs_day_lag1`
- **Expected range:** (None, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.762013+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

### `uac_net_cbp_accumulation_lag1`

- **Description:** Lagged difference between CBP apprehensions and CBP transfers out.
- **Formula:** `cbp_apprehensions[t-1] - cbp_transfers[t-1]`
- **Business meaning:** Leading indicator of upstream CBP custody buildup prior to HHS transfers.
- **Data type:** float64
- **Dependencies:** cbp_apprehensions[t-1], cbp_transfers[t-1]
- **Input columns:** cbp_apprehensions, cbp_transfers
- **Output column:** `uac_net_cbp_accumulation_lag1`
- **Expected range:** (None, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.762028+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

## Ewma (12)

### `cbp_apprehensions_ewma_20`

- **Description:** Exponentially weighted moving average of 'cbp_apprehensions' with span=20
- **Formula:** `EWMA(cbp_apprehensions, span=20)`
- **Business meaning:** A recency-weighted average of cbp_apprehensions — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_ewma_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.181713+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_20

### `cbp_apprehensions_ewma_5`

- **Description:** Exponentially weighted moving average of 'cbp_apprehensions' with span=5
- **Formula:** `EWMA(cbp_apprehensions, span=5)`
- **Business meaning:** A recency-weighted average of cbp_apprehensions — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_ewma_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.180084+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_5

### `cbp_custody_population_ewma_20`

- **Description:** Exponentially weighted moving average of 'cbp_custody_population' with span=20
- **Formula:** `EWMA(cbp_custody_population, span=20)`
- **Business meaning:** A recency-weighted average of cbp_custody_population — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_ewma_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.172923+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_20

### `cbp_custody_population_ewma_5`

- **Description:** Exponentially weighted moving average of 'cbp_custody_population' with span=5
- **Formula:** `EWMA(cbp_custody_population, span=5)`
- **Business meaning:** A recency-weighted average of cbp_custody_population — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_ewma_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.171515+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_5

### `cbp_transfers_ewma_20`

- **Description:** Exponentially weighted moving average of 'cbp_transfers' with span=20
- **Formula:** `EWMA(cbp_transfers, span=20)`
- **Business meaning:** A recency-weighted average of cbp_transfers — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_ewma_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.177424+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_20

### `cbp_transfers_ewma_5`

- **Description:** Exponentially weighted moving average of 'cbp_transfers' with span=5
- **Formula:** `EWMA(cbp_transfers, span=5)`
- **Business meaning:** A recency-weighted average of cbp_transfers — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_ewma_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.175086+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_5

### `hhs_care_population_ewma_20`

- **Description:** Exponentially weighted moving average of 'hhs_care_population' with span=20
- **Formula:** `EWMA(hhs_care_population, span=20)`
- **Business meaning:** A recency-weighted average of hhs_care_population — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_ewma_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.166185+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_20

### `hhs_care_population_ewma_5`

- **Description:** Exponentially weighted moving average of 'hhs_care_population' with span=5
- **Formula:** `EWMA(hhs_care_population, span=5)`
- **Business meaning:** A recency-weighted average of hhs_care_population — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_ewma_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.164772+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_5

### `hhs_discharges_ewma_20`

- **Description:** Exponentially weighted moving average of 'hhs_discharges' with span=20
- **Formula:** `EWMA(hhs_discharges, span=20)`
- **Business meaning:** A recency-weighted average of hhs_discharges — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_ewma_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.169539+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_20

### `hhs_discharges_ewma_5`

- **Description:** Exponentially weighted moving average of 'hhs_discharges' with span=5
- **Formula:** `EWMA(hhs_discharges, span=5)`
- **Business meaning:** A recency-weighted average of hhs_discharges — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_ewma_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.168182+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_5

### `transfer_discharge_imbalance_proxy_ewma_20`

- **Description:** Exponentially weighted moving average of 'transfer_discharge_imbalance_proxy' with span=20
- **Formula:** `EWMA(transfer_discharge_imbalance_proxy, span=20)`
- **Business meaning:** A recency-weighted average of transfer_discharge_imbalance_proxy — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_ewma_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.185223+00:00
- **Forecast horizon relevance:** 14_day, 30_day
- **Tags:** ewma, smoothing, time_series, span_20

### `transfer_discharge_imbalance_proxy_ewma_5`

- **Description:** Exponentially weighted moving average of 'transfer_discharge_imbalance_proxy' with span=5
- **Formula:** `EWMA(transfer_discharge_imbalance_proxy, span=5)`
- **Business meaning:** A recency-weighted average of transfer_discharge_imbalance_proxy — reacts faster to recent shifts than an equal-weight rolling mean of the same length
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_ewma_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.183811+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** ewma, smoothing, time_series, span_5

## Growth (6)

### `cbp_apprehensions_growth_rate_7`

- **Description:** Week-over-week percentage change in 'cbp_apprehensions'
- **Formula:** `(cbp_apprehensions[t-1] - cbp_apprehensions[t-8]) / cbp_apprehensions[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.369758+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `cbp_custody_population_growth_rate_7`

- **Description:** Week-over-week percentage change in 'cbp_custody_population'
- **Formula:** `(cbp_custody_population[t-1] - cbp_custody_population[t-8]) / cbp_custody_population[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.918666+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `cbp_transfers_growth_rate_7`

- **Description:** Week-over-week percentage change in 'cbp_transfers'
- **Formula:** `(cbp_transfers[t-1] - cbp_transfers[t-8]) / cbp_transfers[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.140036+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `hhs_care_population_growth_rate_7`

- **Description:** Week-over-week percentage change in 'hhs_care_population'
- **Formula:** `(hhs_care_population[t-1] - hhs_care_population[t-8]) / hhs_care_population[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.420705+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `hhs_discharges_growth_rate_7`

- **Description:** Week-over-week percentage change in 'hhs_discharges'
- **Formula:** `(hhs_discharges[t-1] - hhs_discharges[t-8]) / hhs_discharges[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.704322+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

### `transfer_discharge_imbalance_proxy_growth_rate_7`

- **Description:** Week-over-week percentage change in 'transfer_discharge_imbalance_proxy'
- **Formula:** `(transfer_discharge_imbalance_proxy[t-1] - transfer_discharge_imbalance_proxy[t-8]) / transfer_discharge_imbalance_proxy[t-8]`
- **Business meaning:** Normalized growth rate — comparable across facilities of different baseline size
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_growth_rate_7`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.583622+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** growth_rate, normalized, time_series

## Lag (37)

### `cbp_apprehensions_lag_1`

- **Description:** Value of 'cbp_apprehensions' observed 1 day(s) earlier
- **Formula:** `cbp_apprehensions[t - 1]`
- **Business meaning:** What cbp_apprehensions was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.809581+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `cbp_apprehensions_lag_10`

- **Description:** Value of 'cbp_apprehensions' observed 10 day(s) earlier
- **Formula:** `cbp_apprehensions[t - 10]`
- **Business meaning:** What cbp_apprehensions was 10 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_lag_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.817200+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_10

### `cbp_apprehensions_lag_2`

- **Description:** Value of 'cbp_apprehensions' observed 2 day(s) earlier
- **Formula:** `cbp_apprehensions[t - 2]`
- **Business meaning:** What cbp_apprehensions was 2 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_lag_2`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.812146+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_2

### `cbp_apprehensions_lag_20`

- **Description:** Value of 'cbp_apprehensions' observed 20 day(s) earlier
- **Formula:** `cbp_apprehensions[t - 20]`
- **Business meaning:** What cbp_apprehensions was 20 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_lag_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.818913+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_20

### `cbp_apprehensions_lag_3`

- **Description:** Value of 'cbp_apprehensions' observed 3 day(s) earlier
- **Formula:** `cbp_apprehensions[t - 3]`
- **Business meaning:** What cbp_apprehensions was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.813981+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `cbp_apprehensions_lag_5`

- **Description:** Value of 'cbp_apprehensions' observed 5 day(s) earlier
- **Formula:** `cbp_apprehensions[t - 5]`
- **Business meaning:** What cbp_apprehensions was 5 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_lag_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.815545+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_5

### `cbp_custody_population_lag_1`

- **Description:** Value of 'cbp_custody_population' observed 1 day(s) earlier
- **Formula:** `cbp_custody_population[t - 1]`
- **Business meaning:** What cbp_custody_population was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.786925+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `cbp_custody_population_lag_10`

- **Description:** Value of 'cbp_custody_population' observed 10 day(s) earlier
- **Formula:** `cbp_custody_population[t - 10]`
- **Business meaning:** What cbp_custody_population was 10 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_lag_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.794128+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_10

### `cbp_custody_population_lag_2`

- **Description:** Value of 'cbp_custody_population' observed 2 day(s) earlier
- **Formula:** `cbp_custody_population[t - 2]`
- **Business meaning:** What cbp_custody_population was 2 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_lag_2`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.788459+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_2

### `cbp_custody_population_lag_20`

- **Description:** Value of 'cbp_custody_population' observed 20 day(s) earlier
- **Formula:** `cbp_custody_population[t - 20]`
- **Business meaning:** What cbp_custody_population was 20 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_lag_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.796139+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_20

### `cbp_custody_population_lag_3`

- **Description:** Value of 'cbp_custody_population' observed 3 day(s) earlier
- **Formula:** `cbp_custody_population[t - 3]`
- **Business meaning:** What cbp_custody_population was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.789953+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `cbp_custody_population_lag_5`

- **Description:** Value of 'cbp_custody_population' observed 5 day(s) earlier
- **Formula:** `cbp_custody_population[t - 5]`
- **Business meaning:** What cbp_custody_population was 5 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_lag_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.791900+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_5

### `cbp_transfers_lag_1`

- **Description:** Value of 'cbp_transfers' observed 1 day(s) earlier
- **Formula:** `cbp_transfers[t - 1]`
- **Business meaning:** What cbp_transfers was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.798706+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `cbp_transfers_lag_10`

- **Description:** Value of 'cbp_transfers' observed 10 day(s) earlier
- **Formula:** `cbp_transfers[t - 10]`
- **Business meaning:** What cbp_transfers was 10 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_lag_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.805786+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_10

### `cbp_transfers_lag_2`

- **Description:** Value of 'cbp_transfers' observed 2 day(s) earlier
- **Formula:** `cbp_transfers[t - 2]`
- **Business meaning:** What cbp_transfers was 2 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_lag_2`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.800736+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_2

### `cbp_transfers_lag_20`

- **Description:** Value of 'cbp_transfers' observed 20 day(s) earlier
- **Formula:** `cbp_transfers[t - 20]`
- **Business meaning:** What cbp_transfers was 20 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_lag_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.807305+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_20

### `cbp_transfers_lag_3`

- **Description:** Value of 'cbp_transfers' observed 3 day(s) earlier
- **Formula:** `cbp_transfers[t - 3]`
- **Business meaning:** What cbp_transfers was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.802310+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `cbp_transfers_lag_5`

- **Description:** Value of 'cbp_transfers' observed 5 day(s) earlier
- **Formula:** `cbp_transfers[t - 5]`
- **Business meaning:** What cbp_transfers was 5 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_lag_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.804113+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_5

### `hhs_care_population_lag_1`

- **Description:** Value of 'hhs_care_population' observed 1 day(s) earlier
- **Formula:** `hhs_care_population[t - 1]`
- **Business meaning:** What hhs_care_population was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.767272+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `hhs_care_population_lag_10`

- **Description:** Value of 'hhs_care_population' observed 10 day(s) earlier
- **Formula:** `hhs_care_population[t - 10]`
- **Business meaning:** What hhs_care_population was 10 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_lag_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.773279+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_10

### `hhs_care_population_lag_2`

- **Description:** Value of 'hhs_care_population' observed 2 day(s) earlier
- **Formula:** `hhs_care_population[t - 2]`
- **Business meaning:** What hhs_care_population was 2 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_lag_2`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.768649+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_2

### `hhs_care_population_lag_20`

- **Description:** Value of 'hhs_care_population' observed 20 day(s) earlier
- **Formula:** `hhs_care_population[t - 20]`
- **Business meaning:** What hhs_care_population was 20 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_lag_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.774975+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_20

### `hhs_care_population_lag_3`

- **Description:** Value of 'hhs_care_population' observed 3 day(s) earlier
- **Formula:** `hhs_care_population[t - 3]`
- **Business meaning:** What hhs_care_population was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.770361+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `hhs_care_population_lag_5`

- **Description:** Value of 'hhs_care_population' observed 5 day(s) earlier
- **Formula:** `hhs_care_population[t - 5]`
- **Business meaning:** What hhs_care_population was 5 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_lag_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.771901+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_5

### `hhs_discharges_lag_1`

- **Description:** Value of 'hhs_discharges' observed 1 day(s) earlier
- **Formula:** `hhs_discharges[t - 1]`
- **Business meaning:** What hhs_discharges was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.777235+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `hhs_discharges_lag_10`

- **Description:** Value of 'hhs_discharges' observed 10 day(s) earlier
- **Formula:** `hhs_discharges[t - 10]`
- **Business meaning:** What hhs_discharges was 10 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_lag_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.783587+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_10

### `hhs_discharges_lag_2`

- **Description:** Value of 'hhs_discharges' observed 2 day(s) earlier
- **Formula:** `hhs_discharges[t - 2]`
- **Business meaning:** What hhs_discharges was 2 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_lag_2`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.779278+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_2

### `hhs_discharges_lag_20`

- **Description:** Value of 'hhs_discharges' observed 20 day(s) earlier
- **Formula:** `hhs_discharges[t - 20]`
- **Business meaning:** What hhs_discharges was 20 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_lag_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.785050+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_20

### `hhs_discharges_lag_3`

- **Description:** Value of 'hhs_discharges' observed 3 day(s) earlier
- **Formula:** `hhs_discharges[t - 3]`
- **Business meaning:** What hhs_discharges was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.780822+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `hhs_discharges_lag_5`

- **Description:** Value of 'hhs_discharges' observed 5 day(s) earlier
- **Formula:** `hhs_discharges[t - 5]`
- **Business meaning:** What hhs_discharges was 5 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_lag_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.782188+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_5

### `transfer_discharge_imbalance_proxy_lag_1`

- **Description:** Value of 'transfer_discharge_imbalance_proxy' observed 1 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t - 1]`
- **Business meaning:** What transfer_discharge_imbalance_proxy was 1 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_lag_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.820582+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_1

### `transfer_discharge_imbalance_proxy_lag_10`

- **Description:** Value of 'transfer_discharge_imbalance_proxy' observed 10 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t - 10]`
- **Business meaning:** What transfer_discharge_imbalance_proxy was 10 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_lag_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.829112+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_10

### `transfer_discharge_imbalance_proxy_lag_2`

- **Description:** Value of 'transfer_discharge_imbalance_proxy' observed 2 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t - 2]`
- **Business meaning:** What transfer_discharge_imbalance_proxy was 2 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_lag_2`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.822181+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_2

### `transfer_discharge_imbalance_proxy_lag_20`

- **Description:** Value of 'transfer_discharge_imbalance_proxy' observed 20 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t - 20]`
- **Business meaning:** What transfer_discharge_imbalance_proxy was 20 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_lag_20`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.830995+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** lag, persistence, time_series, lag_20

### `transfer_discharge_imbalance_proxy_lag_3`

- **Description:** Value of 'transfer_discharge_imbalance_proxy' observed 3 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t - 3]`
- **Business meaning:** What transfer_discharge_imbalance_proxy was 3 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_lag_3`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.823723+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** lag, persistence, time_series, lag_3

### `transfer_discharge_imbalance_proxy_lag_5`

- **Description:** Value of 'transfer_discharge_imbalance_proxy' observed 5 day(s) earlier
- **Formula:** `transfer_discharge_imbalance_proxy[t - 5]`
- **Business meaning:** What transfer_discharge_imbalance_proxy was 5 day(s) ago — a direct persistence signal, and for lag=7/14 a same-weekday comparison
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_lag_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.825865+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** lag, persistence, time_series, lag_5

### `uac_obs_gap_days_lag1`

- **Description:** Previous observation interval in calendar days.
- **Formula:** `shift(uac_obs_gap_days, 1)`
- **Business meaning:** Captures cadence irregularity on the preceding reporting cycle.
- **Data type:** float64
- **Dependencies:** date
- **Input columns:** date
- **Output column:** `uac_obs_gap_days_lag1`
- **Expected range:** (1.0, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.727788+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, cadence, leakage_free

## Momentum (6)

### `cbp_apprehensions_momentum_5`

- **Description:** Absolute change in 'cbp_apprehensions' over the trailing 5 day(s)
- **Formula:** `cbp_apprehensions[t-1] - cbp_apprehensions[t-1-5]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_momentum_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.373574+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `cbp_custody_population_momentum_5`

- **Description:** Absolute change in 'cbp_custody_population' over the trailing 5 day(s)
- **Formula:** `cbp_custody_population[t-1] - cbp_custody_population[t-1-5]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_momentum_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.921967+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `cbp_transfers_momentum_5`

- **Description:** Absolute change in 'cbp_transfers' over the trailing 5 day(s)
- **Formula:** `cbp_transfers[t-1] - cbp_transfers[t-1-5]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_momentum_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.144591+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `hhs_care_population_momentum_5`

- **Description:** Absolute change in 'hhs_care_population' over the trailing 5 day(s)
- **Formula:** `hhs_care_population[t-1] - hhs_care_population[t-1-5]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_momentum_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.424547+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `hhs_discharges_momentum_5`

- **Description:** Absolute change in 'hhs_discharges' over the trailing 5 day(s)
- **Formula:** `hhs_discharges[t-1] - hhs_discharges[t-1-5]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_momentum_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.707942+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

### `transfer_discharge_imbalance_proxy_momentum_5`

- **Description:** Absolute change in 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s)
- **Formula:** `transfer_discharge_imbalance_proxy[t-1] - transfer_discharge_imbalance_proxy[t-1-5]`
- **Business meaning:** Raw directional push over the window, in the metric's own units (unlike growth rate, not normalized)
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_momentum_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.586974+00:00
- **Forecast horizon relevance:** 7_day, 14_day
- **Tags:** momentum, time_series

## Rate Of Change (16)

### `cbp_apprehensions_roc_1`

- **Description:** Percentage rate of change of 'cbp_apprehensions' over 1 day(s)
- **Formula:** `(cbp_apprehensions[t-1] - cbp_apprehensions[t-1-1]) / cbp_apprehensions[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.380402+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `cbp_apprehensions_roc_5`

- **Description:** Percentage rate of change of 'cbp_apprehensions' over 5 day(s)
- **Formula:** `(cbp_apprehensions[t-1] - cbp_apprehensions[t-1-5]) / cbp_apprehensions[t-1-5] * 100`
- **Business meaning:** Percent change over the last 5 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_roc_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.382671+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_5

### `cbp_custody_population_roc_1`

- **Description:** Percentage rate of change of 'cbp_custody_population' over 1 day(s)
- **Formula:** `(cbp_custody_population[t-1] - cbp_custody_population[t-1-1]) / cbp_custody_population[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.926891+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `cbp_custody_population_roc_5`

- **Description:** Percentage rate of change of 'cbp_custody_population' over 5 day(s)
- **Formula:** `(cbp_custody_population[t-1] - cbp_custody_population[t-1-5]) / cbp_custody_population[t-1-5] * 100`
- **Business meaning:** Percent change over the last 5 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_roc_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.929603+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_5

### `cbp_transfers_roc_1`

- **Description:** Percentage rate of change of 'cbp_transfers' over 1 day(s)
- **Formula:** `(cbp_transfers[t-1] - cbp_transfers[t-1-1]) / cbp_transfers[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.150402+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `cbp_transfers_roc_5`

- **Description:** Percentage rate of change of 'cbp_transfers' over 5 day(s)
- **Formula:** `(cbp_transfers[t-1] - cbp_transfers[t-1-5]) / cbp_transfers[t-1-5] * 100`
- **Business meaning:** Percent change over the last 5 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_roc_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.153084+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_5

### `hhs_care_population_roc_1`

- **Description:** Percentage rate of change of 'hhs_care_population' over 1 day(s)
- **Formula:** `(hhs_care_population[t-1] - hhs_care_population[t-1-1]) / hhs_care_population[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.433810+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `hhs_care_population_roc_5`

- **Description:** Percentage rate of change of 'hhs_care_population' over 5 day(s)
- **Formula:** `(hhs_care_population[t-1] - hhs_care_population[t-1-5]) / hhs_care_population[t-1-5] * 100`
- **Business meaning:** Percent change over the last 5 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_roc_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.437072+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_5

### `hhs_discharges_roc_1`

- **Description:** Percentage rate of change of 'hhs_discharges' over 1 day(s)
- **Formula:** `(hhs_discharges[t-1] - hhs_discharges[t-1-1]) / hhs_discharges[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.714859+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `hhs_discharges_roc_5`

- **Description:** Percentage rate of change of 'hhs_discharges' over 5 day(s)
- **Formula:** `(hhs_discharges[t-1] - hhs_discharges[t-1-5]) / hhs_discharges[t-1-5] * 100`
- **Business meaning:** Percent change over the last 5 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_roc_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.717396+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_5

### `transfer_discharge_imbalance_proxy_roc_1`

- **Description:** Percentage rate of change of 'transfer_discharge_imbalance_proxy' over 1 day(s)
- **Formula:** `(transfer_discharge_imbalance_proxy[t-1] - transfer_discharge_imbalance_proxy[t-1-1]) / transfer_discharge_imbalance_proxy[t-1-1] * 100`
- **Business meaning:** Percent change over the last 1 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_roc_1`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.593413+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_1

### `transfer_discharge_imbalance_proxy_roc_5`

- **Description:** Percentage rate of change of 'transfer_discharge_imbalance_proxy' over 5 day(s)
- **Formula:** `(transfer_discharge_imbalance_proxy[t-1] - transfer_discharge_imbalance_proxy[t-1-5]) / transfer_discharge_imbalance_proxy[t-1-5] * 100`
- **Business meaning:** Percent change over the last 5 day(s) — a normalized short-term momentum signal
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_roc_5`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.597195+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** rate_of_change, time_series, period_5

### `uac_cbp_to_hhs_load_ratio_lag1`

- **Description:** Lagged ratio of CBP custody population to HHS care population.
- **Formula:** `cbp_custody_population[t-1] / max(hhs_care_population[t-1], 1)`
- **Business meaning:** Signals upstream queue weight relative to downstream HHS capacity demand.
- **Data type:** float64
- **Dependencies:** cbp_custody_population[t-1], hhs_care_population[t-1]
- **Input columns:** cbp_custody_population, hhs_care_population
- **Output column:** `uac_cbp_to_hhs_load_ratio_lag1`
- **Expected range:** (0.0, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.761980+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

### `uac_discharge_to_care_ratio_lag1`

- **Description:** Lagged HHS discharge turnover rate relative to HHS care population.
- **Formula:** `hhs_discharges[t-1] / max(hhs_care_population[t-1], 1)`
- **Business meaning:** Measures recent sponsor placement throughput normalized by care load.
- **Data type:** float64
- **Dependencies:** hhs_discharges[t-1], hhs_care_population[t-1]
- **Input columns:** hhs_discharges, hhs_care_population
- **Output column:** `uac_discharge_to_care_ratio_lag1`
- **Expected range:** (0.0, 1.0)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.761906+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

### `uac_imbalance_proxy_to_care_pct_lag1`

- **Description:** Lagged transfer-discharge imbalance proxy scaled by HHS care load.
- **Formula:** `transfer_discharge_imbalance_proxy[t-1] / max(hhs_care_population[t-1], 1)`
- **Business meaning:** Normalizes net transfer-discharge proxy relative to current HHS population scale.
- **Data type:** float64
- **Dependencies:** transfer_discharge_imbalance_proxy[t-1], hhs_care_population[t-1]
- **Input columns:** transfer_discharge_imbalance_proxy, hhs_care_population
- **Output column:** `uac_imbalance_proxy_to_care_pct_lag1`
- **Expected range:** (None, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.761997+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

### `uac_transfer_to_custody_ratio_lag1`

- **Description:** Lagged CBP transfer outflow rate relative to CBP custody stock.
- **Formula:** `cbp_transfers[t-1] / max(cbp_custody_population[t-1], 1)`
- **Business meaning:** Reflects speed of CBP-to-HHS handoff pressure on the preceding observation.
- **Data type:** float64
- **Dependencies:** cbp_transfers[t-1], cbp_custody_population[t-1]
- **Input columns:** cbp_transfers, cbp_custody_population
- **Output column:** `uac_transfer_to_custody_ratio_lag1`
- **Expected range:** (0.0, None)
- **Version:** 0.2.0-uac
- **Author:** healthtwin-uac
- **Created:** 2026-12-04T09:51:12.761959+00:00
- **Forecast horizon relevance:** 5d, 10d, 20d
- **Tags:** uac, flow_pressure, lagged_t_minus_1, leakage_free

## Rolling Statistic (126)

### `cbp_apprehensions_rolling_10_max`

- **Description:** Rolling max of 'cbp_apprehensions' over the trailing 10 day(s), excluding the current day
- **Formula:** `max(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** The recent max level of cbp_apprehensions over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_10_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.061303+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_10

### `cbp_apprehensions_rolling_10_mean`

- **Description:** Rolling mean of 'cbp_apprehensions' over the trailing 10 day(s), excluding the current day
- **Formula:** `mean(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** The recent mean level of cbp_apprehensions over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_10_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.052104+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_10

### `cbp_apprehensions_rolling_10_median`

- **Description:** Rolling median of 'cbp_apprehensions' over the trailing 10 day(s), excluding the current day
- **Formula:** `median(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** The recent median level of cbp_apprehensions over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_10_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.054812+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_10

### `cbp_apprehensions_rolling_10_min`

- **Description:** Rolling min of 'cbp_apprehensions' over the trailing 10 day(s), excluding the current day
- **Formula:** `min(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** The recent min level of cbp_apprehensions over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_10_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.059014+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_10

### `cbp_apprehensions_rolling_10_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_apprehensions' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_apprehensions over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_10_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.063589+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_10

### `cbp_apprehensions_rolling_10_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_apprehensions' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_apprehensions over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_10_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.065848+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_10

### `cbp_apprehensions_rolling_10_std`

- **Description:** Rolling std of 'cbp_apprehensions' over the trailing 10 day(s), excluding the current day
- **Formula:** `std(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** The recent std level of cbp_apprehensions over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_10_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.056878+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_10

### `cbp_apprehensions_rolling_20_max`

- **Description:** Rolling max of 'cbp_apprehensions' over the trailing 20 day(s), excluding the current day
- **Formula:** `max(cbp_apprehensions[t-20:t-1])`
- **Business meaning:** The recent max level of cbp_apprehensions over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_20_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.079887+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_20

### `cbp_apprehensions_rolling_20_mean`

- **Description:** Rolling mean of 'cbp_apprehensions' over the trailing 20 day(s), excluding the current day
- **Formula:** `mean(cbp_apprehensions[t-20:t-1])`
- **Business meaning:** The recent mean level of cbp_apprehensions over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_20_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.067957+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_20

### `cbp_apprehensions_rolling_20_median`

- **Description:** Rolling median of 'cbp_apprehensions' over the trailing 20 day(s), excluding the current day
- **Formula:** `median(cbp_apprehensions[t-20:t-1])`
- **Business meaning:** The recent median level of cbp_apprehensions over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_20_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.070859+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_20

### `cbp_apprehensions_rolling_20_min`

- **Description:** Rolling min of 'cbp_apprehensions' over the trailing 20 day(s), excluding the current day
- **Formula:** `min(cbp_apprehensions[t-20:t-1])`
- **Business meaning:** The recent min level of cbp_apprehensions over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_20_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.076097+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_20

### `cbp_apprehensions_rolling_20_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_apprehensions' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_apprehensions[t-20:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_apprehensions over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_20_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.082484+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_20

### `cbp_apprehensions_rolling_20_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_apprehensions' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_apprehensions[t-20:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_apprehensions over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_20_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.084936+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_20

### `cbp_apprehensions_rolling_20_std`

- **Description:** Rolling std of 'cbp_apprehensions' over the trailing 20 day(s), excluding the current day
- **Formula:** `std(cbp_apprehensions[t-20:t-1])`
- **Business meaning:** The recent std level of cbp_apprehensions over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_20_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.073306+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_20

### `cbp_apprehensions_rolling_5_max`

- **Description:** Rolling max of 'cbp_apprehensions' over the trailing 5 day(s), excluding the current day
- **Formula:** `max(cbp_apprehensions[t-5:t-1])`
- **Business meaning:** The recent max level of cbp_apprehensions over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_5_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.045393+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_5

### `cbp_apprehensions_rolling_5_mean`

- **Description:** Rolling mean of 'cbp_apprehensions' over the trailing 5 day(s), excluding the current day
- **Formula:** `mean(cbp_apprehensions[t-5:t-1])`
- **Business meaning:** The recent mean level of cbp_apprehensions over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_5_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.035844+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_5

### `cbp_apprehensions_rolling_5_median`

- **Description:** Rolling median of 'cbp_apprehensions' over the trailing 5 day(s), excluding the current day
- **Formula:** `median(cbp_apprehensions[t-5:t-1])`
- **Business meaning:** The recent median level of cbp_apprehensions over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_5_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.038398+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_5

### `cbp_apprehensions_rolling_5_min`

- **Description:** Rolling min of 'cbp_apprehensions' over the trailing 5 day(s), excluding the current day
- **Formula:** `min(cbp_apprehensions[t-5:t-1])`
- **Business meaning:** The recent min level of cbp_apprehensions over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_5_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.042679+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_5

### `cbp_apprehensions_rolling_5_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_apprehensions' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_apprehensions[t-5:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_apprehensions over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_5_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.047943+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_5

### `cbp_apprehensions_rolling_5_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_apprehensions' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_apprehensions[t-5:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_apprehensions over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_5_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.050102+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_5

### `cbp_apprehensions_rolling_5_std`

- **Description:** Rolling std of 'cbp_apprehensions' over the trailing 5 day(s), excluding the current day
- **Formula:** `std(cbp_apprehensions[t-5:t-1])`
- **Business meaning:** The recent std level of cbp_apprehensions over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_5_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.040343+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_5

### `cbp_custody_population_rolling_10_max`

- **Description:** Rolling max of 'cbp_custody_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `max(cbp_custody_population[t-10:t-1])`
- **Business meaning:** The recent max level of cbp_custody_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_10_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.963936+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_10

### `cbp_custody_population_rolling_10_mean`

- **Description:** Rolling mean of 'cbp_custody_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `mean(cbp_custody_population[t-10:t-1])`
- **Business meaning:** The recent mean level of cbp_custody_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_10_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.953834+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_10

### `cbp_custody_population_rolling_10_median`

- **Description:** Rolling median of 'cbp_custody_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `median(cbp_custody_population[t-10:t-1])`
- **Business meaning:** The recent median level of cbp_custody_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_10_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.956610+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_10

### `cbp_custody_population_rolling_10_min`

- **Description:** Rolling min of 'cbp_custody_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `min(cbp_custody_population[t-10:t-1])`
- **Business meaning:** The recent min level of cbp_custody_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_10_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.961561+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_10

### `cbp_custody_population_rolling_10_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_custody_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_custody_population[t-10:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_custody_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_10_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.966402+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_10

### `cbp_custody_population_rolling_10_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_custody_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_custody_population[t-10:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_custody_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_10_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.968866+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_10

### `cbp_custody_population_rolling_10_std`

- **Description:** Rolling std of 'cbp_custody_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `std(cbp_custody_population[t-10:t-1])`
- **Business meaning:** The recent std level of cbp_custody_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_10_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.959159+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_10

### `cbp_custody_population_rolling_20_max`

- **Description:** Rolling max of 'cbp_custody_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `max(cbp_custody_population[t-20:t-1])`
- **Business meaning:** The recent max level of cbp_custody_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_20_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.980545+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_20

### `cbp_custody_population_rolling_20_mean`

- **Description:** Rolling mean of 'cbp_custody_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `mean(cbp_custody_population[t-20:t-1])`
- **Business meaning:** The recent mean level of cbp_custody_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_20_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.970831+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_20

### `cbp_custody_population_rolling_20_median`

- **Description:** Rolling median of 'cbp_custody_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `median(cbp_custody_population[t-20:t-1])`
- **Business meaning:** The recent median level of cbp_custody_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_20_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.973499+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_20

### `cbp_custody_population_rolling_20_min`

- **Description:** Rolling min of 'cbp_custody_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `min(cbp_custody_population[t-20:t-1])`
- **Business meaning:** The recent min level of cbp_custody_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_20_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.978478+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_20

### `cbp_custody_population_rolling_20_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_custody_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_custody_population[t-20:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_custody_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_20_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.982659+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_20

### `cbp_custody_population_rolling_20_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_custody_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_custody_population[t-20:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_custody_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_20_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.984766+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_20

### `cbp_custody_population_rolling_20_std`

- **Description:** Rolling std of 'cbp_custody_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `std(cbp_custody_population[t-20:t-1])`
- **Business meaning:** The recent std level of cbp_custody_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_20_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.975937+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_20

### `cbp_custody_population_rolling_5_max`

- **Description:** Rolling max of 'cbp_custody_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `max(cbp_custody_population[t-5:t-1])`
- **Business meaning:** The recent max level of cbp_custody_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_5_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.944480+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_5

### `cbp_custody_population_rolling_5_mean`

- **Description:** Rolling mean of 'cbp_custody_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `mean(cbp_custody_population[t-5:t-1])`
- **Business meaning:** The recent mean level of cbp_custody_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_5_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.935530+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_5

### `cbp_custody_population_rolling_5_median`

- **Description:** Rolling median of 'cbp_custody_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `median(cbp_custody_population[t-5:t-1])`
- **Business meaning:** The recent median level of cbp_custody_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_5_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.937697+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_5

### `cbp_custody_population_rolling_5_min`

- **Description:** Rolling min of 'cbp_custody_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `min(cbp_custody_population[t-5:t-1])`
- **Business meaning:** The recent min level of cbp_custody_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_5_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.941854+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_5

### `cbp_custody_population_rolling_5_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_custody_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_custody_population[t-5:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_custody_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_5_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.947956+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_5

### `cbp_custody_population_rolling_5_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_custody_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_custody_population[t-5:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_custody_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_5_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.951266+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_5

### `cbp_custody_population_rolling_5_std`

- **Description:** Rolling std of 'cbp_custody_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `std(cbp_custody_population[t-5:t-1])`
- **Business meaning:** The recent std level of cbp_custody_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_5_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.939456+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_5

### `cbp_transfers_rolling_10_max`

- **Description:** Rolling max of 'cbp_transfers' over the trailing 10 day(s), excluding the current day
- **Formula:** `max(cbp_transfers[t-10:t-1])`
- **Business meaning:** The recent max level of cbp_transfers over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_10_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.012548+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_10

### `cbp_transfers_rolling_10_mean`

- **Description:** Rolling mean of 'cbp_transfers' over the trailing 10 day(s), excluding the current day
- **Formula:** `mean(cbp_transfers[t-10:t-1])`
- **Business meaning:** The recent mean level of cbp_transfers over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_10_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.003094+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_10

### `cbp_transfers_rolling_10_median`

- **Description:** Rolling median of 'cbp_transfers' over the trailing 10 day(s), excluding the current day
- **Formula:** `median(cbp_transfers[t-10:t-1])`
- **Business meaning:** The recent median level of cbp_transfers over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_10_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.005726+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_10

### `cbp_transfers_rolling_10_min`

- **Description:** Rolling min of 'cbp_transfers' over the trailing 10 day(s), excluding the current day
- **Formula:** `min(cbp_transfers[t-10:t-1])`
- **Business meaning:** The recent min level of cbp_transfers over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_10_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.009991+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_10

### `cbp_transfers_rolling_10_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_transfers' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_transfers[t-10:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_transfers over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_10_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.015172+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_10

### `cbp_transfers_rolling_10_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_transfers' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_transfers[t-10:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_transfers over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_10_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.017421+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_10

### `cbp_transfers_rolling_10_std`

- **Description:** Rolling std of 'cbp_transfers' over the trailing 10 day(s), excluding the current day
- **Formula:** `std(cbp_transfers[t-10:t-1])`
- **Business meaning:** The recent std level of cbp_transfers over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_10_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.007684+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_10

### `cbp_transfers_rolling_20_max`

- **Description:** Rolling max of 'cbp_transfers' over the trailing 20 day(s), excluding the current day
- **Formula:** `max(cbp_transfers[t-20:t-1])`
- **Business meaning:** The recent max level of cbp_transfers over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_20_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.028322+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_20

### `cbp_transfers_rolling_20_mean`

- **Description:** Rolling mean of 'cbp_transfers' over the trailing 20 day(s), excluding the current day
- **Formula:** `mean(cbp_transfers[t-20:t-1])`
- **Business meaning:** The recent mean level of cbp_transfers over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_20_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.019176+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_20

### `cbp_transfers_rolling_20_median`

- **Description:** Rolling median of 'cbp_transfers' over the trailing 20 day(s), excluding the current day
- **Formula:** `median(cbp_transfers[t-20:t-1])`
- **Business meaning:** The recent median level of cbp_transfers over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_20_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.021843+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_20

### `cbp_transfers_rolling_20_min`

- **Description:** Rolling min of 'cbp_transfers' over the trailing 20 day(s), excluding the current day
- **Formula:** `min(cbp_transfers[t-20:t-1])`
- **Business meaning:** The recent min level of cbp_transfers over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_20_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.025718+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_20

### `cbp_transfers_rolling_20_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_transfers' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_transfers[t-20:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_transfers over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_20_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.030805+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_20

### `cbp_transfers_rolling_20_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_transfers' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_transfers[t-20:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_transfers over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_20_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.033130+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_20

### `cbp_transfers_rolling_20_std`

- **Description:** Rolling std of 'cbp_transfers' over the trailing 20 day(s), excluding the current day
- **Formula:** `std(cbp_transfers[t-20:t-1])`
- **Business meaning:** The recent std level of cbp_transfers over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_20_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.023805+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_20

### `cbp_transfers_rolling_5_max`

- **Description:** Rolling max of 'cbp_transfers' over the trailing 5 day(s), excluding the current day
- **Formula:** `max(cbp_transfers[t-5:t-1])`
- **Business meaning:** The recent max level of cbp_transfers over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_5_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.997428+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_5

### `cbp_transfers_rolling_5_mean`

- **Description:** Rolling mean of 'cbp_transfers' over the trailing 5 day(s), excluding the current day
- **Formula:** `mean(cbp_transfers[t-5:t-1])`
- **Business meaning:** The recent mean level of cbp_transfers over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_5_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.987162+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_5

### `cbp_transfers_rolling_5_median`

- **Description:** Rolling median of 'cbp_transfers' over the trailing 5 day(s), excluding the current day
- **Formula:** `median(cbp_transfers[t-5:t-1])`
- **Business meaning:** The recent median level of cbp_transfers over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_5_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.989865+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_5

### `cbp_transfers_rolling_5_min`

- **Description:** Rolling min of 'cbp_transfers' over the trailing 5 day(s), excluding the current day
- **Formula:** `min(cbp_transfers[t-5:t-1])`
- **Business meaning:** The recent min level of cbp_transfers over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_5_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.995310+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_5

### `cbp_transfers_rolling_5_q25`

- **Description:** Rolling quantile_0.25 of 'cbp_transfers' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.25(cbp_transfers[t-5:t-1])`
- **Business meaning:** The recent quantile_0.25 level of cbp_transfers over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_5_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.999352+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_5

### `cbp_transfers_rolling_5_q75`

- **Description:** Rolling quantile_0.75 of 'cbp_transfers' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.75(cbp_transfers[t-5:t-1])`
- **Business meaning:** The recent quantile_0.75 level of cbp_transfers over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_5_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.001237+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_5

### `cbp_transfers_rolling_5_std`

- **Description:** Rolling std of 'cbp_transfers' over the trailing 5 day(s), excluding the current day
- **Formula:** `std(cbp_transfers[t-5:t-1])`
- **Business meaning:** The recent std level of cbp_transfers over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_5_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.992339+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_5

### `hhs_care_population_rolling_10_max`

- **Description:** Rolling max of 'hhs_care_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `max(hhs_care_population[t-10:t-1])`
- **Business meaning:** The recent max level of hhs_care_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_10_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.861864+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_10

### `hhs_care_population_rolling_10_mean`

- **Description:** Rolling mean of 'hhs_care_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `mean(hhs_care_population[t-10:t-1])`
- **Business meaning:** The recent mean level of hhs_care_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_10_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.854147+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_10

### `hhs_care_population_rolling_10_median`

- **Description:** Rolling median of 'hhs_care_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `median(hhs_care_population[t-10:t-1])`
- **Business meaning:** The recent median level of hhs_care_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_10_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.856143+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_10

### `hhs_care_population_rolling_10_min`

- **Description:** Rolling min of 'hhs_care_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `min(hhs_care_population[t-10:t-1])`
- **Business meaning:** The recent min level of hhs_care_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_10_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.860012+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_10

### `hhs_care_population_rolling_10_q25`

- **Description:** Rolling quantile_0.25 of 'hhs_care_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.25(hhs_care_population[t-10:t-1])`
- **Business meaning:** The recent quantile_0.25 level of hhs_care_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_10_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.864585+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_10

### `hhs_care_population_rolling_10_q75`

- **Description:** Rolling quantile_0.75 of 'hhs_care_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.75(hhs_care_population[t-10:t-1])`
- **Business meaning:** The recent quantile_0.75 level of hhs_care_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_10_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.867320+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_10

### `hhs_care_population_rolling_10_std`

- **Description:** Rolling std of 'hhs_care_population' over the trailing 10 day(s), excluding the current day
- **Formula:** `std(hhs_care_population[t-10:t-1])`
- **Business meaning:** The recent std level of hhs_care_population over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_10_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.858282+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_10

### `hhs_care_population_rolling_20_max`

- **Description:** Rolling max of 'hhs_care_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `max(hhs_care_population[t-20:t-1])`
- **Business meaning:** The recent max level of hhs_care_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_20_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.876681+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_20

### `hhs_care_population_rolling_20_mean`

- **Description:** Rolling mean of 'hhs_care_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `mean(hhs_care_population[t-20:t-1])`
- **Business meaning:** The recent mean level of hhs_care_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_20_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.869008+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_20

### `hhs_care_population_rolling_20_median`

- **Description:** Rolling median of 'hhs_care_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `median(hhs_care_population[t-20:t-1])`
- **Business meaning:** The recent median level of hhs_care_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_20_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.871040+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_20

### `hhs_care_population_rolling_20_min`

- **Description:** Rolling min of 'hhs_care_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `min(hhs_care_population[t-20:t-1])`
- **Business meaning:** The recent min level of hhs_care_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_20_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.875028+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_20

### `hhs_care_population_rolling_20_q25`

- **Description:** Rolling quantile_0.25 of 'hhs_care_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.25(hhs_care_population[t-20:t-1])`
- **Business meaning:** The recent quantile_0.25 level of hhs_care_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_20_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.879358+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_20

### `hhs_care_population_rolling_20_q75`

- **Description:** Rolling quantile_0.75 of 'hhs_care_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.75(hhs_care_population[t-20:t-1])`
- **Business meaning:** The recent quantile_0.75 level of hhs_care_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_20_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.883744+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_20

### `hhs_care_population_rolling_20_std`

- **Description:** Rolling std of 'hhs_care_population' over the trailing 20 day(s), excluding the current day
- **Formula:** `std(hhs_care_population[t-20:t-1])`
- **Business meaning:** The recent std level of hhs_care_population over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_20_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.872669+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_20

### `hhs_care_population_rolling_5_max`

- **Description:** Rolling max of 'hhs_care_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `max(hhs_care_population[t-5:t-1])`
- **Business meaning:** The recent max level of hhs_care_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_5_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.848910+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_5

### `hhs_care_population_rolling_5_mean`

- **Description:** Rolling mean of 'hhs_care_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `mean(hhs_care_population[t-5:t-1])`
- **Business meaning:** The recent mean level of hhs_care_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_5_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.840635+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_5

### `hhs_care_population_rolling_5_median`

- **Description:** Rolling median of 'hhs_care_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `median(hhs_care_population[t-5:t-1])`
- **Business meaning:** The recent median level of hhs_care_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_5_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.842963+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_5

### `hhs_care_population_rolling_5_min`

- **Description:** Rolling min of 'hhs_care_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `min(hhs_care_population[t-5:t-1])`
- **Business meaning:** The recent min level of hhs_care_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_5_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.847417+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_5

### `hhs_care_population_rolling_5_q25`

- **Description:** Rolling quantile_0.25 of 'hhs_care_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.25(hhs_care_population[t-5:t-1])`
- **Business meaning:** The recent quantile_0.25 level of hhs_care_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_5_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.850800+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_5

### `hhs_care_population_rolling_5_q75`

- **Description:** Rolling quantile_0.75 of 'hhs_care_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.75(hhs_care_population[t-5:t-1])`
- **Business meaning:** The recent quantile_0.75 level of hhs_care_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_5_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.852679+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_5

### `hhs_care_population_rolling_5_std`

- **Description:** Rolling std of 'hhs_care_population' over the trailing 5 day(s), excluding the current day
- **Formula:** `std(hhs_care_population[t-5:t-1])`
- **Business meaning:** The recent std level of hhs_care_population over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_5_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.845597+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_5

### `hhs_discharges_rolling_10_max`

- **Description:** Rolling max of 'hhs_discharges' over the trailing 10 day(s), excluding the current day
- **Formula:** `max(hhs_discharges[t-10:t-1])`
- **Business meaning:** The recent max level of hhs_discharges over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_10_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.909853+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_10

### `hhs_discharges_rolling_10_mean`

- **Description:** Rolling mean of 'hhs_discharges' over the trailing 10 day(s), excluding the current day
- **Formula:** `mean(hhs_discharges[t-10:t-1])`
- **Business meaning:** The recent mean level of hhs_discharges over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_10_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.901906+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_10

### `hhs_discharges_rolling_10_median`

- **Description:** Rolling median of 'hhs_discharges' over the trailing 10 day(s), excluding the current day
- **Formula:** `median(hhs_discharges[t-10:t-1])`
- **Business meaning:** The recent median level of hhs_discharges over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_10_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.904101+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_10

### `hhs_discharges_rolling_10_min`

- **Description:** Rolling min of 'hhs_discharges' over the trailing 10 day(s), excluding the current day
- **Formula:** `min(hhs_discharges[t-10:t-1])`
- **Business meaning:** The recent min level of hhs_discharges over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_10_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.907906+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_10

### `hhs_discharges_rolling_10_q25`

- **Description:** Rolling quantile_0.25 of 'hhs_discharges' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.25(hhs_discharges[t-10:t-1])`
- **Business meaning:** The recent quantile_0.25 level of hhs_discharges over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_10_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.912084+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_10

### `hhs_discharges_rolling_10_q75`

- **Description:** Rolling quantile_0.75 of 'hhs_discharges' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.75(hhs_discharges[t-10:t-1])`
- **Business meaning:** The recent quantile_0.75 level of hhs_discharges over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_10_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.915867+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_10

### `hhs_discharges_rolling_10_std`

- **Description:** Rolling std of 'hhs_discharges' over the trailing 10 day(s), excluding the current day
- **Formula:** `std(hhs_discharges[t-10:t-1])`
- **Business meaning:** The recent std level of hhs_discharges over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_10_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.906037+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_10

### `hhs_discharges_rolling_20_max`

- **Description:** Rolling max of 'hhs_discharges' over the trailing 20 day(s), excluding the current day
- **Formula:** `max(hhs_discharges[t-20:t-1])`
- **Business meaning:** The recent max level of hhs_discharges over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_20_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.925683+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_20

### `hhs_discharges_rolling_20_mean`

- **Description:** Rolling mean of 'hhs_discharges' over the trailing 20 day(s), excluding the current day
- **Formula:** `mean(hhs_discharges[t-20:t-1])`
- **Business meaning:** The recent mean level of hhs_discharges over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_20_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.918142+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_20

### `hhs_discharges_rolling_20_median`

- **Description:** Rolling median of 'hhs_discharges' over the trailing 20 day(s), excluding the current day
- **Formula:** `median(hhs_discharges[t-20:t-1])`
- **Business meaning:** The recent median level of hhs_discharges over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_20_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.920382+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_20

### `hhs_discharges_rolling_20_min`

- **Description:** Rolling min of 'hhs_discharges' over the trailing 20 day(s), excluding the current day
- **Formula:** `min(hhs_discharges[t-20:t-1])`
- **Business meaning:** The recent min level of hhs_discharges over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_20_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.923645+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_20

### `hhs_discharges_rolling_20_q25`

- **Description:** Rolling quantile_0.25 of 'hhs_discharges' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.25(hhs_discharges[t-20:t-1])`
- **Business meaning:** The recent quantile_0.25 level of hhs_discharges over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_20_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.928562+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_20

### `hhs_discharges_rolling_20_q75`

- **Description:** Rolling quantile_0.75 of 'hhs_discharges' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.75(hhs_discharges[t-20:t-1])`
- **Business meaning:** The recent quantile_0.75 level of hhs_discharges over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_20_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.932211+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_20

### `hhs_discharges_rolling_20_std`

- **Description:** Rolling std of 'hhs_discharges' over the trailing 20 day(s), excluding the current day
- **Formula:** `std(hhs_discharges[t-20:t-1])`
- **Business meaning:** The recent std level of hhs_discharges over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_20_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.921983+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_20

### `hhs_discharges_rolling_5_max`

- **Description:** Rolling max of 'hhs_discharges' over the trailing 5 day(s), excluding the current day
- **Formula:** `max(hhs_discharges[t-5:t-1])`
- **Business meaning:** The recent max level of hhs_discharges over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_5_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.894288+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_5

### `hhs_discharges_rolling_5_mean`

- **Description:** Rolling mean of 'hhs_discharges' over the trailing 5 day(s), excluding the current day
- **Formula:** `mean(hhs_discharges[t-5:t-1])`
- **Business meaning:** The recent mean level of hhs_discharges over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_5_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.886365+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_5

### `hhs_discharges_rolling_5_median`

- **Description:** Rolling median of 'hhs_discharges' over the trailing 5 day(s), excluding the current day
- **Formula:** `median(hhs_discharges[t-5:t-1])`
- **Business meaning:** The recent median level of hhs_discharges over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_5_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.888352+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_5

### `hhs_discharges_rolling_5_min`

- **Description:** Rolling min of 'hhs_discharges' over the trailing 5 day(s), excluding the current day
- **Formula:** `min(hhs_discharges[t-5:t-1])`
- **Business meaning:** The recent min level of hhs_discharges over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_5_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.892245+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_5

### `hhs_discharges_rolling_5_q25`

- **Description:** Rolling quantile_0.25 of 'hhs_discharges' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.25(hhs_discharges[t-5:t-1])`
- **Business meaning:** The recent quantile_0.25 level of hhs_discharges over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_5_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.896640+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_5

### `hhs_discharges_rolling_5_q75`

- **Description:** Rolling quantile_0.75 of 'hhs_discharges' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.75(hhs_discharges[t-5:t-1])`
- **Business meaning:** The recent quantile_0.75 level of hhs_discharges over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_5_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.899864+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_5

### `hhs_discharges_rolling_5_std`

- **Description:** Rolling std of 'hhs_discharges' over the trailing 5 day(s), excluding the current day
- **Formula:** `std(hhs_discharges[t-5:t-1])`
- **Business meaning:** The recent std level of hhs_discharges over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_5_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:12.890182+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_5

### `transfer_discharge_imbalance_proxy_rolling_10_max`

- **Description:** Rolling max of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s), excluding the current day
- **Formula:** `max(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** The recent max level of transfer_discharge_imbalance_proxy over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_10_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.115259+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_10

### `transfer_discharge_imbalance_proxy_rolling_10_mean`

- **Description:** Rolling mean of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s), excluding the current day
- **Formula:** `mean(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** The recent mean level of transfer_discharge_imbalance_proxy over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_10_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.105515+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_10

### `transfer_discharge_imbalance_proxy_rolling_10_median`

- **Description:** Rolling median of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s), excluding the current day
- **Formula:** `median(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** The recent median level of transfer_discharge_imbalance_proxy over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_10_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.108116+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_10

### `transfer_discharge_imbalance_proxy_rolling_10_min`

- **Description:** Rolling min of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s), excluding the current day
- **Formula:** `min(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** The recent min level of transfer_discharge_imbalance_proxy over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_10_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.113333+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_10

### `transfer_discharge_imbalance_proxy_rolling_10_q25`

- **Description:** Rolling quantile_0.25 of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.25(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** The recent quantile_0.25 level of transfer_discharge_imbalance_proxy over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_10_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.117516+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_10

### `transfer_discharge_imbalance_proxy_rolling_10_q75`

- **Description:** Rolling quantile_0.75 of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s), excluding the current day
- **Formula:** `quantile_0.75(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** The recent quantile_0.75 level of transfer_discharge_imbalance_proxy over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_10_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.120298+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_10

### `transfer_discharge_imbalance_proxy_rolling_10_std`

- **Description:** Rolling std of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s), excluding the current day
- **Formula:** `std(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** The recent std level of transfer_discharge_imbalance_proxy over the last 10 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_10_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.110965+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_10

### `transfer_discharge_imbalance_proxy_rolling_20_max`

- **Description:** Rolling max of 'transfer_discharge_imbalance_proxy' over the trailing 20 day(s), excluding the current day
- **Formula:** `max(transfer_discharge_imbalance_proxy[t-20:t-1])`
- **Business meaning:** The recent max level of transfer_discharge_imbalance_proxy over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_20_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.132449+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, max, time_series, window_20

### `transfer_discharge_imbalance_proxy_rolling_20_mean`

- **Description:** Rolling mean of 'transfer_discharge_imbalance_proxy' over the trailing 20 day(s), excluding the current day
- **Formula:** `mean(transfer_discharge_imbalance_proxy[t-20:t-1])`
- **Business meaning:** The recent mean level of transfer_discharge_imbalance_proxy over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_20_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.122220+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, mean, time_series, window_20

### `transfer_discharge_imbalance_proxy_rolling_20_median`

- **Description:** Rolling median of 'transfer_discharge_imbalance_proxy' over the trailing 20 day(s), excluding the current day
- **Formula:** `median(transfer_discharge_imbalance_proxy[t-20:t-1])`
- **Business meaning:** The recent median level of transfer_discharge_imbalance_proxy over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_20_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.124724+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, median, time_series, window_20

### `transfer_discharge_imbalance_proxy_rolling_20_min`

- **Description:** Rolling min of 'transfer_discharge_imbalance_proxy' over the trailing 20 day(s), excluding the current day
- **Formula:** `min(transfer_discharge_imbalance_proxy[t-20:t-1])`
- **Business meaning:** The recent min level of transfer_discharge_imbalance_proxy over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_20_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.130260+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, min, time_series, window_20

### `transfer_discharge_imbalance_proxy_rolling_20_q25`

- **Description:** Rolling quantile_0.25 of 'transfer_discharge_imbalance_proxy' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.25(transfer_discharge_imbalance_proxy[t-20:t-1])`
- **Business meaning:** The recent quantile_0.25 level of transfer_discharge_imbalance_proxy over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_20_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.135396+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.25, time_series, window_20

### `transfer_discharge_imbalance_proxy_rolling_20_q75`

- **Description:** Rolling quantile_0.75 of 'transfer_discharge_imbalance_proxy' over the trailing 20 day(s), excluding the current day
- **Formula:** `quantile_0.75(transfer_discharge_imbalance_proxy[t-20:t-1])`
- **Business meaning:** The recent quantile_0.75 level of transfer_discharge_imbalance_proxy over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_20_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.138028+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, quantile_0.75, time_series, window_20

### `transfer_discharge_imbalance_proxy_rolling_20_std`

- **Description:** Rolling std of 'transfer_discharge_imbalance_proxy' over the trailing 20 day(s), excluding the current day
- **Formula:** `std(transfer_discharge_imbalance_proxy[t-20:t-1])`
- **Business meaning:** The recent std level of transfer_discharge_imbalance_proxy over the last 20 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_20_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.127572+00:00
- **Forecast horizon relevance:** 14_day, 30_day, 90_day
- **Tags:** rolling, std, time_series, window_20

### `transfer_discharge_imbalance_proxy_rolling_5_max`

- **Description:** Rolling max of 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s), excluding the current day
- **Formula:** `max(transfer_discharge_imbalance_proxy[t-5:t-1])`
- **Business meaning:** The recent max level of transfer_discharge_imbalance_proxy over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_5_max`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.098625+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, max, time_series, window_5

### `transfer_discharge_imbalance_proxy_rolling_5_mean`

- **Description:** Rolling mean of 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s), excluding the current day
- **Formula:** `mean(transfer_discharge_imbalance_proxy[t-5:t-1])`
- **Business meaning:** The recent mean level of transfer_discharge_imbalance_proxy over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_5_mean`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.088306+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, mean, time_series, window_5

### `transfer_discharge_imbalance_proxy_rolling_5_median`

- **Description:** Rolling median of 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s), excluding the current day
- **Formula:** `median(transfer_discharge_imbalance_proxy[t-5:t-1])`
- **Business meaning:** The recent median level of transfer_discharge_imbalance_proxy over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_5_median`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.090617+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, median, time_series, window_5

### `transfer_discharge_imbalance_proxy_rolling_5_min`

- **Description:** Rolling min of 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s), excluding the current day
- **Formula:** `min(transfer_discharge_imbalance_proxy[t-5:t-1])`
- **Business meaning:** The recent min level of transfer_discharge_imbalance_proxy over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_5_min`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.096586+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, min, time_series, window_5

### `transfer_discharge_imbalance_proxy_rolling_5_q25`

- **Description:** Rolling quantile_0.25 of 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.25(transfer_discharge_imbalance_proxy[t-5:t-1])`
- **Business meaning:** The recent quantile_0.25 level of transfer_discharge_imbalance_proxy over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_5_q25`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.100830+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.25, time_series, window_5

### `transfer_discharge_imbalance_proxy_rolling_5_q75`

- **Description:** Rolling quantile_0.75 of 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s), excluding the current day
- **Formula:** `quantile_0.75(transfer_discharge_imbalance_proxy[t-5:t-1])`
- **Business meaning:** The recent quantile_0.75 level of transfer_discharge_imbalance_proxy over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_5_q75`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.103560+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, quantile_0.75, time_series, window_5

### `transfer_discharge_imbalance_proxy_rolling_5_std`

- **Description:** Rolling std of 'transfer_discharge_imbalance_proxy' over the trailing 5 day(s), excluding the current day
- **Formula:** `std(transfer_discharge_imbalance_proxy[t-5:t-1])`
- **Business meaning:** The recent std level of transfer_discharge_imbalance_proxy over the last 5 days — smooths daily noise to reveal the underlying trend/spread
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_5_std`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.093080+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** rolling, std, time_series, window_5

## Rolling Zscore (6)

### `cbp_apprehensions_rolling_zscore_10`

- **Description:** Standardized deviation of the most recent value of 'cbp_apprehensions' from its own trailing 10-day distribution
- **Formula:** `(cbp_apprehensions[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_rolling_zscore_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.385486+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `cbp_custody_population_rolling_zscore_10`

- **Description:** Standardized deviation of the most recent value of 'cbp_custody_population' from its own trailing 10-day distribution
- **Formula:** `(cbp_custody_population[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_rolling_zscore_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.932882+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `cbp_transfers_rolling_zscore_10`

- **Description:** Standardized deviation of the most recent value of 'cbp_transfers' from its own trailing 10-day distribution
- **Formula:** `(cbp_transfers[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_rolling_zscore_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.155988+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `hhs_care_population_rolling_zscore_10`

- **Description:** Standardized deviation of the most recent value of 'hhs_care_population' from its own trailing 10-day distribution
- **Formula:** `(hhs_care_population[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_rolling_zscore_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.440734+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `hhs_discharges_rolling_zscore_10`

- **Description:** Standardized deviation of the most recent value of 'hhs_discharges' from its own trailing 10-day distribution
- **Formula:** `(hhs_discharges[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_rolling_zscore_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.720302+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

### `transfer_discharge_imbalance_proxy_rolling_zscore_10`

- **Description:** Standardized deviation of the most recent value of 'transfer_discharge_imbalance_proxy' from its own trailing 10-day distribution
- **Formula:** `(transfer_discharge_imbalance_proxy[t-1] - rolling_mean) / rolling_std`
- **Business meaning:** How unusual yesterday's value was relative to its own recent history — a self-relative anomaly signal
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_rolling_zscore_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.600472+00:00
- **Forecast horizon relevance:** 7_day
- **Tags:** zscore, anomaly, time_series

## Trend (6)

### `cbp_apprehensions_trend_slope_10`

- **Description:** Slope of a linear fit to 'cbp_apprehensions' over the trailing 10 day(s)
- **Formula:** `OLS_slope(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_trend_slope_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.367147+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `cbp_custody_population_trend_slope_10`

- **Description:** Slope of a linear fit to 'cbp_custody_population' over the trailing 10 day(s)
- **Formula:** `OLS_slope(cbp_custody_population[t-10:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_trend_slope_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.916677+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `cbp_transfers_trend_slope_10`

- **Description:** Slope of a linear fit to 'cbp_transfers' over the trailing 10 day(s)
- **Formula:** `OLS_slope(cbp_transfers[t-10:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_trend_slope_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.137770+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `hhs_care_population_trend_slope_10`

- **Description:** Slope of a linear fit to 'hhs_care_population' over the trailing 10 day(s)
- **Formula:** `OLS_slope(hhs_care_population[t-10:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_trend_slope_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.417641+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `hhs_discharges_trend_slope_10`

- **Description:** Slope of a linear fit to 'hhs_discharges' over the trailing 10 day(s)
- **Formula:** `OLS_slope(hhs_discharges[t-10:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_trend_slope_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.701743+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

### `transfer_discharge_imbalance_proxy_trend_slope_10`

- **Description:** Slope of a linear fit to 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s)
- **Formula:** `OLS_slope(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** Current directional momentum: positive means rising, negative means falling, magnitude is the rate
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_trend_slope_10`
- **Expected range:** unbounded
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.581277+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** trend, momentum_direction, time_series

## Volatility (6)

### `cbp_apprehensions_volatility_10`

- **Description:** Coefficient of variation of 'cbp_apprehensions' over the trailing 10 day(s)
- **Formula:** `std(cbp_apprehensions[t-10:t-1]) / mean(cbp_apprehensions[t-10:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** cbp_apprehensions
- **Input columns:** cbp_apprehensions
- **Output column:** `cbp_apprehensions_volatility_10`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.376695+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `cbp_custody_population_volatility_10`

- **Description:** Coefficient of variation of 'cbp_custody_population' over the trailing 10 day(s)
- **Formula:** `std(cbp_custody_population[t-10:t-1]) / mean(cbp_custody_population[t-10:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** cbp_custody_population
- **Input columns:** cbp_custody_population
- **Output column:** `cbp_custody_population_volatility_10`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.924409+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `cbp_transfers_volatility_10`

- **Description:** Coefficient of variation of 'cbp_transfers' over the trailing 10 day(s)
- **Formula:** `std(cbp_transfers[t-10:t-1]) / mean(cbp_transfers[t-10:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** cbp_transfers
- **Input columns:** cbp_transfers
- **Output column:** `cbp_transfers_volatility_10`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.147988+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `hhs_care_population_volatility_10`

- **Description:** Coefficient of variation of 'hhs_care_population' over the trailing 10 day(s)
- **Formula:** `std(hhs_care_population[t-10:t-1]) / mean(hhs_care_population[t-10:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** hhs_care_population
- **Input columns:** hhs_care_population
- **Output column:** `hhs_care_population_volatility_10`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.430573+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `hhs_discharges_volatility_10`

- **Description:** Coefficient of variation of 'hhs_discharges' over the trailing 10 day(s)
- **Formula:** `std(hhs_discharges[t-10:t-1]) / mean(hhs_discharges[t-10:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** hhs_discharges
- **Input columns:** hhs_discharges
- **Output column:** `hhs_discharges_volatility_10`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:13.711642+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series

### `transfer_discharge_imbalance_proxy_volatility_10`

- **Description:** Coefficient of variation of 'transfer_discharge_imbalance_proxy' over the trailing 10 day(s)
- **Formula:** `std(transfer_discharge_imbalance_proxy[t-10:t-1]) / mean(transfer_discharge_imbalance_proxy[t-10:t-1])`
- **Business meaning:** How erratic recent demand has been, independent of its level — high volatility is operationally harder to staff for even at the same average load
- **Data type:** float
- **Dependencies:** transfer_discharge_imbalance_proxy
- **Input columns:** transfer_discharge_imbalance_proxy
- **Output column:** `transfer_discharge_imbalance_proxy_volatility_10`
- **Expected range:** (0.0, None)
- **Version:** 1.0.0
- **Author:** HealthTwin AI Feature Engineering Platform
- **Created:** 2026-12-04T09:51:14.590510+00:00
- **Forecast horizon relevance:** 7_day, 14_day, 30_day
- **Tags:** volatility, risk, time_series
