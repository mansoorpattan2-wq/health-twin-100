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

AUTH_VERIFY_TTL_DEV_SECONDS = 20.0
AUTH_VERIFY_TTL_PROD_SECONDS = 20.0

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
        "auth_backend_env": "development",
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
    """Validate current JWT against /api/v1/users/me; strict immediate check in production."""
    tok = st.session_state.get("auth_access_token")
    if not tok:
        return None
    cached_user = st.session_state.get("auth_user")
    verified_tok = st.session_state.get("auth_verified_tok")
    verified_at = float(st.session_state.get("auth_verified_at") or 0.0)
    env_name = str(st.session_state.get("auth_backend_env") or "development").lower()
    ttl = AUTH_VERIFY_TTL_PROD_SECONDS if env_name == "production" else AUTH_VERIFY_TTL_DEV_SECONDS
    if (
        ttl > 0.0
        and cached_user is not None
        and verified_tok == tok
        and (time.monotonic() - verified_at) < ttl
    ):
        return cached_user
    try:
        profile = cli.get_me()
        st.session_state["auth_user"] = profile
        st.session_state["auth_verified_tok"] = st.session_state.get("auth_access_token")
        st.session_state["auth_verified_at"] = time.monotonic()
        return profile
    except APIClientError as exc:
        if exc.status_code in (401, 403):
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


def _complete_session(tok: dict) -> None:
    st.session_state["auth_access_token"] = tok["access_token"]
    st.session_state["auth_refresh_token"] = tok.get("refresh_token")
    authed_cli = build_client()
    st.session_state["auth_user"] = authed_cli.get_me()
    st.session_state["auth_verified_tok"] = tok["access_token"]
    st.session_state["auth_verified_at"] = time.monotonic()
    st.rerun()


def _perform_login(cli: HealthTwinAPIClient, email: str, password: str) -> None:
    tok = cli.login(email.strip(), password)
    _complete_session(tok)


def _perform_firebase_login(cli: HealthTwinAPIClient, email: str, password: str) -> None:
    tok = cli.firebase_login(email.strip(), password)
    _complete_session(tok)


def _perform_firebase_exchange(cli: HealthTwinAPIClient, id_token: str) -> None:
    tok = cli.firebase_exchange(id_token.strip())
    _complete_session(tok)


def _perform_demo_session(cli: HealthTwinAPIClient, role: str) -> None:
    tok = cli.demo_session(role=role)
    _complete_session(tok)


def _fetch_login_probe_uncached(cli: HealthTwinAPIClient) -> dict:
    with ThreadPoolExecutor(max_workers=5) as pool:
        f_h = pool.submit(cli.health)
        f_r = pool.submit(cli.readiness)
        f_v = pool.submit(cli.version)
        f_fb = pool.submit(cli.firebase_config)
        f_dm = pool.submit(cli.demo_config)
        h_stat = f_h.result()
        r_stat = f_r.result()
        try:
            backend_env = str(f_v.result().get("environment", "development")).lower()
        except APIClientError:
            backend_env = "development"
        try:
            fb_cfg = f_fb.result()
        except APIClientError:
            fb_cfg = {"enabled": False}
        try:
            dm_cfg = f_dm.result()
        except APIClientError:
            dm_cfg = {"enabled": False, "roles": []}
    return {
        "health": h_stat,
        "readiness": r_stat,
        "environment": backend_env,
        "firebase": fb_cfg,
        "demo": dm_cfg,
    }


@st.cache_data(ttl=25, show_spinner=False)
def _fetch_login_probe_cached(base_url: str) -> dict:
    return _fetch_login_probe_uncached(HealthTwinAPIClient(base_url=base_url))


