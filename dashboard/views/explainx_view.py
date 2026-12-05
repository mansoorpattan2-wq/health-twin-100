"""SCREEN 03 — ExplainX: Structured 4-Section Interpretability (Phase 0.6 Refined)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient
from dashboard.components import (
    EXPLAIN_METHOD_LABELS,
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    format_interval_pair,
    parse_horizon_label,
    plotly_layout_defaults,
    render_non_causal_banner,
    render_screen_header,
    render_unavailable_panel,
    synced_selectbox,
)
from dashboard.theme import get_active_palette
from dashboard.views.common import (
    _tok_key,
    cached_get_decision_insights,
    cached_get_diagnostics,
    cached_get_explain,
    cached_get_target_reliability,
    resolve_cached_cli_call,
    safe_call,
)


def _shap_rationale_text(method: str, model_name: str) -> str:
    if method == "shap_tree_explainer":
        return (
            f"SHAP IS applicable: <code>{model_name}</code> is a gradient-boosted tree model using engineered lag/rolling tabular features, "
            "so TreeExplainer computes exact additive feature attributions summing to the prediction."
        )
    if method == "linear_ridge_standardized_decomposition":
        return (
            f"SHAP is NOT required/used: <code>{model_name}</code> is a regularized Ridge linear regression, so exact standardized coefficient "
            "decomposition directly explains every feature contribution without approximation."
        )
    if method == "statistical_structural_decomposition":
        return (
            f"SHAP is NOT applicable: <code>{model_name}</code> is a univariate statistical time-series model driven by autocorrelation, differencing, "
            "and seasonal smoothing rather than static tabular features. SHAP is never fabricated for state-space models."
        )
    return (
        f"SHAP is NOT applicable: <code>{model_name}</code> applies a deterministic mathematical rule over trailing observations, "
        "so exact rule steps and weights are reported directly."
    )


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    p = get_active_palette()
    render_screen_header(
        "03 · EXPLAINX INTERPRETABILITY",
        "Why Was This Forecast Generated?",
        "Structured for program managers and technical reviewers: forecast comparison, model methodology, supporting evidence, and reliability boundaries.",
    )

    c1, c2 = st.columns([1.4, 1.4])
    with c1:
        t_keys = list(TARGET_DISPLAY_NAMES.keys())
        target = synced_selectbox(
            "Target",
            t_keys,
            "selected_target",
            "exp_tgt",
            t_keys[0],
            format_func=lambda k: f"{TARGET_DISPLAY_NAMES[k]} ({k})",
        )
    with c2:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        h_label = synced_selectbox(
            "Horizon",
            h_labels,
            "selected_horizon_label",
            "exp_hor",
            "cal_7d (7 Calendar Days)",
        )
    hk, ht, hv = parse_horizon_label(h_label)

    tok = _tok_key(cli)
    is_analyst = str(user.get("role", "")).lower() in {"analyst", "healthcare_manager", "administrator"}
    with ThreadPoolExecutor(max_workers=4) as pool:
        f_ins = pool.submit(safe_call, cached_get_decision_insights, tok, cli.base_url, cli.access_token, hv, ht)
        f_rel = pool.submit(safe_call, cached_get_target_reliability, tok, cli.base_url, cli.access_token, target)
        f_exp = (
            pool.submit(safe_call, resolve_cached_cli_call, cli, cached_get_explain, cli.get_explain, target, hv, ht)
            if is_analyst
            else None
        )
        f_diag = (
            pool.submit(safe_call, resolve_cached_cli_call, cli, cached_get_diagnostics, cli.get_diagnostics, target, 1, "obs")
            if is_analyst
            else None
        )
        ins_d, err_ins = f_ins.result()
        tgt_rel, _ = f_rel.result()
        explain_payload, err_exp = f_exp.result() if f_exp is not None else (None, None)
        diag_payload, _ = f_diag.result() if f_diag is not None else (None, None)

    t_itp = ((ins_d or {}).get("targets") or {}).get(target, {}).get("interpretation", {})
    fs = t_itp.get("forecast_summary", {})
    hc = t_itp.get("historical_context", {})
    unc = t_itp.get("uncertainty_context", {})
    res_ctx = t_itp.get("residual_context", {})

    if not is_analyst:
        st.info("Signed in as `viewer`: displaying executive ExplainX provenance from `/uac/decision-insights`. `analyst` role unlocks `/uac/explain/{target}` and full OOS residual diagnostics.")
        if err_ins or not ins_d:
            render_unavailable_panel("Explainability Summary", err_ins.message if err_ins else "Unavailable")
            return
        ep = t_itp.get("explainability_provenance", {})
        prov = t_itp.get("provenance", {})
        explain_payload = {
            "status": ep.get("status", "unavailable"),
            "champion_model": prov.get("champion_model"),
            "model_version": prov.get("model_version"),
            "explanation_method": ep.get("explanation_method"),
            "shap_applicable": ep.get("shap_applicable"),
            "explained_prediction": fs.get("point_forecast"),
            "baseline_reference_prediction": hc.get("latest_observed_value"),
            "global_importance": [{"feature": f} for f in ep.get("top_global_drivers", [])],
            "local_contributions": ep.get("top_local_contributions", []),
            "limitations": ep.get("explainability_limitations", []),
            "causal_disclaimer": ep.get("causal_disclaimer", ""),
            "consistency_check": {},
            "structural_details": {},
        }
    elif err_exp is not None:
        render_unavailable_panel("ExplainX Service", err_exp.message)
        return

    if not explain_payload or explain_payload.get("status") != "ready":
        render_unavailable_panel("ExplainX Output", str((explain_payload or {}).get("limitations", ["Unavailable"])))
        return

    method = str(explain_payload.get("explanation_method", "unknown"))
    method_pretty = EXPLAIN_METHOD_LABELS.get(method, method)
    model_name = str(explain_payload.get("champion_model", "unknown"))
    shap_ok = bool(explain_payload.get("shap_applicable"))
    recon = explain_payload.get("consistency_check") or {}

    pred_val = explain_payload.get("explained_prediction")
    ref_val = explain_payload.get("baseline_reference_prediction")
    latest_obs_v = hc.get("latest_observed_value")
    delta_val = (float(pred_val) - float(ref_val)) if (pred_val is not None and ref_val is not None) else None
    pct_val = ((delta_val / float(ref_val)) * 100.0) if (delta_val is not None and ref_val not in (None, 0)) else None
    ref_title = "SHAP / Model Base Value" if method in {"shap_tree_explainer", "linear_ridge_standardized_decomposition"} else "Reference Observation"
    ref_sub = (
        f"Latest Obs ({hc.get('latest_observed_date', 'N/A')}): <strong>{float(latest_obs_v):,.2f}</strong>"
        if latest_obs_v is not None
        else f"Origin: {hc.get('latest_observed_date', 'N/A')}"
    )

    # SECTION A — Forecast Explanation
    st.markdown('<div class="ht-section-heading">A. Forecast Explanation</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;">
            <div>
              <div class="ht-card-label">What the Model Predicts ({hk})</div>
              <div class="ht-kpi-value">{f'{float(pred_val):,.2f}' if pred_val is not None else 'N/A'}</div>
              <div class="ht-kpi-sub">Target Date: <strong>{fs.get('expected_observation_timestamp', 'N/A')}</strong> (+{fs.get('horizon_cal_days', '?')}d)</div>
            </div>
            <div>
              <div class="ht-card-label">{ref_title}</div>
              <div class="ht-kpi-value">{f'{float(ref_val):,.2f}' if ref_val is not None else 'N/A'}</div>
              <div class="ht-kpi-sub">{ref_sub}</div>
            </div>
            <div>
              <div class="ht-card-label">Difference vs Model Base</div>
              <div class="ht-kpi-value" style="color:{p['teal']};">{f'{delta_val:+,.2f}' if delta_val is not None else 'N/A'}</div>
              <div class="ht-kpi-sub">{f'{pct_val:+.2f}%' if pct_val is not None else ''} ({explain_payload.get('output_transformation_note') or 'Direct scale'})</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # SECTION B — Model Methodology
    st.markdown('<div class="ht-section-heading">B. Model Methodology &amp; SHAP Applicability</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;">
            <div>
              <div class="ht-card-label">Champion Model</div>
              <div class="ht-body-text"><strong>{model_name}</strong> (v{str(explain_payload.get('model_version', ''))[-8:]})</div>
            </div>
            <div>
              <div class="ht-card-label">Explanation Method</div>
              <div class="ht-body-text" style="color:{p['teal']};"><strong>{method_pretty}</strong></div>
            </div>
            <div>
              <div class="ht-card-label">SHAP Used?</div>
              <div class="ht-body-text"><strong>{'YES — TreeSHAP' if shap_ok else 'NO — Model-Native Structure'}</strong></div>
            </div>
          </div>
          <div class="ht-kpi-sub" style="margin-top:8px;">{_shap_rationale_text(method, model_name)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # SECTION C — Supporting Evidence
    st.markdown('<div class="ht-section-heading">C. Supporting Evidence, Recent Observations &amp; Consistency</div>', unsafe_allow_html=True)
    sd = explain_payload.get("structural_details", {})
    if method == "shap_tree_explainer":
        c_loc, c_glob = st.columns(2, gap="medium")
        with c_loc:
            loc = explain_payload.get("local_contributions", [])[:12]
            if loc:
                vals = [float(x.get("shap_contribution", x.get("contribution", 0.0))) for x in loc][::-1]
                feats = [x["feature"] for x in loc][::-1]
                cols = [p["teal"] if v >= 0 else p["warning"] for v in vals]
                fig_l = go.Figure(go.Bar(x=vals, y=feats, orientation="h", marker_color=cols))
                fig_l.update_layout(**plotly_layout_defaults("Local SHAP Contributions (Latest Origin)", height=360))
                st.plotly_chart(fig_l, use_container_width=True)
        with c_glob:
            glob = explain_payload.get("global_importance", [])
            if glob:
                st.markdown("**Global Feature Importance (Mean |SHAP|, Permutation MAE, Gain)**")
                st.dataframe(pd.DataFrame(glob), use_container_width=True, hide_index=True)

    elif method == "linear_ridge_standardized_decomposition":
        loc = explain_payload.get("local_contributions", [])[:12]
        if loc:
            vals = [float(x.get("contribution", 0.0)) for x in loc][::-1]
            feats = [x["feature"] for x in loc][::-1]
            cols = [p["teal"] if v >= 0 else p["warning"] for v in vals]
            fig_lin = go.Figure(go.Bar(x=vals, y=feats, orientation="h", marker_color=cols))
            fig_lin.update_layout(**plotly_layout_defaults("Exact Ridge Linear Feature Contributions (No SHAP)", height=350))
            st.plotly_chart(fig_lin, use_container_width=True)
        if explain_payload.get("global_importance"):
            st.dataframe(pd.DataFrame(explain_payload["global_importance"]), use_container_width=True, hide_index=True)

    elif method == "statistical_structural_decomposition":
        rec_win = sd.get("recent_observations_window", [])
        if rec_win:
            df_w = pd.DataFrame(rec_win)
            fig_st = go.Figure()
            fig_st.add_trace(go.Scatter(x=df_w["date"], y=df_w["value"], mode="lines+markers", name="Recent Conditioning Observations", line={"color": p["ivory"], "width": 2}))
            fig_st.add_hline(y=float(pred_val or 0), line_dash="dot", line_color=p["amber"], annotation_text="Forecast Level")
            fig_st.update_layout(**plotly_layout_defaults("Recent Conditioning Observations -> Statistical Forecast", height=320))
            st.plotly_chart(fig_st, use_container_width=True)
    else:
        st.markdown(
            f"<div class='ht-surface-card'><strong>Deterministic Rule Structure:</strong> {sd.get('formula_summary') or sd.get('rule') or 'Trailing window arithmetic aggregation.'}</div>",
            unsafe_allow_html=True,
        )

    # Residual Diagnostics & Consistency Summary Card
    diag_ss = (diag_payload or {}).get("summary_stats", {}) or res_ctx
    diag_ind = (diag_payload or {}).get("independence_checks", {}) or res_ctx
    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;">
            <div>
              <div class="ht-card-label">Consistency Check</div>
              <div class="ht-body-text"><strong>{'PASSED' if recon.get('passed', True) else 'REVIEW'}</strong></div>
              <div class="ht-kpi-sub">Recon err: {recon.get('reconstruction_abs_error', 'Exact / N/A')}</div>
            </div>
            <div>
              <div class="ht-card-label">Residual Mean Bias</div>
              <div class="ht-body-text"><strong>{diag_ss.get('mean_bias', res_ctx.get('mean_bias', 'N/A'))}</strong></div>
              <div class="ht-kpi-sub">OOS Median Abs Err: {diag_ss.get('median_abs_error', 'N/A')}</div>
            </div>
            <div>
              <div class="ht-card-label">Residual Independence</div>
              <div class="ht-body-text"><strong>Ljung–Box p = {diag_ind.get('ljung_box_p_value', res_ctx.get('ljung_box_p_value', 'N/A'))}</strong></div>
              <div class="ht-kpi-sub">High p (>0.05) indicates no strong lag autocorrelation remaining</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # SECTION D — Reliability & Limitations
    st.markdown('<div class="ht-section-heading">D. Reliability, Uncertainty &amp; Known Limitations</div>', unsafe_allow_html=True)
    pi80 = unc.get("prediction_interval_80", {})
    iv80 = format_interval_pair(target, pi80.get("raw_calibrated_lower"), pi80.get("raw_calibrated_upper"))
    h_match = next((h for h in ((tgt_rel or {}).get("horizons") or []) if h.get("horizon_key") == hk), {})
    km = h_match.get("key_metrics", {})

    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;">
            <div>
              <div class="ht-card-label">Historical Performance</div>
              <div class="ht-body-text">Full MAE: <strong>{km.get('full_mae', unc.get('historical_full_mae', 'N/A'))}</strong></div>
              <div class="ht-kpi-sub">Locked 2025 MAE: {km.get('locked_2025_mae', 'N/A')} · RMSE: {km.get('full_rmse', 'N/A')}</div>
            </div>
            <div>
              <div class="ht-card-label">Prediction Uncertainty (80%)</div>
              <div class="ht-body-text">Raw PI: <strong>{iv80['raw_text']}</strong></div>
              <div class="ht-kpi-sub">{f"Display Floor (>=0): {iv80['display_text']}" if iv80['has_display_floor'] else 'Non-negative or signed'}</div>
            </div>
            <div>
              <div class="ht-card-label">Calibration Sample Size</div>
              <div class="ht-body-text">Cal n={unc.get('calibration_sample_size', '?')} · Eval n={unc.get('evaluated_sample_size', '?')}</div>
              <div class="ht-kpi-sub">Reliability Index (Not Prob): <strong>{unc.get('reliability_indicator', 'N/A')} / 100</strong></div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for lim in explain_payload.get("limitations", []):
        st.warning(lim)

    # Collapsed Raw JSON / Advanced Technical Details
    with st.expander("Advanced Technical Details (Fitted Parameters & Raw ExplainX Payload)", expanded=False):
        st.json(
            {
                "structural_details": {k: v for k, v in sd.items() if k != "recent_observations_window"},
                "diagnostics": diag_payload or res_ctx,
                "raw_explain_payload": explain_payload,
            }
        )

    render_non_causal_banner(explain_payload.get("causal_disclaimer", ""))