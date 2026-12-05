"""SCREEN 02 — Forecast Explorer (Phase 0.6 Refined)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.api_client import HealthTwinAPIClient
from dashboard.components import (
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    badge_html,
    build_history_plus_forecast_chart,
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
    cached_get_forecast,
    cached_get_history,
    cached_get_interval_cal,
    resolve_cached_cli_call,
    safe_call,
)


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    p = get_active_palette()
    render_screen_header(
        "02 · FORECAST EXPLORER",
        "Multi-Horizon Forecast & Uncertainty Explorer",
        "Inspect persisted Phase 0.3 champions across 5 targets, 4 observation-step horizons (1, 2, 3, 6), and 3 calendar horizons (7, 14, 30 days).",
    )

    c1, c2, c3 = st.columns([1.45, 1.45, 1.0])
    with c1:
        t_keys = list(TARGET_DISPLAY_NAMES.keys())
        target = synced_selectbox(
            "UAC Operational Target",
            t_keys,
            "selected_target",
            "fc_tgt_sel",
            t_keys[0],
            format_func=lambda k: f"{TARGET_DISPLAY_NAMES[k]} ({k})",
        )
    with c2:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        h_label = synced_selectbox(
            "Forecast Horizon",
            h_labels,
            "selected_horizon_label",
            "fc_hor_sel",
            "cal_7d (7 Calendar Days)",
        )
    with c3:
        hist_limit = st.slider("Historical Window (obs)", min_value=20, max_value=360, value=60, step=15)

    hk, ht, hv = parse_horizon_label(h_label)
    is_signed = target == "transfer_discharge_imbalance_proxy"
    b1, b2 = st.columns(2)
    clamp_display = False
    if not is_signed:
        clamp_display = b1.checkbox(
            "Use Non-Negative Chart Display Floor (>= 0)",
            value=True,
        )
    else:
        b1.caption("Signed proxy target (`transfer_discharge_imbalance_proxy`): negative values and bounds are valid and unclipped.")
    show_95 = b2.checkbox("Show 95% conformal prediction interval band", value=False)

    tok = _tok_key(cli)
    is_analyst = str(user.get("role", "")).lower() in {"analyst", "healthcare_manager", "administrator"}
    with ThreadPoolExecutor(max_workers=4) as pool:
        f_i = pool.submit(safe_call, cached_get_decision_insights, tok, cli.base_url, cli.access_token, hv, ht)
        f_h = pool.submit(safe_call, cached_get_history, tok, cli.base_url, cli.access_token, target, hist_limit)
        f_c = pool.submit(safe_call, cached_get_interval_cal, tok, cli.base_url, cli.access_token, target)
        f_l = (
            pool.submit(
                safe_call,
                resolve_cached_cli_call,
                cli,
                cached_get_forecast,
                cli.get_forecast,
                target,
                hv,
                ht,
            )
            if is_analyst
            else None
        )
        ins_data, err_i = f_i.result()
        hist_data, err_h = f_h.result()
        cal_data, _ = f_c.result()
        live_fc, _ = f_l.result() if f_l is not None else (None, None)

    if err_i is not None or not ins_data:
        render_unavailable_panel("Forecast Data", err_i.message if err_i else "Unavailable")
        return

    t_ins = (ins_data.get("targets") or {}).get(target, {})
    itp = t_ins.get("interpretation", {})
    if itp.get("status") != "ready":
        render_unavailable_panel(f"{target} ({hk})", itp.get("message", "No persisted champion forecast available."))
        return

    fs = itp["forecast_summary"]
    hc = itp["historical_context"]
    unc = itp["uncertainty_context"]
    prov = itp["provenance"]
    pi80 = unc.get("prediction_interval_80", {})
    pi95 = unc.get("prediction_interval_95", {})

    iv80 = format_interval_pair(target, pi80.get("raw_calibrated_lower"), pi80.get("raw_calibrated_upper"))
    display_iv_note = (
        f"Display Floor (>=0): <strong>{iv80['display_text']}</strong>"
        if iv80["has_display_floor"]
        else ("Signed target (unclipped)" if iv80["is_signed"] else "Same as raw (>= 0)")
    )

    live_note = (
        f"Live <code>/uac/forecast</code> verified: <code>{live_fc.get('champion_model')}</code> &rarr; {live_fc.get('point_forecast'):,.2f}"
        if live_fc and live_fc.get("point_forecast") is not None
        else ""
    )

    horizon_kind_badge = (
        badge_html("forecast", f"CALENDAR TARGET +{hv}D -> OBS {fs['expected_observation_timestamp']} (OFFSET +{fs['horizon_cal_days']}D)")
        if ht == "cal"
        else badge_html("forecast", f"OBSERVATION STEP +{hv} -> OBS {fs['expected_observation_timestamp']} (CAL OFFSET +{fs['horizon_cal_days']}D)")
    )
    st.markdown(
        f"""
        <div class="ht-surface-card">
          {badge_html('observed', f"FORECAST ORIGIN: {fs['origin_timestamp']}")} &nbsp; {horizon_kind_badge}
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-top:12px;">
            <div>
              <div class="ht-card-label">Point Forecast ({prov.get('champion_model')})</div>
              <div class="ht-kpi-value">{fs['point_forecast']:,.2f}</div>
              <div class="ht-kpi-sub">Direction: <strong>{fs['forecast_direction']}</strong> ({fs['change_from_latest_observed']:+.2f} vs latest)</div>
            </div>
            <div>
              <div class="ht-card-label">Latest Historical Obs</div>
              <div class="ht-kpi-value">{hc['latest_observed_value']:,.2f}</div>
              <div class="ht-kpi-sub">20-obs mean: {hc['trailing_20_obs_mean']:,.2f} ({fs['change_from_trailing_20obs_mean']:+.2f})</div>
            </div>
            <div>
              <div class="ht-card-label">Raw vs Display 80% Interval</div>
              <div class="ht-kpi-value" style="font-size:1.25rem;">{iv80['raw_text']}</div>
              <div class="ht-kpi-sub">{display_iv_note} · Width: {pi80.get('interval_width', 0):.1f}</div>
            </div>
            <div>
              <div class="ht-card-label">Reliability Index (Non-Prob)</div>
              <div class="ht-kpi-value" style="font-size:1.30rem;">{unc.get('reliability_indicator', 'N/A')} / 100</div>
              <div class="ht-kpi-sub">{unc.get('reliability_band', 'N/A')} · Cal n={unc.get('calibration_sample_size')} · Eval n={unc.get('evaluated_sample_size')}</div>
            </div>
          </div>
          {f'<div class="ht-kpi-sub" style="margin-top:8px;">{live_note}</div>' if live_note else ''}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Dominant Forecast Visualization
    fc_pt = [
        {
            "expected_observation_timestamp": fs["expected_observation_timestamp"],
            "point_forecast": fs["point_forecast"],
            "lower_80": pi80.get("raw_calibrated_lower"),
            "upper_80": pi80.get("raw_calibrated_upper"),
            "lower_95": pi95.get("raw_calibrated_lower"),
            "upper_95": pi95.get("raw_calibrated_upper"),
        }
    ]
    st.plotly_chart(
        build_history_plus_forecast_chart(
            (hist_data or {}).get("observations", []),
            fc_pt,
            TARGET_DISPLAY_NAMES[target],
            use_non_neg_display=clamp_display,
            height=460,
            show_95_band=show_95,
            origin_date=fs["origin_timestamp"],
            target_obs_date=fs["expected_observation_timestamp"],
        ),
        use_container_width=True,
    )

    # Clear Data-Integrity & Uncertainty Interpretation Guide for Non-Technical Readers
    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div class="ht-card-label">HOW TO READ THESE NUMBERS &amp; UNCERTAINTY DISCLOSURE</div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:8px;font-size:0.84rem;color:{p['ink_secondary']};">
            <div><strong>Historical Observation:</strong> Latest actual HHS/CBP agency report ({fs['origin_timestamp']}: {hc['latest_observed_value']:,.1f}).</div>
            <div><strong>Point Forecast:</strong> Champion single estimate for {fs['expected_observation_timestamp']} ({fs['point_forecast']:,.2f}), mapped at +{fs['horizon_cal_days']} calendar days ({hk}).</div>
            <div><strong>Raw vs Display Interval:</strong> Conformal residuals produce raw symmetric bounds (<strong>{iv80['raw_text']}</strong>). For count targets, the display floor stops at 0 while preserving raw model bounds; the imbalance proxy remains signed.</div>
            <div><strong>Small Calibration Sample Disclosure:</strong> Calibrated over <strong>n_cal={unc.get('calibration_sample_size')}</strong> and evaluated over <strong>n_eval={unc.get('evaluated_sample_size')}</strong> out-of-sample origins — historical empirical coverage does NOT guarantee future coverage.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Walk-Forward Out-of-Sample Evaluation Trace + Collapsed Provenance
    h_cal = ((cal_data or {}).get("horizons") or {}).get(hk, {})
    eval_trace = (h_cal.get("coverage_80") or {}).get("evaluated_trace", [])
    c_trace, c_prov = st.columns([1.5, 1.0], gap="medium")
    with c_trace:
        st.subheader(f"Out-of-Sample Conformal Evaluation History ({hk})")
        if eval_trace:
            df_tr = pd.DataFrame(eval_trace)
            fig_bt = go.Figure()
            fig_bt.add_trace(
                go.Scatter(
                    x=list(df_tr["target_timestamp"]) + list(df_tr["target_timestamp"])[::-1],
                    y=list(df_tr["raw_upper"]) + list(df_tr["raw_lower"])[::-1],
                    fill="toself",
                    fillcolor="rgba(32,198,210,0.20)",
                    line={"color": "rgba(0,0,0,0)"},
                    name="Raw 80% Conformal Band",
                    hoverinfo="skip",
                )
            )
            fig_bt.add_trace(go.Scatter(x=df_tr["target_timestamp"], y=df_tr["predicted"], mode="lines+markers", name="OOS Predicted", line={"color": p["teal"]}))
            fig_bt.add_trace(go.Scatter(x=df_tr["target_timestamp"], y=df_tr["actual"], mode="markers+lines", name="Actual Observed", line={"color": p["ivory"], "width": 1.8}))
            fig_bt.update_layout(**plotly_layout_defaults("Walk-Forward Actual vs Predicted & Conformal Bounds", height=340))
            st.plotly_chart(fig_bt, use_container_width=True)
        else:
            st.info("Walk-forward trace unavailable for this horizon.")

    with c_prov:
        st.subheader("Uncertainty & Calibration Warnings")
        for cav in unc.get("reliability_caveats", [])[:3]:
            st.warning(cav)
        with st.expander("Model & Version Provenance", expanded=False):
            st.json(
                {
                    "champion_model": prov.get("champion_model"),
                    "model_version": prov.get("model_version"),
                    "dataset_version": prov.get("dataset_version"),
                    "feature_version": prov.get("feature_version"),
                    "horizon_type": ht,
                    "horizon_value": hv,
                    "actual_calendar_offset_days": fs.get("horizon_cal_days"),
                    "calibration_sample_size": unc.get("calibration_sample_size"),
                    "evaluated_sample_size": unc.get("evaluated_sample_size"),
                    "small_sample_warning": unc.get("small_sample_calibration_warning"),
                }
            )

    render_non_causal_banner()