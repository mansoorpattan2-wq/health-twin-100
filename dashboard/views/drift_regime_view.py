"""SCREEN 05 — Risk, Drift & Regime Monitoring (Phase 0.6)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient
from dashboard.components import (
    TARGET_DISPLAY_NAMES,
    plotly_layout_defaults,
    render_non_causal_banner,
    render_screen_header,
    render_unavailable_panel,
    severity_html,
)
from dashboard.theme import PALETTE
from dashboard.views.common import (
    _tok_key,
    cached_get_diagnostics,
    cached_get_drift,
    cached_get_regimes,
    resolve_cached_cli_call,
    safe_call,
)


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    render_screen_header(
        "05 · DRIFT & REGIME MONITORING",
        "Data Drift, Residual Behavior & Regime-Shift Diagnostics",
        "Reference (2024) vs Current (2025) PSI/KS monitoring, reporting cadence checks, model rank stability, and obs-5 alignment.",
    )

    tok = _tok_key(cli)
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_d = pool.submit(safe_call, cached_get_drift, tok, cli.base_url, cli.access_token)
        f_r = pool.submit(safe_call, cached_get_regimes, tok, cli.base_url, cli.access_token)
        drift_rep, err_d = f_d.result()
        reg_rep, err_reg = f_r.result()

    if err_d or not drift_rep:
        render_unavailable_panel("Drift Monitoring", err_d.message if err_d else "Unavailable")
        return

    sev_counts = (drift_rep.get("alert_summary") or {}).get("counts_by_severity", {})
    cad = drift_rep.get("cadence_drift", {})
    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div class="ht-card-label">MONITORING WINDOWS &amp; CADENCE INVARIANCE</div>
          <div class="ht-body-text" style="margin-top:4px;">
            Reference: <strong>{drift_rep.get('reference_period')}</strong> &nbsp;|&nbsp;
            Current: <strong>{drift_rep.get('current_period')}</strong> &nbsp;|&nbsp;
            Cadence Mean Gap: <strong>{cad.get('mean_gap_days_2024')}d → {cad.get('mean_gap_days_2025')}d</strong> (KS p={cad.get('ks_p_value')})
            <div style="margin-top:6px;">
              {severity_html('INFO')} {sev_counts.get('INFO', 0)} &nbsp;
              {severity_html('WATCH')} {sev_counts.get('WATCH', 0)} &nbsp;
              {severity_html('WARNING')} {sev_counts.get('WARNING', 0)} &nbsp;
              {severity_html('CRITICAL')} {sev_counts.get('CRITICAL', 0)}
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Interactive Alert Feed Filters
    alerts = drift_rep.get("alerts", [])
    c1, c2, c3 = st.columns(3)
    with c1:
        sev_filter = st.multiselect("Severity Filter", ["INFO", "WATCH", "WARNING", "CRITICAL"], default=["INFO", "WATCH", "WARNING", "CRITICAL"])
    with c2:
        t_choices = sorted({a["target"] for a in alerts})
        tgt_filter = st.multiselect("Target / Scope Filter", t_choices, default=t_choices)
    with c3:
        cat_choices = sorted({a["signal_type"] for a in alerts})
        cat_filter = st.multiselect("Category Filter", cat_choices, default=cat_choices)

    filtered = [
        a for a in alerts
        if a["severity"] in sev_filter and a["target"] in tgt_filter and a["signal_type"] in cat_filter
    ]

    tab_alerts, tab_psi, tab_reg, tab_res = st.tabs([
        f"Drift Alert Feed ({len(filtered)})",
        "Target & Feature PSI",
        "2024 vs 2025 Regimes & s=5 Alignment",
        "Residual Diagnostics",
    ])

    with tab_alerts:
        for al in filtered:
            st.markdown(
                f"""
                <div class="ht-surface-card">
                  <div style="display:flex;justify-content:space-between;align-items:center;">
                    <strong>{al['signal_type'].upper()} · {al['target']} ({al['feature_or_metric']})</strong>
                    {severity_html(al['severity'])}
                  </div>
                  <div class="ht-kpi-sub" style="margin-top:4px;">
                    Observed: <strong>{al['observed_value']}</strong> (Threshold: {al['threshold']}) ·
                    Ref: {al['reference_period']} · Cur: {al['current_period']}
                  </div>
                  <div class="ht-body-text" style="margin-top:4px;">{al['explanation']}</div>
                  <div class="ht-kpi-sub" style="margin-top:4px;"><strong>Review Action:</strong> {al['recommended_action']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with tab_psi:
        td = drift_rep.get("target_distribution_drift", {})
        td_rows = [{"Target": k, **v} for k, v in td.items()]
        df_td = pd.DataFrame(td_rows)
        fig_psi = go.Figure(
            go.Bar(
                x=df_td["Target"],
                y=df_td["psi"],
                marker_color=[PALETTE["critical"] if s == "CRITICAL" else PALETTE["teal"] for s in df_td["severity"]],
            )
        )
        fig_psi.add_hline(y=0.25, line_dash="dash", line_color=PALETTE["amber"], annotation_text="WARNING (0.25)")
        fig_psi.update_layout(**plotly_layout_defaults("Target Distribution PSI (2024 vs 2025 Volume Contraction)", height=330))
        st.plotly_chart(fig_psi, use_container_width=True)
        st.dataframe(df_td, use_container_width=True, hide_index=True)

        fd = drift_rep.get("feature_distribution_drift", [])
        if fd:
            st.subheader("Top Engineered Origin Feature Drift")
            st.dataframe(pd.DataFrame(fd), use_container_width=True, hide_index=True)

    with tab_reg:
        if reg_rep:
            rc = reg_rep.get("regime_comparison", {})
            rk_sum = rc.get("model_rank_stability_summary", {})
            st.info(
                f"Winner changed between 2024 and 2025 on **{rk_sum.get('winner_changed_2024_vs_2025_count')}/{rk_sum.get('evaluated_target_horizons')}** "
                f"target-horizons (mean Spearman rank corr = **{rk_sum.get('mean_spearman_rank_corr')}**)."
            )
            r_rows = []
            for t, tinfo in (rc.get("targets") or {}).items():
                r24, r25 = tinfo.get("regime_2024", {}), tinfo.get("regime_2025", {})
                r_rows.append(
                    {
                        "Target": t,
                        "2024 Mean": r24.get("mean"),
                        "2024 Std": r24.get("std"),
                        "2025 Mean": r25.get("mean"),
                        "2025 Std": r25.get("std"),
                        "PELT Breaks": len(tinfo.get("pelt_change_points", [])),
                    }
                )
            st.dataframe(pd.DataFrame(r_rows), use_container_width=True, hide_index=True)

            s5 = reg_rep.get("seasonal_obs5_alignment_audit", {})
            st.subheader("Five-Observation (s=5) vs Calendar-Weekday Alignment Audit")
            st.markdown(
                f"Matched same weekday: **{s5.get('same_weekday_match_count')}/{s5.get('total_valid_lag5_pairs')} "
                f"({s5.get('same_weekday_match_rate', 0):.2%})** · Calendar span: **{s5.get('calendar_span_days_min')}–{s5.get('calendar_span_days_max')} days**."
            )
            dist = s5.get("calendar_span_days_distribution", {})
            if dist:
                spans = [int(k) for k in dist.keys()]
                cnts = [dist[k] for k in dist.keys()]
                fig_s5 = go.Figure(
                    go.Bar(
                        x=[f"{s}d" for s in spans],
                        y=cnts,
                        marker_color=[PALETTE["teal"] if s == 7 else PALETTE["amber"] for s in spans],
                    )
                )
                fig_s5.update_layout(**plotly_layout_defaults("Calendar Day Span Distribution for Fixed t-5 Lag", height=300))
                st.plotly_chart(fig_s5, use_container_width=True)

    with tab_res:
        is_analyst = str(user.get("role", "")).lower() in {"analyst", "healthcare_manager", "administrator"}
        if not is_analyst:
            st.info("Detailed OOS residual diagnostics (`/uac/diagnostics/{target}`) require `analyst` role or higher.")
        else:
            r_tgt = st.selectbox("Select Target for OOS Residual Trace", list(TARGET_DISPLAY_NAMES.keys()), key="res_tgt")
            try:
                res_d = resolve_cached_cli_call(cli, cached_get_diagnostics, cli.get_diagnostics, r_tgt, 1, "obs")
                ss = res_d.get("summary_stats", {})
                ind = res_d.get("independence_checks", {})
                st.json({"summary_stats": ss, "independence_checks": ind, "heteroscedasticity": res_d.get("heteroscedasticity")})
                trace = res_d.get("residual_trace", [])
                if trace:
                    df_rt = pd.DataFrame(trace)
                    fig_rt = go.Figure(go.Bar(x=df_rt["target_timestamp"], y=df_rt["residual"], marker_color=PALETTE["teal"]))
                    fig_rt.update_layout(**plotly_layout_defaults(f"OOS Walk-Forward Residuals — {r_tgt} (obs_1)", height=300))
                    st.plotly_chart(fig_rt, use_container_width=True)
            except APIClientError as exc:
                render_unavailable_panel("Residual Diagnostics", exc.message)

    render_non_causal_banner()
