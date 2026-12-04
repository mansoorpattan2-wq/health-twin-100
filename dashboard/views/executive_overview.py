"""SCREEN 01 — Executive Overview (Phase 0.6)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient
from dashboard.components import (
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    badge_html,
    build_care_load_3d_landscape,
    build_history_plus_forecast_chart,
    parse_horizon_label,
    render_non_causal_banner,
    render_screen_header,
    render_unavailable_panel,
    severity_html,
)
from dashboard.views.common import (
    _tok_key,
    cached_get_decision_insights,
    cached_get_decision_summary,
    cached_get_drift,
    cached_get_history,
    safe_call,
)


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    render_screen_header(
        "01 · EXECUTIVE INTELLIGENCE",
        "Executive Operating Picture",
        "Aggregated HHS UAC care load, placement demand, uncertainty bounds, active operational signals, and drift posture.",
    )

    c_h, c_view = st.columns([2.2, 1.5])
    with c_h:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        idx_h = h_labels.index(st.session_state["selected_horizon_label"]) if st.session_state["selected_horizon_label"] in h_labels else 4
        h_label = st.selectbox("Active Horizon Context", h_labels, index=idx_h, key="exec_horizon_sel")
        st.session_state["selected_horizon_label"] = h_label
    hk, ht, hv = parse_horizon_label(h_label)
    with c_view:
        view_mode = st.radio("Care-Load Visualization Mode", ["2D Trajectory + Intervals", "3D Horizon Manifold"], horizontal=True)

    tok = _tok_key(cli)
    with st.spinner("Loading executive decision intelligence..."):
        summary, err_sum = safe_call(cached_get_decision_summary, tok, cli.base_url, cli.access_token, hv, ht)
        insights, _ = safe_call(cached_get_decision_insights, tok, cli.base_url, cli.access_token, hv, ht)
        hist_care, _ = safe_call(cached_get_history, tok, cli.base_url, cli.access_token, "hhs_care_population", 120)
        drift_rep, _ = safe_call(cached_get_drift, tok, cli.base_url, cli.access_token)

    if err_sum is not None or not summary:
        render_unavailable_panel("Executive Summary", err_sum.message if err_sum else "Data unavailable.")
        return

    # Freshness strip (explicitly static historical origin, NOT live HHS telemetry)
    hhs_itp = ((insights or {}).get("targets") or {}).get("hhs_care_population", {}).get("interpretation", {})
    latest_date = (hhs_itp.get("historical_context") or {}).get("latest_observed_date", "N/A")
    sev_counts = summary.get("signal_counts_by_severity", {})
    crit_drift = (drift_rep or {}).get("alert_summary", {}).get("counts_by_severity", {}).get("CRITICAL", 0)
    st.markdown(
        f"""
        <div class="ht-surface-card" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;align-items:center;">
          <div>
            {badge_html('observed', f'LATEST DATA ORIGIN: {latest_date}')}
            {badge_html('forecast', f'HORIZON: {hk}')}
          </div>
          <div class="ht-body-text" style="font-size:0.82rem;">
            Cadence: <strong>Sun–Thu reporting (~5 obs/wk, non-live archive)</strong> &nbsp;|&nbsp;
            Signals ({hk}): <strong>{summary.get('total_signals', 0)}</strong> (WARN: {sev_counts.get('WARNING', 0)}, WATCH: {sev_counts.get('WATCH', 0)}) &nbsp;|&nbsp;
            2024→2025 Critical Drift Alerts: <strong>{crit_drift}</strong>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 5 Target Operating Cards (CSS auto-fit responsive grid across desktop -> tablet)
    t_over = summary.get("targets_overview", {})
    target_order = [
        "hhs_care_population",
        "hhs_discharges",
        "cbp_custody_population",
        "cbp_transfers",
        "transfer_discharge_imbalance_proxy",
    ]
    cards_html = []
    for t_name in target_order:
        info = t_over.get(t_name, {})
        obs_v = info.get("latest_observed")
        fc_v = info.get("point_forecast")
        pi80 = info.get("raw_calibrated_80")
        rel_ind = info.get("reliability_indicator")
        band = info.get("reliability_band", "N/A")
        pi_txt = f"[{pi80[0]:.1f}, {pi80[1]:.1f}]" if pi80 else "N/A"
        obs_badge = badge_html("observed", f"Obs: {obs_v:,.1f}" if obs_v is not None else "Obs: N/A")
        fc_badge = badge_html("forecast", f"{info.get('champion_model', '?')} ({info.get('forecast_direction', '?')})")
        fc_fmt = f"{fc_v:,.1f}" if fc_v is not None else "N/A"
        cards_html.append(
            f'<div class="ht-surface-card" style="margin-bottom:0;">'
            f'<div class="ht-card-label">{TARGET_DISPLAY_NAMES.get(t_name, t_name)}</div>'
            f'<div style="margin-top:6px;">{obs_badge}</div>'
            f'<div class="ht-kpi-value">{fc_fmt}</div>'
            f'<div class="ht-kpi-sub">{fc_badge}</div>'
            f'<div class="ht-kpi-sub">80% PI: {pi_txt}</div>'
            f'<div class="ht-kpi-sub">Rel. Ind. (non-prob): <strong>{rel_ind}</strong> ({band})</div>'
            f"</div>"
        )
    st.markdown(
        '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:10px;margin-bottom:0.85rem;">'
        + "".join(cards_html)
        + "</div>",
        unsafe_allow_html=True,
    )

    # Central Trajectory / 3D Manifold Chart
    if view_mode.startswith("3D"):
        # Fetch multi-horizon interpretations cleanly for 3D surface
        multi_h = {}
        for _, m_ht, m_hv, _ in HORIZON_OPTIONS:
            d, _ = safe_call(cached_get_decision_insights, tok, cli.base_url, cli.access_token, m_hv, m_ht)
            if d:
                multi_h[d["horizon_key"]] = d
        fig3d = build_care_load_3d_landscape(multi_h, "hhs_care_population")
        if fig3d is not None:
            st.plotly_chart(fig3d, use_container_width=True)
            st.caption("3D temporal uncertainty manifold across all 7 horizons. Switch to '2D Trajectory + Intervals' above for clean 2D view.")
        else:
            st.info("Insufficient horizon slices for 3D manifold; displaying 2D fallback below.")
            view_mode = "2D Trajectory + Intervals"

    if view_mode.startswith("2D"):
        fc_pts = []
        for _, m_ht, m_hv, _ in [("obs_1", "obs", 1, ""), ("cal_7d", "cal", 7, ""), ("cal_14d", "cal", 14, ""), ("cal_30d", "cal", 30, "")]:
            d_i, _ = safe_call(cached_get_decision_insights, tok, cli.base_url, cli.access_token, m_hv, m_ht)
            if d_i:
                itp = (d_i.get("targets") or {}).get("hhs_care_population", {}).get("interpretation", {})
                if itp.get("status") == "ready":
                    fs = itp["forecast_summary"]
                    uc = itp["uncertainty_context"]
                    pi80 = uc.get("prediction_interval_80", {})
                    pi95 = uc.get("prediction_interval_95", {})
                    fc_pts.append(
                        {
                            "expected_observation_timestamp": fs["expected_observation_timestamp"],
                            "point_forecast": fs["point_forecast"],
                            "lower_80": pi80.get("raw_calibrated_lower"),
                            "upper_80": pi80.get("raw_calibrated_upper"),
                            "lower_95": pi95.get("raw_calibrated_lower"),
                            "upper_95": pi95.get("raw_calibrated_upper"),
                        }
                    )
        fig2d = build_history_plus_forecast_chart(
            (hist_care or {}).get("observations", []),
            fc_pts,
            "Children in HHS Care",
            use_non_neg_display=True,
        )
        st.plotly_chart(fig2d, use_container_width=True)

    # Bottom analytical split: Signals/Recommendations & Recent Scenarios
    c_left, c_right = st.columns([1.3, 1.0], gap="medium")
    with c_left:
        st.subheader("Priority Signals & Review Suggestions")
        recs = summary.get("top_recommendations", [])[:4]
        for r in recs:
            st.markdown(
                f"""
                <div class="ht-surface-card">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong>{TARGET_DISPLAY_NAMES.get(r['target'], r['target'])} ({r['horizon_key']})</strong>
                    {severity_html(r['severity'])}
                  </div>
                  <div class="ht-kpi-sub" style="margin-top:4px;"><strong>Evidence:</strong> {r['triggering_evidence']}</div>
                  <div class="ht-body-text" style="margin-top:4px;"><strong>Review Action:</strong> {r['recommended_review_action']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with c_right:
        st.subheader("Recent Scenario Activity & Drift Watch")
        try:
            scens = cli.list_scenarios(limit=5).get("scenarios", [])
        except APIClientError:
            scens = []

        if scens:
            st.dataframe(
                pd.DataFrame(scens)[["scenario_name", "target", "horizon_key", "baseline_point_forecast", "hypothetical_adjusted_indicator"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No saved database scenarios yet. Analysts can create & persist hypothetical scenarios on Screen 06.")

        alerts = (drift_rep or {}).get("alerts", [])[:4]
        if alerts:
            st.caption("Top Drift Alerts (2024 Reference vs 2025 Current Regime):")
            for al in alerts:
                st.markdown(
                    f"{severity_html(al['severity'])} &nbsp; `{al['target']}` · {al['feature_or_metric']} = **{al['observed_value']}**",
                    unsafe_allow_html=True,
                )

    render_non_causal_banner()
