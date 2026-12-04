# HealthTwin AI — Observation-Step (`s=5`) Seasonal Alignment Audit (Phase 0.4)

## 1. Purpose of Audit

Because the official U.S. HHS UAC operational series reports on an irregular **~5-day Sun–Thu cadence** (`720` populated observations across `1,042` calendar days, zero artificial imputation per Phase 0.2 cadence policy), Phase 0.3 `SARIMA(s=5)` and `seasonal_naive(lag=5)` operate on **5-observation steps (`t - 5`)**, NOT guaranteed 7-calendar-day steps. Phase 0.4 quantifies this exact divergence across all **`715`** valid `t - 5` observation pairs (`reports/uac_explainability/uac_regime_analysis.json -> seasonal_obs5_alignment_audit`).

---

## 2. Empirical Alignment Results

| Metric | Observed Value | Interpretation |
| :--- | :---: | :--- |
| **Total Valid `(t, t-5)` Pairs** | **715** | First 5 observations form lag warmup. |
| **Exact Same Calendar Weekday Matches** | **539 / 715 (`75.38%`)** | Remaining **176 pairs (`24.62%`)** cross skipped weekdays or federal holidays and align to a different calendar weekday. |
| **Exact 7-Calendar-Day Span (`dt[t] - dt[t-5] == 7d`)** | **535 / 715 (`74.83%`)** | Almost 1 in 4 seasonal lags spans either `< 7` or `> 7` calendar days. |
| **Calendar Span Range (`min` to `max`)** | **`5` to `17` days** | Median `7.0d`, mean `7.420d` (holiday/break weeks stretch `t-5` up to 17 calendar days!). |

### Yearly Consistency (`2023` – `2025`)

| Year | Valid Pairs | Same-Weekday Match Rate | Exact 7-Day Span Rate | Mean Calendar Span | Max Span |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `2023` | 225 | `72.44%` | `72.44%` | `7.516 d` | `17 d` |
| `2024` | 251 | `76.49%` | `76.49%` | `7.319 d` | `12 d` |
| `2025` | 239 | `76.99%` | `75.31%` | `7.439 d` | `14 d` |

---

## 3. Operational & Modeling Governance

1. **No Retroactive Alteration of Phase 0.3 Champions:** Persisted `SARIMA(s=5)` and `seasonal_naive` artifacts remain valid 5-observation operational cycles and are NOT retrained in Phase 0.4.
2. **Mandatory ExplainX Disclosure:** Every `sarima` explanation served via ExplainX explicitly includes the `seasonal_period=5` observation-step disclosure in its `limitations` payload.
3. **Future Retraining Recommendation (Phase 0.5+):** Future model iterations may benchmark calendar-weekday matching, elapsed-day (`dt_gap`) exogenous regressors, and Fourier weekly harmonics inside `SARIMAX`.

**Figure:** `reports/uac_explainability/figures/fig13_obs5_seasonal_alignment_audit.png`.
