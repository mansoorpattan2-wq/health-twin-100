"""SCREEN 03 — ExplainX: Why This Forecast? (Phase 0.6)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient
from dashboard.components import (
    EXPLAIN_METHOD_LABELS,
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    parse_horizon_label,
    plotly_layout_defaults,
    render_non_causal_banner,
    render_screen_header,
    render_unavailable_panel,
)
from dashboard.theme import PALETTE
from dashboard.views.common import (
    _tok_key,
    cached_get_decision_insights,
    cached_get_explain,
    resolve_cached_cli_call,
    safe_call,
)


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    render_screen_header(
        "03 · EXPLAINX INTERPRETABILITY",
        "Why Was This Forecast Generated?",
        "Strict model-matched explainability across Tree (SHAP), Linear (Ridge), Statistical (SARIMA/ARIMA/ETS), and Baseline champions.",
    )

    c1, c2 = st.columns([1.4, 1.4])
    with c1:
        t_keys = list(TARGET_DISPLAY_NAMES.keys())
        target = st.selectbox(
            "Target",
            t_keys,
            index=t_keys.index(st.session_state["selected_target"]) if st.session_state["selected_target"] in t_keys else 0,
            format_func=lambda k: f"{TARGET_DISPLAY_NAMES[k]} ({k})",
            key="exp_tgt",
        )
        st.session_state["selected_target"] = target
    with c2:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        idx_h = h_labels.index(st.session_state["selected_horizon_label"]) if st.session_state["selected_horizon_label"] in h_labels else 4
        h_label = st.selectbox("Horizon", h_labels, index=idx_h, key="exp_hor")
        st.session_state["selected_horizon_label"] = h_label
    hk, ht, hv = parse_horizon_label(h_label)

    is_analyst = str(user.get("role", "")).lower() in {"analyst", "healthcare_manager", "administrator"}
    explain_payload = None
    if is_analyst:
        try:
            explain_payload = resolve_cached_cli_call(cli, cached_get_explain, cli.get_explain, target, hv, ht)
        except APIClientError as exc:
            render_unavailable_panel("ExplainX Service", exc.message)
            return
    else:
        st.info("Signed in as `viewer`. Showing summary explanation provenance from `/uac/decision-insights`; `analyst` role unlocks full ExplainX audit endpoint (`/uac/explain/{target}`).")
        tok = _tok_key(cli)
        ins_d, err = safe_call(cached_get_decision_insights, tok, cli.base_url, cli.access_token, hv, ht)
        if err or not ins_d:
            render_unavailable_panel("Explainability Summary", err.message if err else "Unavailable")
            return
        t_itp = (ins_d.get("targets") or {}).get(target, {}).get("interpretation", {})
        ep = t_itp.get("explainability_provenance", {})
        prov = t_itp.get("provenance", {})
        fs = t_itp.get("forecast_summary", {})
        explain_payload = {
            "status": ep.get("status", "unavailable"),
            "champion_model": prov.get("champion_model"),
            "model_version": prov.get("model_version"),
            "explanation_method": ep.get("explanation_method"),
            "shap_applicable": ep.get("shap_applicable"),
            "explained_prediction": fs.get("point_forecast"),
            "baseline_reference_prediction": (t_itp.get("historical_context") or {}).get("latest_observed_value"),
            "global_importance": [{"feature": f} for f in ep.get("top_global_drivers", [])],
            "local_contributions": ep.get("top_local_contributions", []),
            "limitations": ep.get("explainability_limitations", []),
            "causal_disclaimer": ep.get("causal_disclaimer", ""),
            "consistency_check": {},
            "structural_details": {},
        }

    if not explain_payload or explain_payload.get("status") != "ready":
        render_unavailable_panel("ExplainX Output", str((explain_payload or {}).get("limitations", ["Unavailable"])))
        return

    method = explain_payload.get("explanation_method", "unknown")
    method_pretty = EXPLAIN_METHOD_LABELS.get(method, method)
    shap_ok = bool(explain_payload.get("shap_applicable"))
    recon = explain_payload.get("consistency_check") or {}

    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;">
            <div>
              <div class="ht-card-label">Champion Model</div>
              <div class="ht-kpi-value" style="font-size:1.25rem;">{explain_payload.get('champion_model')}</div>
              <div class="ht-kpi-sub">Version: {explain_payload.get('model_version')}</div>
            </div>
            <div>
              <div class="ht-card-label">Explanation Method</div>
              <div class="ht-kpi-value" style="font-size:1.05rem;color:#20C6D2;">{method_pretty}</div>
              <div class="ht-kpi-sub">SHAP Applicable: <strong>{'YES' if shap_ok else 'NO (Model-Native)'}</strong></div>
            </div>
            <div>
              <div class="ht-card-label">Reference &rarr; Explained</div>
              <div class="ht-kpi-value" style="font-size:1.2rem;">{explain_payload.get('baseline_reference_prediction')} &rarr; {explain_payload.get('explained_prediction')}</div>
              <div class="ht-kpi-sub">{explain_payload.get('output_transformation_note') or 'Direct mapping'}</div>
            </div>
            <div>
              <div class="ht-card-label">Consistency Check</div>
              <div class="ht-kpi-value" style="font-size:1.15rem;">{'PASSED' if recon.get('passed', True) else 'REVIEW'}</div>
              <div class="ht-kpi-sub">Recon abs err: {recon.get('reconstruction_abs_error', 'N/A')}</div>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if method == "shap_tree_explainer":
        c_loc, c_glob = st.columns(2, gap="medium")
        with c_loc:
            loc = explain_payload.get("local_contributions", [])[:12]
            if loc:
                vals = [float(x.get("shap_contribution", x.get("contribution", 0.0))) for x in loc][::-1]
                feats = [x["feature"] for x in loc][::-1]
                cols = [PALETTE["teal"] if v >= 0 else PALETTE["warning"] for v in vals]
                fig_l = go.Figure(go.Bar(x=vals, y=feats, orientation="h", marker_color=cols))
                fig_l.update_layout(**plotly_layout_defaults("Local SHAP Feature Contributions (Latest Origin)", height=360))
                st.plotly_chart(fig_l, use_container_width=True)
        with c_glob:
            glob = explain_payload.get("global_importance", [])
            if glob:
                st.markdown("**Global Tree Importance (Mean |SHAP|, Permutation MAE Delta, Gain)**")
                st.dataframe(pd.DataFrame(glob), use_container_width=True, hide_index=True)

    elif method == "linear_ridge_standardized_decomposition":
        st.info("Linear Ridge Model: displaying exact standardized/unscaled linear contributions & collinearity audit (NO SHAP).")
        loc = explain_payload.get("local_contributions", [])[:12]
        if loc:
            vals = [float(x.get("contribution", 0.0)) for x in loc][::-1]
            feats = [x["feature"] for x in loc][::-1]
            cols = [PALETTE["teal"] if v >= 0 else PALETTE["warning"] for v in vals]
            fig_lin = go.Figure(go.Bar(x=vals, y=feats, orientation="h", marker_color=cols))
            fig_lin.update_layout(**plotly_layout_defaults("Exact Ridge Linear Feature Contributions", height=350))
            st.plotly_chart(fig_lin, use_container_width=True)
        col_g, col_s = st.columns([1.4, 1.0])
        with col_g:
            if explain_payload.get("global_importance"):
                st.dataframe(pd.DataFrame(explain_payload["global_importance"]), use_container_width=True, hide_index=True)
        with col_s:
            st.json(explain_payload.get("structural_details", {}))

    elif method == "statistical_structural_decomposition":
        st.info("Statistical Time-Series Model (`SARIMA` / `ARIMA` / `ETS`): structural trajectory and fitted parameters shown; SHAP is NOT applicable and deliberately omitted.")
        sd = explain_payload.get("structural_details", {})
        rec_win = sd.get("recent_observations_window", [])
        c_s1, c_s2 = st.columns([1.3, 1.0])
        with c_s1:
            if rec_win:
                df_w = pd.DataFrame(rec_win)
                fig_st = go.Figure()
                fig_st.add_trace(go.Scatter(x=df_w["date"], y=df_w["value"], mode="lines+markers", name="Recent Observations", line={"color": PALETTE["ivory"]}))
                fig_st.add_hline(y=explain_payload["explained_prediction"], line_dash="dot", line_color=PALETTE["amber"], annotation_text="Forecast Level")
                fig_st.update_layout(**plotly_layout_defaults("Recent Sequence Conditioning Forecast", height=320))
                st.plotly_chart(fig_st, use_container_width=True)
        with c_s2:
            st.json({k: v for k, v in sd.items() if k != "recent_observations_window"})

    else:
        st.info("Deterministic Baseline Model (`moving_average` / `seasonal_naive`): exact deterministic rule trace shown; SHAP is NOT applicable.")
        st.json(explain_payload.get("structural_details", {}))

    st.subheader("Model Limitations & Non-Causal Disclosure")
    for lim in explain_payload.get("limitations", []):
        st.warning(lim)
    render_non_causal_banner(explain_payload.get("causal_disclaimer", ""))
