"""SCREEN 01 — Executive Overview (Phase 0.6 Refined)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import streamlit as st

from dashboard.api_client import HealthTwinAPIClient
from dashboard.components import (
    EXPLAIN_METHOD_LABELS,
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    badge_html,
    build_care_load_3d_landscape,
    build_history_plus_forecast_chart,
    build_reliability_radar_chart,
    format_interval_pair,
    parse_horizon_label,
    render_non_causal_banner,
    render_screen_header,
    render_unavailable_panel,
    severity_html,
    synced_selectbox,
)
from dashboard.theme import get_active_palette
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
    p = get_active_palette()
    render_screen_header(
        "01 · EXECUTIVE OVERVIEW",
        "Care Load & Placement Demand Picture",
        "Operational forecasts paired with non-probability reliability indices, conformal intervals, and evidence-backed review actions.",
    )

    c_h, c_t, c_v = st.columns([1.4, 1.5, 1.1])
    with c_h:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        h_label = synced_selectbox("Horizon Focus", h_labels, "selected_horizon_label", "exec_horizon_sel", "cal_7d (7 Calendar Days)")
    hk, ht, hv = parse_horizon_label(h_label)

    t_keys = list(TARGET_DISPLAY_NAMES.keys())
    with c_t:
        sel_t = synced_selectbox(
            "Selected Operational Target",
            t_keys,
            "selected_target",
            "exec_target_sel",
            t_keys[0],
            format_func=lambda k: TARGET_DISPLAY_NAMES[k],
        )
    with c_v:
        view_mode = st.radio("Chart View", ["2D Trajectory", "3D Horizon Manifold"], horizontal=True, key="exec_viz_mode")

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

    active_itp = ((insights or {}).get("targets") or {}).get(sel_t, {}).get("interpretation", {})
    latest_date = (active_itp.get("historical_context") or {}).get("latest_observed_date", "2025-12-21")
    sev_counts = summary.get("signal_counts_by_severity", {})
    dr_counts = (drift_rep or {}).get("alert_summary", {}).get("counts_by_severity", {})
    st.markdown(
        f"""
        <div class="ht-surface-card" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px;align-items:center;padding:0.6rem 0.95rem;">
          <div>
            {badge_html('observed', f'ORIGIN: {latest_date}')}
            {badge_html('forecast', f'HORIZON: {hk}')}
            {badge_html('forecast', '35 / 35 CHAMPIONS READY')}
          </div>
          <div style="font-size:0.83rem;color:{p['ink_secondary']};">
            Reporting Cadence: <strong>Sun–Thu (720 obs archive)</strong> &nbsp;|&nbsp;
            Signals ({hk}): <strong>{summary.get('total_signals', 0)}</strong> (WARN: {sev_counts.get('WARNING', 0)}, WATCH: {sev_counts.get('WATCH', 0)}) &nbsp;|&nbsp;
            Drift: <strong>{dr_counts.get('CRITICAL', 0)} CRIT</strong> / {dr_counts.get('WATCH', 0)} WATCH
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 3-Column Executive Canvas: Left (Target Roster) | Center (Dominant Trajectory) | Right (Interpretation & Actions)
    t_over = summary.get("targets_overview", {})
    col_left, col_mid, col_right = st.columns([0.98, 1.92, 1.04], gap="medium")

    with col_left:
        st.markdown('<div class="ht-card-label" style="margin-bottom:6px;">TARGET ROSTER &amp; RELIABILITY</div>', unsafe_allow_html=True)
        for t_name in t_keys:
            info = t_over.get(t_name, {})
            obs_v = info.get("latest_observed")
            fc_v = info.get("point_forecast")
            rel_ind = float(info.get("reliability_indicator") or 0.0)
            pi80 = info.get("raw_calibrated_80") or [None, None]
            iv = format_interval_pair(t_name, pi80[0], pi80[1])
            iv_line = (
                f"Raw PI: {iv['raw_text']} · Display ≥0: {iv['display_text']}"
                if iv["has_display_floor"]
                else f"80% PI: {iv['raw_text']}"
            )
            is_sel = t_name == sel_t
            card_cls = "ht-surface-card ht-surface-active" if is_sel else "ht-surface-card"
            obs_str = f"{obs_v:,.1f}" if obs_v is not None else "N/A"
            fc_str = f"{fc_v:,.1f}" if fc_v is not None else "N/A"
            st.markdown(
                f"""
                <div class="{card_cls}" style="padding:0.70rem 0.85rem;margin-bottom:0.42rem;">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span class="ht-card-label" style="color:{p['teal'] if is_sel else p['muted']};">{TARGET_DISPLAY_NAMES[t_name]}</span>
                    <span style="font-size:0.75rem;color:{p['muted']};">{info.get('champion_model', '?')}</span>
                  </div>
                  <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:5px;">
                    <span style="font-size:1.32rem;font-weight:700;color:{p['ivory']};">{fc_str}</span>
                    <span style="font-size:0.79rem;color:{p['ink_secondary']};">Latest Obs: <strong>{obs_str}</strong></span>
                  </div>
                  <div style="font-size:0.75rem;color:{p['muted']};margin-top:3px;">{iv_line}</div>
                  <div style="display:flex;justify-content:space-between;font-size:0.75rem;color:{p['muted']};margin-top:5px;">
                    <span>Rel. Index (0–100, Not Prob)</span>
                    <strong style="color:{p['ivory']};">{rel_ind:.1f} / 100</strong>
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
        pi80_c = uc.get("prediction_interval_80") or {}
        iv_center = format_interval_pair(sel_t, pi80_c.get("raw_calibrated_lower"), pi80_c.get("raw_calibrated_upper"))
        pt_v = float(fs.get("point_forecast") or 0.0)
        d_lat = float(fs.get("change_from_latest_observed") or 0.0)
        pct_lat = fs.get("pct_change_from_latest_observed")
        pct_str = f"({pct_lat:+.1f}%)" if pct_lat is not None else ""
        disp_sub = (
            f"Display Floor (≥0): <strong>{iv_center['display_text']}</strong>"
            if iv_center["has_display_floor"]
            else ("Signed proxy (negatives valid)" if iv_center["is_signed"] else "Already non-negative")
        )

        st.markdown(
            f"""
            <div class="ht-center-stage">
              <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px;">
                <div>
                  <div class="ht-kicker">SELECTED TARGET · {TARGET_DISPLAY_NAMES[sel_t]}</div>
                  <div style="font-size:2.05rem;font-weight:700;color:{p['ivory']};line-height:1.12;">{pt_v:,.2f}</div>
                  <div style="font-size:0.86rem;color:{p['ink_secondary']};margin-top:4px;">
                    {badge_html('forecast', f"{prov.get('champion_model', '?')} · {hk}")}
                    &nbsp; Direction: <strong>{fs.get('forecast_direction', '?')}</strong> ({d_lat:+.2f} {pct_str} vs obs {hc.get('latest_observed_value', 0):.1f})
                  </div>
                </div>
                <div style="text-align:right;">
                  <div class="ht-card-label">TARGET OBS DATE (+{fs.get('horizon_cal_days', '?')}D CAL)</div>
                  <div style="font-size:1.12rem;font-weight:700;color:{p['teal']};">{fs.get('expected_observation_timestamp', 'N/A')}</div>
                  <div style="font-size:0.80rem;color:{p['ink_secondary']};margin-top:3px;">Raw 80% PI: <strong>{iv_center['raw_text']}</strong></div>
                  <div style="font-size:0.76rem;color:{p['muted']};">{disp_sub}</div>
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Prominent Trajectory Visualization
        is_non_neg = sel_t != "transfer_discharge_imbalance_proxy"
        use_floor = False
        if is_non_neg and iv_center["has_display_floor"]:
            use_floor = st.checkbox(
                "Use Non-Negative Chart Display Floor (>= 0)",
                value=True,
                key="exec_floor_chk",
            )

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
            st.plotly_chart(
                build_history_plus_forecast_chart(
                    (hist_sel or {}).get("observations", []),
                    fc_pts,
                    TARGET_DISPLAY_NAMES[sel_t],
                    use_non_neg_display=use_floor,
                    height=415,
                    show_95_band=False,
                    origin_date=latest_date,
                    target_obs_date=fs.get("expected_observation_timestamp"),
                ),
                use_container_width=True,
            )

        b_exp, b_expx = st.columns(2, gap="small")
        if b_exp.button("Inspect in Forecast Explorer", key="qc_fc", use_container_width=True):
            st.session_state["active_screen"] = "02. Forecast Explorer"
            st.rerun()
        if b_expx.button("Explain This Forecast (ExplainX)", key="qc_ex", use_container_width=True):
            st.session_state["active_screen"] = "03. ExplainX"
            st.rerun()

    with col_right:
        st.markdown('<div class="ht-card-label" style="margin-bottom:6px;">MODEL INTERPRETATION &amp; REVIEW</div>', unsafe_allow_html=True)
        ep = active_itp.get("explainability_provenance", {})
        res_ctx = active_itp.get("residual_context", {})
        meth_raw = str(ep.get("explanation_method", "unavailable"))
        meth_nice = EXPLAIN_METHOD_LABELS.get(meth_raw, meth_raw)
        drivers = ep.get("top_global_drivers") or []
        drv_txt = ", ".join(f"<code>{d}</code>" for d in drivers[:3]) if drivers else "Autoregressive / seasonal state dynamics (SHAP omitted)"

        st.markdown(
            f"""
            <div class="ht-surface-card">
              <div class="ht-card-label">INTERPRETATION ({prov.get('champion_model', '?').upper()})</div>
              <div class="ht-body-text" style="margin-top:5px;"><strong>Approach:</strong> {meth_nice}</div>
              <div class="ht-kpi-sub"><strong>Key Drivers:</strong> {drv_txt}</div>
              <div class="ht-kpi-sub" style="margin-top:6px;">
                Reliability Index (Non-Prob): <strong>{uc.get('reliability_indicator', 'N/A')} / 100</strong> ({uc.get('reliability_band', 'N/A')})<br/>
                Calibration / Eval Sample: <strong>n={uc.get('calibration_sample_size', '?')} / n={uc.get('evaluated_sample_size', '?')}</strong>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Executive Warnings & Review Actions
        t_recs = ((insights or {}).get("targets") or {}).get(sel_t, {}).get("recommendations", [])[:2]
        for rec in t_recs:
            st.markdown(
                f"""
                <div class="ht-surface-card" style="padding:0.72rem 0.88rem;">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="font-size:0.84rem;">Recommended Review</strong>
                    {severity_html(rec['severity'])}
                  </div>
                  <div class="ht-body-text" style="font-size:0.84rem;margin-top:5px;">{rec['recommended_review_action']}</div>
                  <div class="ht-kpi-sub" style="margin-top:4px;">{rec.get('triggering_evidence', '')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.expander("Technical Evidence & Traceability", expanded=False):
            s5 = (reg_rep or {}).get("seasonal_obs5_alignment_audit") or {}
            rk = ((reg_rep or {}).get("regime_comparison") or {}).get("model_rank_stability_summary") or {}
            st.markdown(
                f"""
                <div class="ht-trace-grid">
                  <div class="ht-trace-step"><strong>1. Origin</strong><br/>{hc.get('latest_observed_date')} ({hc.get('latest_observed_value', 0):.1f})</div>
                  <div class="ht-trace-step"><strong>2. Champion</strong><br/>{prov.get('champion_model')} (v{str(prov.get('model_version', ''))[-8:]})</div>
                  <div class="ht-trace-step"><strong>3. Conformal</strong><br/>n_eval={uc.get('evaluated_sample_size', '?')} ({uc.get('empirical_coverage_80', 0):.0%} emp.)</div>
                  <div class="ht-trace-step"><strong>4. Residual</strong><br/>Bias={res_ctx.get('mean_bias', '?')}, LB p={res_ctx.get('ljung_box_p_value', '?')}</div>
                </div>
                <div class="ht-kpi-sub" style="margin-top:8px;">
                  2024→2025 Winner Shifts: <strong>{rk.get('winner_changed_2024_vs_2025_count', '?')}/{rk.get('evaluated_target_horizons', '?')}</strong> ·
                  obs-5 Same-Weekday: <strong>{s5.get('same_weekday_match_rate', 0):.2%}</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if st.button("Open Executive PDF Brief (Screen 08)", key="insp_pdf_btn", use_container_width=True):
            st.session_state["active_screen"] = "08. Reports & Administration"
            st.rerun()

    # Focused Bottom 2-Panel Strip (Priority Operational Signals | Reliability Index Profile)
    b1, b2 = st.columns([1.25, 1.0], gap="medium")
    with b1:
        st.markdown('<div class="ht-card-label" style="margin-bottom:6px;">PRIORITY OPERATIONAL SIGNALS &amp; DRIFT WATCH</div>', unsafe_allow_html=True)
        sigs = ((insights or {}).get("signals") or [])[:4]
        for s in sigs:
            st.markdown(
                f"""
                <div class="ht-surface-card" style="padding:0.65rem 0.85rem;margin-bottom:0.45rem;">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong style="font-size:0.84rem;">{TARGET_DISPLAY_NAMES.get(s['target'], s['target'])}</strong>
                    {severity_html(s['severity'])}
                  </div>
                  <div class="ht-kpi-sub" style="margin-top:3px;">{s['evidence']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with b2:
        comp_scores = uc.get("component_scores") or {}
        if comp_scores and rel_rep:
            mean_comp = {}
            all_hs = [h for t_d in (rel_rep.get("targets") or {}).values() for h in (t_d.get("horizons") or []) if h.get("horizon_key") == hk]
            for k in comp_scores:
                vals = [float((h.get("component_scores") or {}).get(k, 0.0)) for h in all_hs]
                mean_comp[k] = sum(vals) / max(1, len(vals))
            st.plotly_chart(
                build_reliability_radar_chart(comp_scores, TARGET_DISPLAY_NAMES[sel_t], benchmark_means=mean_comp, height=300),
                use_container_width=True,
            )
        else:
            st.info("Reliability sub-component scores unavailable.")

    render_non_causal_banner()