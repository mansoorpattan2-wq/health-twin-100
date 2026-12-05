"""
Session Authentication & Role-Aware Access Helpers for HealthTwin AI Dashboard (Phase 0.6).

Preserves backend JWT/RBAC authority strictly; stores only ephemeral session state tokens
and validated user profile metadata (never plaintext passwords or secrets).
"""

from __future__ import annotations

import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import streamlit as st

from dashboard.api_client import APIClientError, HealthTwinAPIClient

AUTH_VERIFY_TTL_SECONDS = 120.0

ROLE_RANK = {
    "viewer": 0,
    "analyst": 1,
    "healthcare_manager": 2,
    "administrator": 3,
}


def init_session_state() -> None:
    defaults = {
        "auth_access_token": None,
        "auth_refresh_token": None,
        "auth_user": None,
        "auth_verified_tok": None,
        "auth_verified_at": 0.0,
        "active_screen": "01. Executive Overview",
        "selected_target": "hhs_care_population",
        "selected_horizon_label": "cal_7d (7 Calendar Days)",
        "dark_mode": True,
        "reduced_motion": False,
        "last_scenario_id": None,
        "last_comparison": None,
        "scenario_form_cache": {},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def has_role(user: dict | None, minimum_role: str) -> bool:
    if not user:
        return False
    actual = ROLE_RANK.get(str(user.get("role", "")).lower(), -1)
    required = ROLE_RANK.get(minimum_role.lower(), 99)
    return actual >= required


def _update_tokens(new_access: str, new_refresh: str) -> None:
    st.session_state["auth_access_token"] = new_access
    st.session_state["auth_refresh_token"] = new_refresh
    st.session_state["auth_verified_at"] = 0.0


def build_client() -> HealthTwinAPIClient:
    return HealthTwinAPIClient(
        access_token=st.session_state.get("auth_access_token"),
        refresh_token=st.session_state.get("auth_refresh_token"),
        on_token_refresh=_update_tokens,
    )


def perform_logout() -> None:
    try:
        cli = build_client()
        cli.logout()
    except Exception:
        pass
    st.session_state["auth_access_token"] = None
    st.session_state["auth_refresh_token"] = None
    st.session_state["auth_user"] = None
    st.session_state["auth_verified_tok"] = None
    st.session_state["auth_verified_at"] = 0.0
    st.session_state["active_screen"] = "01. Executive Overview"
    st.session_state.pop("_scenarios_cache", None)


def verify_or_refresh_user(cli: HealthTwinAPIClient) -> dict | None:
    """Validate current JWT against /api/v1/users/me with TTL caching to eliminate per-click latency."""
    tok = st.session_state.get("auth_access_token")
    if not tok:
        return None
    cached_user = st.session_state.get("auth_user")
    verified_tok = st.session_state.get("auth_verified_tok")
    verified_at = float(st.session_state.get("auth_verified_at") or 0.0)
    if (
        cached_user is not None
        and verified_tok == tok
        and (time.monotonic() - verified_at) < AUTH_VERIFY_TTL_SECONDS
    ):
        return cached_user
    try:
        profile = cli.get_me()
        st.session_state["auth_user"] = profile
        st.session_state["auth_verified_tok"] = st.session_state.get("auth_access_token")
        st.session_state["auth_verified_at"] = time.monotonic()
        return profile
    except APIClientError as exc:
        if exc.status_code == 401:
            st.session_state["auth_access_token"] = None
            st.session_state["auth_refresh_token"] = None
            st.session_state["auth_user"] = None
            st.session_state["auth_verified_tok"] = None
            st.session_state["auth_verified_at"] = 0.0
            return None
        return st.session_state.get("auth_user")


def _read_demo_settings() -> dict[str, str]:
    """Read local development demo credentials strictly from env vars or gitignored .env (never source code)."""
    cfg = dict(os.environ)
    env_file = Path(__file__).resolve().parents[1] / ".env"
    if env_file.exists():
        for raw_line in env_file.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            cfg.setdefault(k.strip(), v.strip())
    return cfg


def _perform_login(cli: HealthTwinAPIClient, email: str, password: str) -> None:
    tok = cli.login(email.strip(), password)
    st.session_state["auth_access_token"] = tok["access_token"]
    st.session_state["auth_refresh_token"] = tok.get("refresh_token")
    authed_cli = build_client()
    st.session_state["auth_user"] = authed_cli.get_me()
    st.session_state["auth_verified_tok"] = tok["access_token"]
    st.session_state["auth_verified_at"] = time.monotonic()
    st.rerun()


def render_login_screen(cli: HealthTwinAPIClient) -> None:
    """Institutional editorial authentication screen with strict viewer-only public registration."""
    st.markdown(
        """
        <div class="ht-login-wrap">
          <div class="ht-kicker">U.S. HHS UNACCOMPANIED ALIEN CHILDREN PROGRAM</div>
          <h1 class="ht-hero-title">HealthTwin AI</h1>
          <p class="ht-hero-sub">
            Predictive Forecasting of Care Load &amp; Placement Demand — Operational Planning &amp; Decision Intelligence
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with ThreadPoolExecutor(max_workers=3) as pool:
        f_h = pool.submit(cli.health)
        f_r = pool.submit(cli.readiness)
        f_v = pool.submit(cli.version)
        try:
            h_stat = f_h.result()
            r_stat = f_r.result()
            status_txt = f"ONLINE (<code>{h_stat.get('status', 'ok')}</code>) — ML Registry Ready: <code>{r_stat.get('ready')}</code>"
        except APIClientError as exc:
            status_txt = f"OFFLINE / UNREACHABLE — {exc.message}"
        try:
            backend_env = str(f_v.result().get("environment", "development")).lower()
        except APIClientError:
            backend_env = "development"

    col_info, col_form = st.columns([1.15, 1.0], gap="large")
    with col_info:
        st.markdown(
            f"""
            <div class="ht-surface-card">
              <div class="ht-card-label">SYSTEM POSTURE</div>
              <div class="ht-body-text" style="margin-top:6px;">
                <strong>Backend Connectivity:</strong> {status_txt}
              </div>
              <hr class="ht-rule"/>
              <div class="ht-card-label">GOVERNANCE BOUNDARIES</div>
              <ul class="ht-clean-list">
                <li><strong>Aggregated Program Data Only:</strong> Forecasts HHS care population, HHS discharges, CBP custody, CBP transfers, and imbalance proxy.</li>
                <li><strong>Non-Clinical &amp; Non-Individual:</strong> Zero child-level risk scores, clinical diagnoses, or PII.</li>
                <li><strong>Scenario Transparency:</strong> Hypothetical arithmetic exploration does not alter champion forecasts or claim causal effects.</li>
                <li><strong>Role Enforcement:</strong> Enforced server-side via JWT + RBAC (<code>viewer</code>, <code>analyst</code>, <code>healthcare_manager</code>, <code>administrator</code>).</li>
              </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_form:
        tab_login, tab_reg = st.tabs(["Sign In", "Register (Viewer)"])
        with tab_login:
            with st.form("ht_login_form", clear_on_submit=False):
                email = st.text_input("Institutional Email", placeholder="analyst@agency.gov")
                password = st.text_input("Password", type="password", placeholder="Enter password")
                submitted = st.form_submit_button("Authenticate Session", use_container_width=True, type="primary")
                if submitted:
                    if not email.strip() or not password:
                        st.error("Both email and password are required.")
                    else:
                        try:
                            _perform_login(cli, email, password)
                        except APIClientError as exc:
                            st.error(f"Authentication failed: {exc.message}")

            # Optional one-click local dev demo login buttons (requires real backend JWT exchange; never active if disabled or in production)
            demo_cfg = _read_demo_settings()
            demo_pw = demo_cfg.get("HEALTHTWIN_DEMO_PASSWORD", "")
            demo_enabled = demo_cfg.get("HEALTHTWIN_DEMO_LOGIN_ENABLED", "false").lower() == "true"

            if demo_enabled and demo_pw and backend_env != "production":
                st.markdown("<hr class='ht-rule'/>", unsafe_allow_html=True)
                st.caption("Local Development Quick Demo Login (authenticates cleanly via backend JWT):")
                d1, d2, d3 = st.columns(3)
                demo_roles = [
                    (d1, "Demo Viewer", demo_cfg.get("HEALTHTWIN_DEMO_VIEWER_EMAIL", "viewer@local.dev")),
                    (d2, "Demo Analyst", demo_cfg.get("HEALTHTWIN_DEMO_ANALYST_EMAIL", "analyst@local.dev")),
                    (d3, "Demo Admin", demo_cfg.get("HEALTHTWIN_DEMO_ADMIN_EMAIL", "admin@local.dev")),
                ]
                for col, btn_lbl, d_email in demo_roles:
                    if col.button(btn_lbl, key=f"btn_{btn_lbl}", use_container_width=True):
                        try:
                            _perform_login(cli, d_email, demo_pw)
                        except APIClientError as exc:
                            st.error(f"Demo login failed ({d_email}): {exc.message}")

        with tab_reg:
            st.caption("Public registration creates read-only `viewer` accounts. Elevated roles require administrator approval.")
            with st.form("ht_register_form", clear_on_submit=True):
                r_name = st.text_input("Full Name", placeholder="Jordan Rivera")
                r_email = st.text_input("Email", placeholder="viewer@agency.gov")
                r_pw = st.text_input("Password (8+ chars)", type="password")
                reg_sub = st.form_submit_button("Create Viewer Account", use_container_width=True)
                if reg_sub:
                    if not r_name.strip() or not r_email.strip() or len(r_pw) < 8:
                        st.warning("Provide full name, valid email, and at least an 8-character password.")
                    else:
                        try:
                            cli.register_viewer(r_email.strip(), r_pw, r_name.strip())
                            st.success("Viewer account registered cleanly. Sign in on the Sign In tab.")
                        except APIClientError as exc:
                            st.error(f"Registration failed: {exc.message}")
