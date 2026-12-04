# HealthTwin AI — Phase 5: ExplainX AI (Explainable AI & Model Intelligence Platform)

Makes every forecasting decision transparent, auditable, and
deployment-ready. Consumes Phase 4's champion/challenger results and
Phase 2's Feature Store directly — no re-training, no re-benchmarking.

## The Central Design Decision

**Phase 4's actual champion model is `seasonal_naive`** — a baseline that
uses no engineered features at all. Every SHAP-based module in this
phase fundamentally requires a feature-based model to explain, so faking
a SHAP explanation for a model with no features would misrepresent what
it does.

**The honest resolution:**
1. The champion is explained **natively** — its entire logic is "repeat
   the value from exactly one week ago," already a complete, exact,
   zero-ambiguity explanation. No SHAP needed or appropriate.
2. The full SHAP-based suite (global/local/interaction/sensitivity/
   counterfactual) runs against **`xgboost`**, the best feature-based
   challenger from Phase 4 (lowest MAE among challengers with
   engineered features) — labeled explicitly throughout the report as
   challenger-model explainability, never presented as the champion's
   own behavior.
3. Drift, Trust, and Responsible AI checks run against whichever model
   was actually explained via SHAP, stated plainly in the report.

This tension — the most operationally trustworthy model being the least
explainable via modern feature-attribution tooling, precisely because
its simplicity is what makes it robust — is itself a Responsible AI
finding worth surfacing, not an implementation detail to hide.

## Platform Flow

```
Phase 4 champion/challengers + Phase 2 feature store + Phase 3 diagnostics
        │
        ▼
Explainability target selection (champion if feature-based, else best challenger)
        │
        ▼
Global Explainability + Feature Interaction Lab (SHAP, permutation, gain, bootstrap ranking stability)
        │
        ▼
Local Explainability (force/waterfall/decision, additive-consistency checked)
        │
        ▼
Sensitivity Lab + Counterfactual Engine (bounded to historically observed feature ranges)
        │
        ▼
Drift & Stability Lab (PSI-based feature/prediction drift, importance drift, concept drift indicator)
        │
        ▼
Trust Engine + Responsible AI Checks
        │
        ▼
Visualization Studio → Explainability Report → Monitoring Snapshot (versioned, for future comparison)
```

## Actual Results (this run)

- **Trust Score: 80.6/100 (High confidence)** for `xgboost`
- Top drivers: `day_of_week`, `occupancy_rate_lag_1`, `occupancy_rate_rolling_14_max`, `occupancy_rate_rolling_30_mean`, `day_of_year_sin`
- Ranking stability: **0.997** — extremely stable across bootstrap resamples
- No feature dominance flagged (top feature `day_of_week` at 38.8% of total importance, below the 50% threshold)
- Prediction drift: **significant** (early vs. late history) — flagged for review, not hidden
- Importance drift correlation: 0.948 — which features matter has stayed consistent even though the output distribution has shifted

## Module Map

| Module | Path |
|---|---|
| 1. Global Explainability | `global_explainability/global_explainer.py` |
| 2. Local Explainability | `local/local_explainer.py` |
| 3. Feature Interaction Lab | `global_explainability/interaction_lab.py` (grouped with Module 1 — see file docstring) |
| 4. Sensitivity Lab | `sensitivity/sensitivity_lab.py` |
| 5. Counterfactual Engine | `counterfactual/counterfactual_engine.py` |
| 6. Drift & Stability Lab | `drift/drift_lab.py` |
| 7. Trust Engine | `trust_engine/trust_engine.py` |
| 8. Responsible AI Checks | `trust_engine/responsible_ai_checks.py` |
| 9. Visualization Studio | `visualization/explainability_visualization.py` |
| 10. Explainability Report | `reporting/explainability_report.py` |
| Feature Importance (shared) | `feature_importance/importance_calculators.py` |
| Monitoring Snapshots | `monitoring/monitoring_snapshot.py` |
| Orchestrator | `pipelines/explainability_pipeline.py` |

**Naming note:** the brief's requested folder name `global/` is a
reserved Python keyword and cannot appear in an import statement
(`import x.global.y` is a `SyntaxError`) — this is renamed to
`global_explainability/` throughout, a necessary engineering
accommodation, stated here rather than silently done.

## Bugs Encountered and Resolved During Validation

1. **`_fit_target_model` returned a tuple instead of the fitted estimator** (`model.fitted_estimator, model` instead of just `model.fitted_estimator`), which crashed SHAP's `TreeExplainer` with `InvalidModelError: Model type not yet supported: <class 'tuple'>`. Fixed by returning only the estimator.
2. **Real root-cause bug in the Interaction Lab**: `shap_interaction_values` was called on a *pre-sliced* subset of top-K feature columns. This is invalid — a fitted tree booster's internal shape expectations are fixed at training time to the full feature set, so passing a column subset caused an XGBoost native shape-check failure, and the same bug caused a **hard segmentation fault** (not a catchable Python exception) when attempted with LightGBM as a first workaround. The actual fix: compute `shap_interaction_values` on the **full training feature set** (row-capped for runtime, not column-capped), then index into the resulting full interaction tensor for the top-K feature pairs afterward. This is now covered by a regression test (`test_interaction_lab_uses_full_feature_set_not_subset`) so it can't silently regress.

The first attempted fix (falling back to LightGBM) is still in the code as defense-in-depth for a genuinely different failure mode, but the actual root cause required fixing the column-subsetting logic itself, not swapping models — worth noting as an example of a first fix being a reasonable-looking workaround that turned out to be masking the real bug.

## Configuration Guide

All settings live in `configs/explainability_config.yaml`: paths (processed data, feature store, Phase 3/4 diagnostics, output dirs), global_explainability (bootstrap sample count/fraction, top-K features), interaction (top-K for interactions, row cap), sensitivity (perturbation fractions), counterfactual (target relative changes, max features to change), drift (window split, PSI thresholds), trust (five dimension weights, minimum acceptable score).

## Running Tests

```bash
export PYTHONPATH=.
python -m pytest tests/explainability/
```

22 unit tests cover: permutation/gain importance correctness (including the "no gain importance for non-tree models" case), ranking stability at both perfect agreement and perfect disagreement, global explainer's rejection of unsupported model types, **the interaction-lab regression test that pins the full-feature-set fix**, SHAP additive-consistency (`base_value + contributions == prediction`) for local explanations, sensitivity analysis correctly identifying the dominant feature, counterfactual generation respecting historically-observed bounds, drift detection on a constructed distribution shift, trust engine scoring at both extremes, and responsible AI dominance flagging.

## Integration Guide for Phase 6 (Decision Intelligence Engine)

- **Trust Score + confidence level** (`explainability_diagnostics.json` → `trust_report`) should gate whether Phase 6 surfaces a forecast-derived recommendation at all, or with what hedging language.
- **Drift report's `prediction_drift_severity`** should trigger Phase 6's re-evaluation/retraining-review workflow when "significant" — this run already flags it.
- **Local explanations** (force/waterfall data) are ready to back "why is today's forecast elevated" copy in a Phase 6 alert, without needing to recompute SHAP values.
- **Counterfactual results** map directly to Phase 6's "what would need to change" planning recommendations (e.g., staffing scenario framing) — the greedy search already respects realistic bounds.
- **Responsible AI's ethical-considerations text** should be surfaced verbatim (or linked) anywhere Phase 6 presents a recommendation to a human, to keep the operational/clinical boundary visible at the point of use, not just in this report.
