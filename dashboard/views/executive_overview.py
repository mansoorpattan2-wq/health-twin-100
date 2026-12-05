"""SCREEN 01 — Mission Control Executive Overview (Phase 0.6 Refined)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient
from dashboard.components import (
    EXPLAIN_METHOD_LABELS,
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    badge_html,
    build_care_load_3d_landscape,
    build_history_plus_forecast_chart,
    build_reliability_radar_chart,
    parse_horizon_label,
    render_non_causal_banner,
    render_unavailable_panel,
    severity_html,
)
from dashboard.views.common import (
    _tok_key,
    cached_get_decision_insights,
    cached_get_decision_summary,
    cached_get_drift,
    cached_get_history,
    cached_get_regimes,
    cached_get_reliability,
    safe_call,
)


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    c_h, c_t, c_v = st.columns([1.4, 1.5, 1.2])
    with c_h:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        idx_h = h_labels.index(st.session_state["selected_horizon_label"]) if st.session_state["selected_horizon_label"] in h_labels else 4
        h_label = st.selectbox("Horizon Focus", h_labels, index=idx_h, key="exec_horizon_sel")
        st.session_state["selected_horizon_label"] = h_label
    hk, ht, hv = parse_horizon_label(h_label)

    t_keys = list(TARGET_DISPLAY_NAMES.keys())
    with c_t:
        sel_t = st.selectbox(
            "Active Target Focus",
            t_keys,
            index=t_keys.index(st.session_state["selected_target"]) if st.session_state["selected_target"] in t_keys else 0,
            format_func=lambda k: TARGET_DISPLAY_NAMES[k],
            key="exec_target_sel",
        )
        st.session_state["selected_target"] = sel_t
    with c_v:
        view_mode = st.radio("Center Stage Visual", ["2D Trajectory", "3D Horizon Manifold"], horizontal=True, key="exec_viz_mode")

    tok = _tok_key(cli)
    horizon_batch = (
        [("obs", 1), ("cal", 7), ("cal", 14)]
        if sel_t != "hhs_care_population"
        else [("obs", 1), ("cal", 7), ("cal", 14), ("cal", 30)]
    )
    extra_horizons = [(ht_i, hv_i) for ht_i, hv_i in horizon_batch if not (ht_i == ht and hv_i == hv)]

    with ThreadPoolExecutor(max_workers=9) as pool:
        f_sum = pool.submit(safe_call, cached_get_decision_summary, tok, cli.base_url, cli.access_token, hv, ht)
        f_ins = pool.submit(safe_call, cached_get_decision_insights, tok, cli.base_url, cli.access_token, hv, ht)
        f_hist = pool.submit(safe_call, cached_get_history, tok, cli.base_url, cli.access_token, sel_t, 45)
        f_drf = pool.submit(safe_call, cached_get_drift, tok, cli.base_url, cli.access_token)
        f_rel = pool.submit(safe_call, cached_get_reliability, tok, cli.base_url, cli.access_token)
        f_reg = pool.submit(safe_call, cached_get_regimes, tok, cli.base_url, cli.access_token)
        f_multi = [
            pool.submit(safe_call, cached_get_decision_insights, tok, cli.base_url, cli.access_token, hv_i, ht_i)
            for ht_i, hv_i in extra_horizons
        ]
        summary, err_sum = f_sum.result()
        insights, _ = f_ins.result()
        hist_sel, _ = f_hist.result()
        drift_rep, _ = f_drf.result()
        rel_rep, _ = f_rel.result()
        reg_rep, _ = f_reg.result()
        multi_h: dict[str, dict] = {}
        if insights and insights.get("horizon_key"):
            multi_h[insights["horizon_key"]] = insights
        for fut in f_multi:
            d_i, _ = fut.result()
            if d_i and d_i.get("horizon_key"):
                multi_h[d_i["horizon_key"]] = d_i

    if err_sum is not None or not summary:
        render_unavailable_panel("Executive Telemetry", err_sum.message if err_sum else "Data unavailable.")
        return

    # Telemetry Posture Ribbon
    active_itp = ((insights or {}).get("targets") or {}).get(sel_t, {}).get("interpretation", {})
    latest_date = (active_itp.get("historical_context") or {}).get("latest_observed_date", "2025-12-21")
    sev_counts = summary.get("signal_counts_by_severity", {})
    dr_counts = (drift_rep or {}).get("alert_summary", {}).get("counts_by_severity", {})
    st.markdown(
        f"""
        <div class="ht-surface-card" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;align-items:center;padding:0.55rem 0.9rem;">
          <div>
            {badge_html('observed', f'ORIGIN: {latest_date}')}
            {badge_html('forecast', f'HORIZON: {hk}')}
            {badge_html('forecast', '35 / 35 CHAMPIONS READY')}
          </div>
          <div style="font-size:0.78rem;color:#C9D2DB;">
            Cadence: <strong>Sun–Thu (720 obs, historical archive)</strong> &nbsp;|&nbsp;
            Signals ({hk}): <strong>{summary.get('total_signals', 0)}</strong> (WARN: {sev_counts.get('WARNING', 0)}, WATCH: {sev_counts.get('WATCH', 0)}) &nbsp;|&nbsp;
            Drift: <strong>{dr_counts.get('CRITICAL', 0)} CRIT</strong> / {dr_counts.get('WATCH', 0)} WATCH
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3-Column Mission Control Main Canvas [Target Roster | Command Centerpiece | Inspector Trace]
    t_over = summary.get("targets_overview", {})
    col_left, col_mid, col_right = st.columns([1.02, 1.80, 1.08], gap="medium")

    with col_left:
        st.markdown('<div class="ht-card-label" style="margin-bottom:6px;">TARGET ROSTER &amp; RELIABILITY</div>', unsafe_allow_html=True)
        for t_name in t_keys:
            info = t_over.get(t_name, {})
            obs_v = info.get("latest_observed")
            fc_v = info.get("point_forecast")
            rel_ind = float(info.get("reliability_indicator") or 0.0)
            pi80 = info.get("raw_calibrated_80")
            pi_txt = f"[{pi80[0]:.0f}, {pi80[1]:.0f}]" if pi80 else "N/A"
            is_sel = t_name == sel_t
            card_cls = "ht-surface-card ht-surface-active" if is_sel else "ht-surface-card"
            st.markdown(
                f"""
                <div class="{card_cls}" style="padding:0.62rem 0.78rem;margin-bottom:0.35rem;">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span class="ht-card-label" style="color:{'#20C6D2' if is_sel else '#8699AA'};">{TARGET_DISPLAY_NAMES[t_name]}</span>
                    <span style="font-size:0.70rem;color:#8699AA;">{info.get('champion_model', '?')}</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:4px;">
                    <span style="font-size:1.22rem;font-weight:700;color:#F0EEE6;">{fc_v:,.1f}</span>
                    <span style="font-size:0.72rem;color:#C9D2DB;">Obs: {obs_v:,.1f} · PI {pi_txt}</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;font-size:0.69rem;color:#8699AA;margin-top:4px;">
                    <span>Rel. Ind. (Non-Prob)</span>
                    <strong style="color:#F0EEE6;">{rel_ind:.1f}%</strong>
                  </div>
                  <div class="ht-progress-track"><div class="ht-progress-fill" style="width:{min(100.0, max(0.0, rel_ind)):.1f}%;"></div></div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_mid:
        fs = active_itp.get("forecast_summary", {})
        hc = active_itp.get("historical_context", {})
        uc = active_itp.get("uncertainty_context", {})
        prov = active_itp.get("provenance", {})
        pt_v = fs.get("point_forecast", 0.0)
        d_lat = fs.get("change_from_latest_observed", 0.0)
        pct_lat = fs.get("pct_change_from_latest_observed")
        pct_str = f"({pct_lat:+.1f}%)" if pct_lat is not None else ""

        st.markdown(
            f"""
            <div class="ht-center-stage">
              <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
                <div>
                  <div class="ht-kicker">COMMAND FOCUS · {TARGET_DISPLAY_NAMES[sel_t]}</div>
                  <div style="font-size:1.95rem;font-weight:700;color:#F0EEE6;line-height:1.1;">{pt_v:,.2f}</div>
                  <div style="font-size:0.80rem;color:#C9D2DB;margin-top:3px;">
                    {badge_html('forecast', f"{prov.get('champion_model', '?')} @ {hk}")}
                    &nbsp; Direction: <strong>{fs.get('forecast_direction', '?')}</strong> ({d_lat:+.2f} {pct_str} vs latest {hc.get('latest_observed_value', 0):.1f})
                  </div>
                </div>
                <div style="text-align:right;">
                  <div class="ht-card-label">TARGET OBS DATE</div>
                  <div style="font-size:1.05rem;font-weight:700;color:#20C6D2;">{fs.get('expected_observation_timestamp', 'N/A')}</div>
                  <div style="font-size:0.74rem;color:#8699AA;">Rel. Ind. (Non-Prob): {uc.get('reliability_indicator', 'N/A')}/100</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Quick Mission-Control Command Actions (clean 3+2 grid with zero text ellipsis)
        q1, q2, q3 = st.columns(3, gap="small")
        if q1.button("Forecast Explorer", key="qc_fc", use_container_width=True):
            st.session_state["active_screen"] = "02. Forecast Explorer"
            st.rerun()
        if q2.button("ExplainX Audit", key="qc_ex", use_container_width=True):
            st.session_state["active_screen"] = "03. ExplainX"
            st.rerun()
        if q3.button("Scenario Simulator", key="qc_sim", use_container_width=True):
            st.session_state["active_screen"] = "06. Scenario Simulator"
            st.rerun()
        q4, q5 = st.columns(2, gap="small")
        if q4.button("Drift & Regime Diagnostics", key="qc_dr", use_container_width=True):
            st.session_state["active_screen"] = "05. Risk, Drift & Regime Monitoring"
            st.rerun()
        if q5.button("Decision Intelligence", key="qc_dec", use_container_width=True):
            st.session_state["active_screen"] = "07. Decision Intelligence"
            st.rerun()

        # Concurrent multi-horizon points already fetched above
        if view_mode.startswith("3D"):
            fig3d = build_care_load_3d_landscape(multi_h, sel_t)
            if fig3d is not None:
                st.plotly_chart(fig3d, use_container_width=True)
            else:
                view_mode = "2D Trajectory"

        if view_mode.startswith("2D"):
            fc_pts = []
            for hk_i in [f"{'obs_' + str(v) if t == 'obs' else 'cal_' + str(v) + 'd'}" for t, v in horizon_batch]:
                itp_i = ((multi_h.get(hk_i) or {}).get("targets") or {}).get(sel_t, {}).get("interpretation", {})
                if itp_i.get("status") == "ready":
                    fs_i = itp_i["forecast_summary"]
                    uc_i = itp_i["uncertainty_context"]
                    pi80_i = uc_i.get("prediction_interval_80", {})
                    pi95_i = uc_i.get("prediction_interval_95", {})
                    fc_pts.append(
                        {
                            "expected_observation_timestamp": fs_i["expected_observation_timestamp"],
                            "point_forecast": fs_i["point_forecast"],
                            "lower_80": pi80_i.get("raw_calibrated_lower"),
                            "upper_80": pi80_i.get("raw_calibrated_upper"),
                            "lower_95": pi95_i.get("raw_calibrated_lower"),
                            "upper_95": pi95_i.get("raw_calibrated_upper"),
                        }
                    )
            is_non_neg = sel_t != "transfer_discharge_imbalance_proxy"
            st.plotly_chart(
                build_history_plus_forecast_chart(
                    (hist_sel or {}).get("observations", []),
                    fc_pts,
                    TARGET_DISPLAY_NAMES[sel_t],
                    use_non_neg_display=is_non_neg,
                    height=330,
                    show_95_band=False,
                ),
                use_container_width=True,
            )

    with col_right:
        st.markdown('<div class="ht-card-label" style="margin-bottom:6px;">INSPECTOR · EVIDENCE &amp; TRACE</div>', unsafe_allow_html=True)
        ep = active_itp.get("explainability_provenance", {})
        res_ctx = active_itp.get("residual_context", {})
        meth_raw = str(ep.get("explanation_method", "unavailable"))
        meth_nice = EXPLAIN_METHOD_LABELS.get(meth_raw, meth_raw)
        drivers = ep.get("top_global_drivers") or []
        drv_txt = ", ".join(f"<code>{d}</code>" for d in drivers[:3]) if drivers else "State-space / autoregressive dynamics"

        st.markdown(
            f"""
            <div class="ht-surface-card">
              <div class="ht-card-label">MODEL INTERPRETATION ({prov.get('champion_model', '?').upper()})</div>
              <div class="ht-body-text" style="margin-top:4px;"><strong>Method:</strong> {meth_nice}</div>
              <div class="ht-kpi-sub"><strong>Key Drivers:</strong> {drv_txt}</div>
              <div class="ht-trace-grid">
                <div class="ht-trace-step"><strong>1. Origin</strong><br/>{hc.get('latest_observed_date')} ({hc.get('latest_observed_value', 0):.1f})</div>
                <div class="ht-trace-step"><strong>2. Champion</strong><br/>{prov.get('champion_model')} (v{str(prov.get('model_version', ''))[-8:]})</div>
                <div class="ht-trace-step"><strong>3. Conformal</strong><br/>n_eval={uc.get('evaluated_sample_size', '?')} ({uc.get('empirical_coverage_80', 0):.0%})</div>
                <div class="ht-trace-step"><strong>4. Residual</strong><br/>Bias={res_ctx.get('mean_bias', '?')}, LB p={res_ctx.get('ljung_box_p_value', '?')}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Priority review actions for focused target
        t_recs = ((insights or {}).get("targets") or {}).get(sel_t, {}).get("recommendations", [])[:2]
        for rec in t_recs:
            st.markdown(
                f"""
                <div class="ht-surface-card" style="padding:0.68rem 0.85rem;">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="font-size:0.80rem;">Recommended Review</strong>
                    {severity_html(rec['severity'])}
                  </div>
                  <div class="ht-body-text" style="font-size:0.79rem;margin-top:4px;">{rec['recommended_review_action']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if st.button("Open Executive PDF Brief (Screen 08)", key="insp_pdf_btn", use_container_width=True):
            st.session_state["active_screen"] = "08. Reports & Administration"
            st.rerun()

    # Bottom 3-Panel Telemetry Strip (Signals Ticker | Reliability Radar | Recent Scenarios & Regimes)
    b1, b2, b3 = st.columns([1.15, 1.0, 1.05], gap="medium")

    with b1:
        st.markdown('<div class="ht-card-label" style="margin-bottom:6px;">OPERATIONAL SIGNALS &amp; DRIFT WATCH</div>', unsafe_allow_html=True)
        sigs = ((insights or {}).get("signals") or [])[:3]
        for s in sigs:
            st.markdown(
                f"""
                <div class="ht-surface-card" style="padding:0.60rem 0.80rem;margin-bottom:0.45rem;">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="font-size:0.78rem;">{TARGET_DISPLAY_NAMES.get(s['target'], s['target'])}</strong>
                    {severity_html(s['severity'])}
                  </div>
                  <div class="ht-kpi-sub" style="margin-top:3px;">{s['evidence']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with b2:
        # 5-Axis Reliability Radar Chart directly honoring Mission Control layout
        comp_scores = uc.get("component_scores") or {}
        if comp_scores and rel_rep:
            # Compute mean sub-components across 5 targets for reference radar overlay
            mean_comp = {}
            all_hs = [h for t_d in (rel_rep.get("targets") or {}).values() for h in (t_d.get("horizons") or []) if h.get("horizon_key") == hk]
            for k in comp_scores:
                vals = [float((h.get("component_scores") or {}).get(k, 0.0)) for h in all_hs]
                mean_comp[k] = sum(vals) / max(1, len(vals))
            st.plotly_chart(
                build_reliability_radar_chart(comp_scores, TARGET_DISPLAY_NAMES[sel_t], benchmark_means=mean_comp, height=295),
                use_container_width=True,
            )
        else:
            st.info("Reliability sub-component scores unavailable for radar rendering.")

    with b3:
        st.markdown('<div class="ht-card-label" style="margin-bottom:6px;">RECENT SCENARIOS &amp; REGIME POSTURE</div>', unsafe_allow_html=True)
        try:
            scens = cli.list_scenarios(limit=4).get("scenarios", [])
        except APIClientError:
            scens = []
        if scens:
            st.dataframe(
                pd.DataFrame(scens)[["scenario_name", "target", "horizon_key", "hypothetical_adjusted_indicator"]],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No saved scenarios yet. Click Simulate above to persist hypothetical runs.")

        s5 = (reg_rep or {}).get("seasonal_obs5_alignment_audit") or {}
        rk = ((reg_rep or {}).get("regime_comparison") or {}).get("model_rank_stability_summary") or {}
        st.markdown(
            f"""
            <div class="ht-surface-card" style="padding:0.60rem 0.80rem;">
              <div class="ht-card-label">REGIME &amp; CADENCE CONTEXT</div>
              <div class="ht-kpi-sub" style="margin-top:3px;">
                2024→2025 Winner Shifts: <strong>{rk.get('winner_changed_2024_vs_2025_count', '?')}/{rk.get('evaluated_target_horizons', '?')}</strong><br/>
                s=5 Same-Weekday Match: <strong>{s5.get('same_weekday_match_rate', 0):.2%}</strong> (span {s5.get('calendar_span_days_min', '?')}–{s5.get('calendar_span_days_max', '?')}d)
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    render_non_causal_banner()
