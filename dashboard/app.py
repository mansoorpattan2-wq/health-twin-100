"""
HealthTwin AI — Institutional Operational Intelligence Dashboard (Phase 0.6).

Run via:
    streamlit run dashboard/app.py
with FastAPI running on HEALTHTWIN_API_URL (default http://127.0.0.1:8000).
"""

from __future__ import annotations

import sys
from pathlib import Path

# Ensure project root is importable when launched via `streamlit run dashboard/app.py`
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
    "01. Executive Overview": executive_overview.render,
    "02. Forecast Explorer": forecast_explorer.render,
    "03. ExplainX": explainx_view.render,
    "04. Reliability & Model Intelligence": reliability_intelligence.render,
    "05. Risk, Drift & Regime Monitoring": drift_regime_view.render,
    "06. Scenario Simulator": scenario_simulator.render,
    "07. Decision Intelligence": decision_intelligence_view.render,
    "08. Reports & Administration": reports_admin.render,
}


def main() -> None:
    st.set_page_config(
        page_title="HealthTwin AI — Operational Intelligence",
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

    with st.sidebar:
        st.markdown(
            """
            <div style="padding:0.2rem 0 0.7rem 0;border-bottom:1px solid rgba(132,147,161,0.22);margin-bottom:0.8rem;">
              <div class="ht-kicker">HHS UAC PROGRAM</div>
              <div style="font-size:1.25rem;font-weight:700;color:#E9E7DF;">HealthTwin AI</div>
              <div style="font-size:0.76rem;color:#8493A1;">Operational Planning Terminal</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        nav_keys = list(SCREENS.keys())
        cur_idx = nav_keys.index(st.session_state["active_screen"]) if st.session_state["active_screen"] in nav_keys else 0
        chosen = st.radio("Navigation", nav_keys, index=cur_idx, key="ht_nav_radio", label_visibility="collapsed")
        st.session_state["active_screen"] = chosen

        st.markdown("<hr class='ht-rule'/>", unsafe_allow_html=True)
        st.caption(f"Signed in: **{user.get('full_name')}**")
        st.caption(f"Role: `{str(user.get('role', '')).upper()}`")
        st.session_state["reduced_motion"] = st.checkbox("Reduced Motion", value=bool(st.session_state.get("reduced_motion", False)))
        col_r, col_o = st.columns(2)
        if col_r.button("Refresh", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        if col_o.button("Sign Out", use_container_width=True):
            perform_logout()
            st.rerun()

    render_fn = SCREENS[st.session_state["active_screen"]]
    render_fn(build_client(), user)


if __name__ == "__main__":
    main()
