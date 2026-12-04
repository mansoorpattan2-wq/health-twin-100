"""
HealthTwin AI — Institutional Operational Intelligence Terminal (Phase 0.6 Refined).

Run via:
    streamlit run dashboard/app.py
with FastAPI running on HEALTHTWIN_API_URL (default http://127.0.0.1:8000).
"""

from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

import streamlit as st

from dashboard.auth import (
    build_client,
    init_session_state,
    perform_logout,
    render_login_screen,
    verify_or_refresh_user,
)
from dashboard.theme import inject_theme_css
from dashboard.views import (
    decision_intelligence_view,
    drift_regime_view,
    executive_overview,
    explainx_view,
    forecast_explorer,
    reliability_intelligence,
    reports_admin,
    scenario_simulator,
)

SCREENS = {
    "01. Executive Overview": ("01 Terminal", executive_overview.render),
    "02. Forecast Explorer": ("02 Forecast", forecast_explorer.render),
    "03. ExplainX": ("03 ExplainX", explainx_view.render),
    "04. Reliability & Model Intelligence": ("04 Reliability", reliability_intelligence.render),
    "05. Risk, Drift & Regime Monitoring": ("05 Drift & Regimes", drift_regime_view.render),
    "06. Scenario Simulator": ("06 Simulator", scenario_simulator.render),
    "07. Decision Intelligence": ("07 Decision Intel", decision_intelligence_view.render),
    "08. Reports & Administration": ("08 Reports", reports_admin.render),
}


def main() -> None:
    st.set_page_config(
        page_title="HealthTwin AI — UAC Mission Control",
        page_icon="HT",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    init_session_state()
    inject_theme_css(reduced_motion=bool(st.session_state.get("reduced_motion", False)))

    cli = build_client()
    user = verify_or_refresh_user(cli)

    if not user:
        render_login_screen(cli)
        return

    # Optional slim sidebar for accessibility & session utilities (top pills own active_screen)
    with st.sidebar:
        st.markdown(
            """
            <div style="padding:0.2rem 0 0.6rem 0;border-bottom:1px solid rgba(134,153,170,0.22);margin-bottom:0.7rem;">
              <div class="ht-kicker">HHS UAC PROGRAM</div>
              <div style="font-size:1.15rem;font-weight:700;color:#F0EEE6;">HealthTwin AI</div>
              <div style="font-size:0.74rem;color:#8699AA;">Terminal Preferences</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(f"Active Screen: **{st.session_state['active_screen']}**")
        st.session_state["reduced_motion"] = st.checkbox("Reduced Motion", value=bool(st.session_state.get("reduced_motion", False)))
        if st.button("Clear Cache & Refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        if st.button("Sign Out", use_container_width=True):
            perform_logout()
            st.rerun()

    # Top Horizontal Mission Control Command Header + Pill Bar
    role_str = str(user.get("role", "")).upper()
    c_brand, c_actions = st.columns([3.8, 1.3])
    with c_brand:
        st.markdown(
            f"""
            <div class="ht-cmd-topbar">
              <div class="ht-brand-wrap">
                <span class="ht-brand-dot"></span>
                <div>
                  <span style="font-weight:700;font-size:0.98rem;color:#F0EEE6;letter-spacing:0.01em;">HealthTwin AI</span>
                  <span style="color:#20C6D2;font-weight:700;font-size:0.78rem;margin-left:8px;">MISSION CONTROL</span>
                  <span style="color:#8699AA;font-size:0.74rem;margin-left:10px;">U.S. HHS UAC Care Load &amp; Placement Forecasting</span>
                </div>
              </div>
              <div style="font-size:0.74rem;color:#C9D2DB;">
                <span class="ht-badge ht-badge-forecast">{role_str}</span>
                <span style="margin-left:6px;color:#8699AA;">{user.get('full_name')}</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c_actions:
        b_ref, b_out = st.columns(2, gap="small")
        if b_ref.button("Refresh", key="top_refresh_btn", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        if b_out.button("Sign Out", key="top_signout_btn", use_container_width=True):
            perform_logout()
            st.rerun()

    # Horizontal 8-Screen Terminal Pill Navigation
    nav_cols = st.columns(len(SCREENS), gap="small")
    active_key = st.session_state["active_screen"]
    for col, (full_key, (short_lbl, _)) in zip(nav_cols, SCREENS.items()):
        is_act = full_key == active_key
        if col.button(
            short_lbl,
            key=f"top_nav_{full_key}",
            type="primary" if is_act else "secondary",
            use_container_width=True,
        ):
            if not is_act:
                st.session_state["active_screen"] = full_key
                st.rerun()

    _, render_fn = SCREENS[st.session_state["active_screen"]]
    render_fn(build_client(), user)


if __name__ == "__main__":
    main()
