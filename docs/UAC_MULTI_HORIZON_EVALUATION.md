# UAC Multi-Horizon Evaluation (`obs 1,2,3,6` vs `cal 7d,14d,30d`)

## 1. Error Scaling Across Horizons
As forecast horizon lengthens from `1` observation (~`1.5` calendar days mean) up to `30` calendar days (~`20–23` observations), absolute errors expand systematically while maintaining well-behaved relative WAPE:
- **`hhs_care_population` (Champion `sarima` across all horizons):**
  - `obs_1`: `MAE=31.57`, `WAPE=0.68%` (`lockedMAE=18.00`)
  - `obs_2`: `MAE=44.36`, `WAPE=0.96%` (`lockedMAE=12.69`)
  - `obs_3`: `MAE=59.68`, `WAPE=1.30%` (`lockedMAE=9.22`)
  - `obs_6`: `MAE=109.08`, `WAPE=2.38%` (`lockedMAE=33.78`)
  - `cal_7d`: `MAE=80.28`, `WAPE=1.76%` (`lockedMAE=19.33`)
  - `cal_14d`: `MAE=151.42`, `WAPE=3.33%` (`lockedMAE=55.01`)
  - `cal_30d`: `MAE=372.66`, `WAPE=8.00%` (`lockedMAE=108.19`)
- Notice why `cal_7d` (`MAE=80.28`, mostly `4–5` obs steps) sits cleanly between `obs_3` (`59.68`) and `obs_6` (`109.08`)! This empirical consistency validates the Sun–Thu deterministic step mapping (`count_scheduled_reporting_steps`).

## 2. Locked Final Holdout Period Performance (`origins >= 500`, 2025 Regime)
Across all `35` target-horizon champions, locked `2025` MAE is lower than pooled full walk-forward MAE (`hhs_care_population cal_30d`: `108.19` locked vs `372.66` full WF; `hhs_discharges cal_7d`: `2.73` locked vs `18.00` full WF) because absolute volume & day-to-day variance decreased substantially in `2025` (`~2,484` care load) compared to turbulent `2023–2024` swings (`~6,000–11,500`).

## 3. Schedule Slip Limitation on Calendar Horizons
- **`cal_7d` & `cal_14d`:** `94.1%` and `93.8%` of historical origins align directly on an observed date (`0` slip days), making `7d`/`14d` calendar evaluation directly reliable.
- **`cal_30d`:** Exact date alignment drops to `57.4%`; `42.2%` resolve `1–4` calendar days later (Sun/Mon resumption). Users must read `expected_observation_timestamp` (`+31/+32d`) returned alongside `target_timestamp` (`+30d`).
