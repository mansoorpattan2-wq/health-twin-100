"""SCREEN 08 — Executive PDF Reports & System Administration (Phase 0.6)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient
from dashboard.auth import has_role
from dashboard.components import (
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    render_non_causal_banner,
    render_screen_header,
)
from dashboard.views.common import cached_get_champions, resolve_cached_cli_call

REPORT_TYPE_LABELS = {
    "executive": "Executive Decision Brief (All Sections + Scenarios)",
    "forecast_summary": "Multi-Horizon Forecast Summary Report",
    "reliability": "Reliability & Conformal Interval Audit Report",
    "drift_regime": "Drift & Regime Shift Monitoring Report",
    "scenario_comparison": "Hypothetical Scenario Comparison Report",
    "target_focus": "Single-Target Deep-Dive Report",
}


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    render_screen_header(
        "08 · REPORTS & ADMINISTRATION",
        "Executive PDF Reporting & System Posture",
        "Download institutional PDF reports directly from FastAPI and verify authentication, backend readiness, and governance status.",
    )

    tab_rep, tab_adm = st.tabs(["Executive PDF Reports", "Administration & System Health"])

    with tab_rep:
        c1, c2, c3 = st.columns(3)
        with c1:
            r_type = st.selectbox("Report Template", list(REPORT_TYPE_LABELS.keys()), format_func=lambda k: REPORT_TYPE_LABELS[k])
        with c2:
            t_opts = ["All 5 Targets"] + list(TARGET_DISPLAY_NAMES.keys())
            t_pick = st.selectbox("Target Scope", t_opts)
            r_target = None if t_pick == "All 5 Targets" else t_pick
        with c3:
            h_pick = st.selectbox("Primary Horizon", [h[0] for h in HORIZON_OPTIONS], index=4)

        d1, d2 = st.columns(2)
        with d1:
            use_date_filter = st.checkbox("Filter Historical Context Date Range", value=False)
        start_str, end_str = None, None
        if use_date_filter:
            with d2:
                col_ds, col_de = st.columns(2)
                start_str = col_ds.text_input("Start Date (YYYY-MM-DD)", value="2025-01-01")
                end_str = col_de.text_input("End Date (YYYY-MM-DD)", value="2025-12-31")

        if st.button("Generate PDF Report via FastAPI", type="primary", use_container_width=True):
            try:
                with st.spinner("Generating institutional PDF report..."):
                    pdf_bytes = cli.download_pdf_report(
                        report_type=r_type,
                        target=r_target,
                        horizon_key=h_pick,
                        date_start=start_str,
                        date_end=end_str,
                    )
                st.session_state["last_pdf_bytes"] = pdf_bytes
                st.session_state["last_pdf_name"] = f"healthtwin_uac_{r_type}_{r_target or 'all'}_{h_pick}.pdf"
                st.success(f"Generated verified PDF ({len(pdf_bytes):,} bytes).")
            except APIClientError as exc:
                st.error(f"PDF generation failed: {exc.message}")

        if st.session_state.get("last_pdf_bytes"):
            st.download_button(
                label=f"Download {st.session_state.get('last_pdf_name', 'report.pdf')}",
                data=st.session_state["last_pdf_bytes"],
                file_name=st.session_state.get("last_pdf_name", "healthtwin_report.pdf"),
                mime="application/pdf",
                use_container_width=True,
            )

    with tab_adm:
        c_u, c_sys = st.columns(2, gap="medium")
        with c_u:
            st.subheader("Authenticated Session")
            st.json(
                {
                    "email": user.get("email"),
                    "full_name": user.get("full_name"),
                    "role": user.get("role"),
                    "is_active": user.get("is_active"),
                    "role_capabilities": {
                        "read_dashboards_and_pdf": True,
                        "live_explainx_diagnostics_scenarios": has_role(user, "analyst"),
                        "user_and_audit_administration": has_role(user, "administrator"),
                    },
                }
            )
        with c_sys:
            st.subheader("Backend Connectivity & Registry Readiness")
            try:
                with ThreadPoolExecutor(max_workers=4) as pool:
                    f_h = pool.submit(cli.health)
                    f_r = pool.submit(cli.readiness)
                    f_v = pool.submit(cli.version)
                    f_c = pool.submit(resolve_cached_cli_call, cli, cached_get_champions, cli.get_champions)
                    h = f_h.result()
                    r = f_r.result()
                    v = f_v.result()
                    champs = f_c.result()
                st.json(
                    {
                        "health": h,
                        "readiness": r,
                        "version": v,
                        "persisted_uac_champions_count": (champs or {}).get("count"),
                    }
                )
            except APIClientError as exc:
                st.error(f"Backend telemetry unreachable: {exc.message}")

        if has_role(user, "administrator"):
            st.subheader("Administrator Audit Logs (Recent 30)")
            try:
                audits = cli.list_audit_logs(limit=30)
                if audits:
                    st.dataframe(pd.DataFrame(audits), use_container_width=True, hide_index=True)
                users = cli.list_users()
                if users:
                    st.subheader("Registered Users")
                    st.dataframe(pd.DataFrame(users)[["id", "email", "full_name", "role", "is_active", "created_at"]], use_container_width=True, hide_index=True)
            except APIClientError as exc:
                st.warning(f"Admin telemetry error: {exc.message}")
        else:
            st.caption("System user directory and full audit trail require `administrator` role.")

    render_non_causal_banner()
