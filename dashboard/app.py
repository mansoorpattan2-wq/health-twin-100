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
    "01. Executive Overview": ("01 · Executive Overview", executive_overview.render),
    "02. Forecast Explorer": ("02 · Forecast Explorer", forecast_explorer.render),
    "03. ExplainX": ("03 · ExplainX", explainx_view.render),
    "04. Reliability & Model Intelligence": ("04 · Reliability & Models", reliability_intelligence.render),
    "05. Risk, Drift & Regime Monitoring": ("05 · Drift & Regimes", drift_regime_view.render),
    "06. Scenario Simulator": ("06 · Scenario Simulator", scenario_simulator.render),
    "07. Decision Intelligence": ("07 · Decision Intelligence", decision_intelligence_view.render),
    "08. Reports & Administration": ("08 · Reports & Admin", reports_admin.render),
}


def main() -> None:
    st.set_page_config(
        page_title="HealthTwin AI — UAC Mission Control",
        page_icon="HT",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    init_session_state()
    inject_theme_css(reduced_motion=bool(st.session_state.get("reduced_motion", False)))

    cli = build_client()
    user = verify_or_refresh_user(cli)

    if not user:
        render_login_screen(cli)
        return

    role_str = str(user.get("role", "")).upper()
    active_key = st.session_state["active_screen"]

    # Left Sidebar owns ALL 8 navigation items cleanly + preferences
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding:0.15rem 0 0.65rem 0;border-bottom:1px solid rgba(32,198,210,0.20);margin-bottom:0.65rem;">
              <div class="ht-kicker">HHS UAC PROGRAM</div>
              <div style="display:flex;align-items:center;gap:8px;">
                <span class="ht-brand-dot"></span>
                <span style="font-size:1.15rem;font-weight:700;color:#F0EEE6;">HealthTwin AI</span>
              </div>
              <div style="font-size:0.74rem;color:#8699AA;margin-top:4px;">
                <span class="ht-badge ht-badge-forecast">{role_str}</span>
                <span style="margin-left:6px;">{user.get('full_name')}</span>
              </div>
            </div>
            <div class="ht-card-label" style="margin-bottom:6px;">MISSION CONTROL MODULES</div>
            """,
            unsafe_allow_html=True,
        )

        for full_key, (nav_lbl, _) in SCREENS.items():
            is_act = full_key == active_key
            if st.button(
                nav_lbl,
                key=f"side_nav_{full_key}",
                type="primary" if is_act else "secondary",
                use_container_width=True,
            ):
                if not is_act:
                    st.session_state["active_screen"] = full_key
                    st.rerun()

        st.markdown("<hr class='ht-rule'/>", unsafe_allow_html=True)
        st.caption(
            f"Target: **{st.session_state['selected_target']}**\n\n"
            f"Horizon: **{st.session_state['selected_horizon_label']}**"
        )
        st.session_state["reduced_motion"] = st.checkbox(
            "Reduced Motion",
            value=bool(st.session_state.get("reduced_motion", False)),
        )
        sb1, sb2 = st.columns(2, gap="small")
        if sb1.button("Refresh", key="side_refresh_btn", use_container_width=True):
            st.cache_data.clear()
            st.session_state.pop("_scenarios_cache", None)
            st.rerun()
        if sb2.button("Sign Out", key="side_signout_btn", use_container_width=True):
            perform_logout()
            st.rerun()

    # Slim Full-Width Top Command Bar (Refresh & Sign Out live cleanly in Left Sidebar)
    active_label = SCREENS[active_key][0]
    st.markdown(
        f"""
        <div class="ht-cmd-topbar">
          <div class="ht-brand-wrap">
            <span class="ht-brand-dot"></span>
            <div>
              <span style="font-weight:700;font-size:0.96rem;color:#F0EEE6;letter-spacing:0.01em;">HealthTwin AI</span>
              <span style="color:#20C6D2;font-weight:700;font-size:0.76rem;margin-left:8px;">MISSION CONTROL</span>
              <span style="color:#8699AA;font-size:0.74rem;margin-left:10px;">{active_label}</span>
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

    _, render_fn = SCREENS[st.session_state["active_screen"]]
    render_fn(build_client(), user)


if __name__ == "__main__":
    main()