def render_login_screen(cli: HealthTwinAPIClient) -> None:
    """Institutional editorial authentication screen with Firebase Auth + strict viewer-only public registration."""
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

    try:
        probe = (
            _fetch_login_probe_cached(cli.base_url)
            if type(cli) is HealthTwinAPIClient and cli._transport is None
            else _fetch_login_probe_uncached(cli)
        )
        h_stat = probe["health"]
        r_stat = probe["readiness"]
        status_txt = f"ONLINE (<code>{h_stat.get('status', 'ok')}</code>) — ML Registry Ready: <code>{r_stat.get('ready')}</code>"
        backend_env = probe["environment"]
        fb_cfg = probe["firebase"]
        public_demo_cfg = probe["demo"]
    except APIClientError as exc:
        status_txt = f"OFFLINE / WAKING — {exc.message}"
        backend_env = "development"
        fb_cfg = {"enabled": False}
        public_demo_cfg = {"enabled": False, "roles": []}
    st.session_state["auth_backend_env"] = backend_env

    fb_enabled = bool(fb_cfg.get("enabled"))
    fb_pw_enabled = bool(fb_enabled and fb_cfg.get("web_api_key_configured"))
    fb_status_txt = (
        f"CONNECTED (<code>{fb_cfg.get('project_id')}</code>)"
        if fb_enabled
        else "Local Institutional JWT Only"
    )

    col_info, col_form = st.columns([1.15, 1.0], gap="large")
    with col_info:
        st.markdown(
            f"""
            <div class="ht-surface-card">
              <div class="ht-card-label">SYSTEM POSTURE</div>
              <div class="ht-body-text" style="margin-top:6px;">
                <strong>Backend Connectivity:</strong> {status_txt}<br/>
                <strong>Authentication Provider:</strong> Firebase Auth: {fb_status_txt}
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
            use_firebase_pw = False
            if fb_enabled:
                providers = ["Firebase Auth (" + str(fb_cfg.get("project_id")) + ")", "Local Institutional Auth"]
                picked_provider = st.radio(
                    "Authentication Method",
                    providers,
                    index=0 if fb_pw_enabled else 1,
                    horizontal=True,
                    key="auth_provider_sel",
                )
                use_firebase_pw = picked_provider.startswith("Firebase") and fb_pw_enabled

            with st.form("ht_login_form", clear_on_submit=False):
                email = st.text_input("Email Address", placeholder="analyst@agency.gov")
                password = st.text_input("Password", type="password", placeholder="Enter password")
                btn_lbl_submit = "Sign In with Firebase" if use_firebase_pw else "Authenticate Session"
                submitted = st.form_submit_button(btn_lbl_submit, use_container_width=True, type="primary")
                if submitted:
                    if not email.strip() or not password:
                        st.error("Both email and password are required.")
                    else:
                        try:
                            if use_firebase_pw:
                                _perform_firebase_login(cli, email, password)
                            else:
                                _perform_login(cli, email, password)
                        except APIClientError as exc:
                            st.error(f"Authentication failed: {exc.message}")

            if fb_enabled:
                with st.expander("Sign in with Firebase ID Token", expanded=False):
                    st.caption(f"Verify a Firebase client ID token issued by project `{fb_cfg.get('project_id')}`.")
                    with st.form("ht_fb_token_form", clear_on_submit=True):
                        fb_id_tok = st.text_input("Firebase ID Token", type="password", placeholder="eyJhbGciOiJSUzI1NiIs...")
                        fb_tok_sub = st.form_submit_button("Verify Firebase Token", use_container_width=True)
                        if fb_tok_sub:
                            if len(fb_id_tok.strip()) < 20:
                                st.warning("Paste a valid Firebase ID token.")
                            else:
                                try:
                                    _perform_firebase_exchange(cli, fb_id_tok)
                                except APIClientError as exc:
                                    st.error(f"Firebase token verification failed: {exc.message}")

            # Optional one-click local dev demo login buttons (requires real backend JWT exchange; never active if disabled or in production)
            demo_cfg = _read_demo_settings()
            demo_pw = demo_cfg.get("HEALTHTWIN_DEMO_PASSWORD", "")
            demo_enabled = demo_cfg.get("HEALTHTWIN_DEMO_LOGIN_ENABLED", "false").lower() == "true"
            local_demo_active = bool(demo_enabled and demo_pw and backend_env != "production")

            if local_demo_active:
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
            else:
                # One-click Sandbox Demo Access (strictly scoped to viewer & analyst; zero admin exposure)
                public_roles = [r for r in (public_demo_cfg.get("roles") or []) if r in ("viewer", "analyst")]
                if public_demo_cfg.get("enabled") and public_roles:
                    st.markdown("<hr class='ht-rule'/>", unsafe_allow_html=True)
                    st.caption("One-Click Demo Access (scoped Viewer or 8-module Analyst sandbox session):")
                    cols = st.columns(len(public_roles))
                    for idx, r_name in enumerate(public_roles):
                        lbl = "Demo Viewer" if r_name == "viewer" else "Demo Analyst"
                        if cols[idx].button(lbl, key=f"btn_public_demo_{r_name}", use_container_width=True):
                            try:
                                _perform_demo_session(cli, r_name)
                            except APIClientError as exc:
                                st.error(f"Demo login failed ({r_name}): {exc.message}")

        with tab_reg:
            reg_provider_msg = (
                f"Creates a read-only `viewer` account in Firebase Auth (`{fb_cfg.get('project_id')}`) and HealthTwin RBAC."
                if fb_pw_enabled
                else "Public registration creates read-only `viewer` accounts. Elevated roles require administrator approval."
            )
            st.caption(reg_provider_msg)
            with st.form("ht_register_form", clear_on_submit=True):
                r_name = st.text_input("Full Name", placeholder="Jordan Rivera")
                r_email = st.text_input("Email", placeholder="viewer@agency.gov")
                r_pw = st.text_input("Password (8+ chars, letters + numbers)", type="password")
                reg_sub = st.form_submit_button(
                    "Register Viewer Account (Firebase)" if fb_pw_enabled else "Create Viewer Account",
                    use_container_width=True,
                )
                if reg_sub:
                    if not r_name.strip() or not r_email.strip() or len(r_pw) < 8:
                        st.warning("Provide full name, valid email, and at least an 8-character password.")
                    else:
                        try:
                            if fb_pw_enabled:
                                cli.firebase_register(r_email.strip(), r_pw, r_name.strip())
                                st.success("Firebase & RBAC viewer account registered cleanly. Sign in with Firebase on the Sign In tab.")
                            else:
                                cli.register_viewer(r_email.strip(), r_pw, r_name.strip())
                                st.success("Viewer account registered cleanly. Sign in on the Sign In tab.")
                        except APIClientError as exc:
                            st.error(f"Registration failed: {exc.message}")
