"""SCREEN 06 — What-If Scenario Simulator (Phase 0.6)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient
from dashboard.auth import has_role
from dashboard.components import (
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    badge_html,
    parse_horizon_label,
    plotly_layout_defaults,
    render_non_causal_banner,
    render_screen_header,
)
from dashboard.theme import PALETTE

SCENARIO_TYPES = [
    "transfer_increase",
    "transfer_decrease",
    "discharge_increase",
    "discharge_decrease",
    "combined_transfer_discharge",
    "custom_percentage",
    "custom_absolute",
]


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    render_screen_header(
        "06 · HYPOTHETICAL SCENARIO SIMULATOR",
        "Operational What-If Exploration & Comparison",
        "Deterministic linear arithmetic exploration over persisted baseline champions. Zero retraining, zero causal claims.",
    )
    st.markdown(
        f"{badge_html('hypothetical', 'HYPOTHETICAL SCENARIO — NOT AN ACTUAL FORECAST')} &nbsp; "
        "<span class='ht-kpi-sub'>Adjusting CBP transfers does NOT directly or causally determine HHS care population.</span>",
        unsafe_allow_html=True,
    )

    can_write = has_role(user, "analyst")
    if not can_write:
        st.info("Authenticated as `viewer` (read-only). You may inspect and compare saved scenarios below; `analyst` role or higher is required to run & save new scenarios.")

    tab_create, tab_saved, tab_cmp = st.tabs(["Build & Save Scenario", "Saved Scenarios Registry", "Compare Scenarios"])

    with tab_create:
        c1, c2, c3 = st.columns(3)
        with c1:
            scen_type = st.selectbox("Scenario Type", SCENARIO_TYPES, key="sc_type")
        with c2:
            if scen_type in {"transfer_increase", "transfer_decrease"}:
                tgt_opts = ["cbp_transfers"]
            elif scen_type in {"discharge_increase", "discharge_decrease"}:
                tgt_opts = ["hhs_discharges"]
            elif scen_type == "combined_transfer_discharge":
                tgt_opts = ["transfer_discharge_imbalance_proxy"]
            else:
                tgt_opts = list(TARGET_DISPLAY_NAMES.keys())
            b_target = st.selectbox("Baseline Target", tgt_opts, format_func=lambda k: f"{TARGET_DISPLAY_NAMES[k]} ({k})", key="sc_tgt")
        with c3:
            h_labels = [h[3] for h in HORIZON_OPTIONS]
            h_lbl = st.selectbox("Horizon", h_labels, index=4, key="sc_hor")
        hk, ht, hv = parse_horizon_label(h_lbl)

        with st.form("ht_scenario_form", clear_on_submit=False):
            sc_name = st.text_input("Scenario Name", value=f"{scen_type} ({hk})", key="sc_name")
            sc_desc = st.text_input("Assumptions & Description", value="Operational sensitivity planning check", key="sc_desc")
            dur = st.slider("Assumed Observation Duration (obs)", min_value=1, max_value=30, value=5, key="sc_dur")

            adj_pct, adj_abs = None, None
            tr_pct, dis_pct = None, None
            if scen_type == "combined_transfer_discharge":
                cc1, cc2 = st.columns(2)
                with cc1:
                    tr_pct = st.number_input("CBP Transfers Adjustment (%)", min_value=-95.0, max_value=500.0, value=25.0, step=5.0)
                with cc2:
                    dis_pct = st.number_input("HHS Discharges Adjustment (%)", min_value=-95.0, max_value=500.0, value=-20.0, step=5.0)
            elif scen_type == "custom_absolute":
                adj_abs = st.number_input("Absolute Adjustment (Children)", min_value=-10000.0, max_value=10000.0, value=100.0, step=10.0)
            else:
                default_v = -20.0 if "decrease" in scen_type else 20.0
                adj_pct = st.number_input("Percentage Adjustment (%)", min_value=-95.0, max_value=500.0, value=default_v, step=5.0)

            submit = st.form_submit_button(
                "Run & Persist Hypothetical Scenario",
                type="primary",
                disabled=not can_write,
                use_container_width=True,
            )

        if submit and can_write:
            payload = {
                "scenario_type": scen_type,
                "name": sc_name.strip() or f"{scen_type}_{hk}",
                "baseline_target": b_target,
                "horizon_type": ht,
                "horizon_value": hv,
                "duration_obs": int(dur),
                "description": sc_desc,
                "adjustment_percentage": adj_pct,
                "absolute_adjustment": adj_abs,
                "transfer_adjustment_percentage": tr_pct,
                "discharge_adjustment_percentage": dis_pct,
            }
            try:
                res = cli.create_scenario(payload)
                st.session_state["last_scenario_id"] = res["scenario_id"]
                st.success(f"Scenario persisted (`{res['scenario_id']}`) under `HYPOTHETICAL SCENARIO — NOT AN ACTUAL FORECAST`.")
                bf = res["baseline_forecast"]
                ho = res["hypothetical_output"]
                k1, k2, k3 = st.columns(3)
                k1.metric("Baseline Forecast", f"{bf['point_forecast']:,.2f}")
                k2.metric("Hypothetical Output", f"{ho['adjusted_indicator']:,.2f}", delta=f"{ho['absolute_difference']:+,.2f}")
                k3.metric("Relative Change", f"{ho['percentage_difference']:+.2f}%" if ho.get("percentage_difference") is not None else "N/A")
                st.markdown(f"**Calculation Formula:** `{res['calculation_explanation']}`")
                st.caption(f"Provenance: {res['provenance']} | Reliability Warnings: {res['uncertainty_and_reliability'].get('reliability_warnings')}")
            except APIClientError as exc:
                st.error(f"Validation / execution rejected: {exc.message}")

    with tab_saved:
        try:
            saved = cli.list_scenarios(limit=100).get("scenarios", [])
        except APIClientError as exc:
            st.error(exc.message)
            saved = []

        if not saved:
            st.info("No saved scenarios in the database yet.")
        else:
            df_s = pd.DataFrame(saved)
            st.dataframe(df_s, use_container_width=True, hide_index=True)
            sel_id = st.selectbox("Inspect Saved Scenario Details", [s["scenario_id"] for s in saved], key="sc_inspect_id")
            if sel_id:
                try:
                    full_sc = cli.get_scenario(sel_id)
                    st.json(full_sc)
                except APIClientError as exc:
                    st.error(exc.message)

    with tab_cmp:
        try:
            saved_list = cli.list_scenarios(limit=100).get("scenarios", [])
        except APIClientError:
            saved_list = []

        if len(saved_list) < 1:
            st.info("Create at least 1 saved scenario (or `analyst` permission) to run side-by-side comparison.")
        else:
            opts = {f"{s['scenario_name']} ({s['scenario_id']}, {s['target']} {s['horizon_key']})": s["scenario_id"] for s in saved_list}
            picked = st.multiselect("Select Scenarios to Compare (max 10)", list(opts.keys()), default=list(opts.keys())[: min(3, len(opts))])
            if st.button("Compare Selected Scenarios", type="primary", disabled=(not can_write or not picked)):
                try:
                    cmp_out = cli.compare_scenarios({"scenario_ids": [opts[p] for p in picked]})
                    st.session_state["last_comparison"] = cmp_out
                except APIClientError as exc:
                    st.error(exc.message)

            cmp_out = st.session_state.get("last_comparison")
            if cmp_out:
                st.info(cmp_out["ranking_policy"])
                df_bvs = pd.DataFrame(cmp_out["baseline_vs_scenario"])
                fig_c = go.Figure()
                fig_c.add_trace(go.Bar(name="Baseline Forecast", x=df_bvs["scenario_name"], y=df_bvs["baseline_value"], marker_color=PALETTE["teal"]))
                fig_c.add_trace(go.Bar(name="Hypothetical Scenario", x=df_bvs["scenario_name"], y=df_bvs["hypothetical_value"], marker_color=PALETTE["amber"]))
                fig_c.update_layout(barmode="group", **plotly_layout_defaults("Baseline vs Hypothetical Scenarios (NOT Model Forecasts)", height=340))
                st.plotly_chart(fig_c, use_container_width=True)
                st.dataframe(df_bvs, use_container_width=True, hide_index=True)
                st.dataframe(pd.DataFrame(cmp_out["scenario_to_scenario_comparison"]), use_container_width=True, hide_index=True)

    render_non_causal_banner()
