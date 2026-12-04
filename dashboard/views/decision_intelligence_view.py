"""SCREEN 07 — Decision Intelligence (Phase 0.6)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.api_client import HealthTwinAPIClient
from dashboard.components import (
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    parse_horizon_label,
    render_non_causal_banner,
    render_screen_header,
    render_unavailable_panel,
    severity_html,
)
from dashboard.views.common import _tok_key, cached_get_decision_insights, safe_call


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    render_screen_header(
        "07 · DECISION INTELLIGENCE",
        "Operational Signals & Evidence-Backed Review Suggestions",
        "Human-in-the-loop operational review signals grounded strictly in observed data, persisted champions, reliability, and drift.",
    )

    c1, c2, c3 = st.columns([1.3, 1.0, 1.0])
    with c1:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        idx_h = h_labels.index(st.session_state["selected_horizon_label"]) if st.session_state["selected_horizon_label"] in h_labels else 4
        h_lbl = st.selectbox("Horizon Focus", h_labels, index=idx_h, key="di_hor")
        st.session_state["selected_horizon_label"] = h_lbl
    hk, ht, hv = parse_horizon_label(h_lbl)

    with c2:
        sev_f = st.multiselect("Signal Severity", ["INFO", "WATCH", "WARNING", "CRITICAL"], default=["INFO", "WATCH", "WARNING", "CRITICAL"], key="di_sev")
    with c3:
        tgt_f = st.multiselect("Targets", list(TARGET_DISPLAY_NAMES.keys()), default=list(TARGET_DISPLAY_NAMES.keys()), key="di_tgt")

    tok = _tok_key(cli)
    with st.spinner("Loading decision intelligence signals & review suggestions..."):
        ins_all, err = safe_call(cached_get_decision_insights, tok, cli.base_url, cli.access_token, hv, ht)

    if err or not ins_all:
        render_unavailable_panel("Decision Intelligence", err.message if err else "Unavailable")
        return

    sigs = [s for s in ins_all.get("signals", []) if s["severity"] in sev_f and s["target"] in tgt_f]
    recs = [r for r in ins_all.get("recommendations", []) if r["severity"] in sev_f and r["target"] in tgt_f]

    tab_rec, tab_sig = st.tabs([
        f"Review Recommendations ({len(recs)})",
        f"Detected Operational Signals ({len(sigs)})",
    ])

    with tab_rec:
        for r in recs:
            refs = r.get("supporting_references", {})
            st.markdown(
                f"""
                <div class="ht-surface-card">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong>{TARGET_DISPLAY_NAMES.get(r['target'], r['target'])} ({r['horizon_key']}) — {r['recommendation_id']}</strong>
                    {severity_html(r['severity'])}
                  </div>
                  <div class="ht-kpi-sub" style="margin-top:4px;"><strong>Triggering Evidence:</strong> {r['triggering_evidence']}</div>
                  <div class="ht-body-text" style="margin-top:4px;"><strong>Recommended Review Action:</strong> {r['recommended_review_action']}</div>
                  <div class="ht-kpi-sub" style="margin-top:4px;">{r['explanation']}</div>
                  <div class="ht-kpi-sub" style="margin-top:4px;">
                    Model: <code>{refs.get('champion_model')}</code> · Rel. Ind. (non-prob): <strong>{refs.get('reliability_indicator')}</strong> ·
                    Cal / Eval n: {refs.get('calibration_sample_size')} / {refs.get('evaluated_sample_size')}
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_sig:
        if sigs:
            df_sig = pd.DataFrame(sigs)[["severity", "target", "horizon_key", "signal_category", "observed_value", "forecast_value", "evidence", "recommended_review_action"]]
            st.dataframe(df_sig, use_container_width=True, hide_index=True)
        else:
            st.info("No signals match the active filters.")

    render_non_causal_banner()
