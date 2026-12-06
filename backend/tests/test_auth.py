def test_register_and_login(client):
    r = client.post("/api/v1/auth/register", json={"email": "a@x.com", "password": "pass1234", "full_name": "A", "role": "viewer"})
    assert r.status_code == 201
    r = client.post("/api/v1/auth/login", json={"email": "a@x.com", "password": "pass1234"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_duplicate_registration_rejected(client):
    client.post("/api/v1/auth/register", json={"email": "a@x.com", "password": "pass1234", "full_name": "A"})
    r = client.post("/api/v1/auth/register", json={"email": "a@x.com", "password": "pass1234", "full_name": "A"})
    assert r.status_code == 400


def test_weak_password_rejected(client):
    r = client.post("/api/v1/auth/register", json={"email": "a@x.com", "password": "1234567", "full_name": "A"})
    assert r.status_code == 422  # pydantic min_length=8 catches this first


def test_login_wrong_password(client):
    client.post("/api/v1/auth/register", json={"email": "a@x.com", "password": "pass1234", "full_name": "A"})
    r = client.post("/api/v1/auth/login", json={"email": "a@x.com", "password": "wrongpass1"})
    assert r.status_code == 401


def test_refresh_token_flow(client):
    client.post("/api/v1/auth/register", json={"email": "a@x.com", "password": "pass1234", "full_name": "A"})
    login = client.post("/api/v1/auth/login", json={"email": "a@x.com", "password": "pass1234"})
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": login.json()["refresh_token"]})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_access_token_cannot_be_used_as_refresh(client):
    client.post("/api/v1/auth/register", json={"email": "a@x.com", "password": "pass1234", "full_name": "A"})
    login = client.post("/api/v1/auth/login", json={"email": "a@x.com", "password": "pass1234"})
    r = client.post("/api/v1/auth/refresh", json={"refresh_token": login.json()["access_token"]})
    assert r.status_code == 401


def test_protected_route_requires_token(client):
    r = client.get("/api/v1/users/me")
    assert r.status_code == 401


def test_admin_only_route_blocks_viewer(client, viewer_headers):
    r = client.get("/api/v1/users", headers=viewer_headers)
    assert r.status_code == 403


def test_admin_only_route_allows_admin(client, admin_headers):
    r = client.get("/api/v1/users", headers=admin_headers)
    assert r.status_code == 200


def test_admin_can_assign_role(client, admin_headers, viewer_headers):
    r = client.put("/api/v1/users/viewer@x.com/role", json={"role": "analyst"}, headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["role"] == "analyst"


def test_change_password(client, viewer_headers):
    r = client.post("/api/v1/users/me/change-password", json={"old_password": "viewerpass123", "new_password": "newpass456"}, headers=viewer_headers)
    assert r.status_code == 204
    r = client.post("/api/v1/auth/login", json={"email": "viewer@x.com", "password": "newpass456"})
    assert r.status_code == 200


def test_public_register_defaults_to_viewer(client):
    r = client.post("/api/v1/auth/register", json={"email": "default@x.com", "password": "pass1234", "full_name": "Default"})
    assert r.status_code == 201
    assert r.json()["role"] == "viewer"


def test_public_register_rejects_administrator_escalation(client):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "attacker@x.com", "password": "pass1234", "full_name": "Attacker", "role": "administrator"},
    )
    assert r.status_code == 403
    login = client.post("/api/v1/auth/login", json={"email": "attacker@x.com", "password": "pass1234"})
    assert login.status_code == 401


def test_public_register_rejects_other_elevated_roles(client):
    for role in ("analyst", "healthcare_manager"):
        r = client.post(
            "/api/v1/auth/register",
            json={"email": f"{role}@x.com", "password": "pass1234", "full_name": role, "role": role},
        )
        assert r.status_code == 403


def test_non_admin_cannot_assign_roles(client, admin_headers, viewer_headers):
    r = client.put("/api/v1/users/viewer@x.com/role", json={"role": "administrator"}, headers=viewer_headers)
    assert r.status_code == 403

    client.put("/api/v1/users/viewer@x.com/role", json={"role": "analyst"}, headers=admin_headers)
    r_analyst = client.put("/api/v1/users/viewer@x.com/role", json={"role": "administrator"}, headers=viewer_headers)
    assert r_analyst.status_code == 403


def test_inactive_user_cannot_login_or_access_api(client, admin_headers, viewer_headers):
    deact = client.put("/api/v1/users/viewer@x.com/status", json={"is_active": False}, headers=admin_headers)
    assert deact.status_code == 200
    assert client.get("/api/v1/users/me", headers=viewer_headers).status_code == 403
    assert client.post("/api/v1/auth/login", json={"email": "viewer@x.com", "password": "viewerpass123"}).status_code == 401


def test_audit_logs_persisted_without_secrets(client, admin_headers, viewer_headers):
    client.post("/api/v1/auth/login", json={"email": "viewer@x.com", "password": "wrongpass99"})
    client.put("/api/v1/users/viewer@x.com/role", json={"role": "analyst"}, headers=admin_headers)

    assert client.get("/api/v1/audit-logs", headers=viewer_headers).status_code == 403
    logs_resp = client.get("/api/v1/audit-logs", headers=admin_headers)
    assert logs_resp.status_code == 200
    entries = logs_resp.json()
    actions = {e["action"] for e in entries}
    assert "auth.register" in actions
    assert "auth.login" in actions
    assert "auth.login.failed" in actions
    assert any(a.startswith("users.assign_role:viewer@x.com->analyst") for a in actions)

    serialized = str(entries)
    assert "viewerpass123" not in serialized
    assert "wrongpass99" not in serialized
    assert "adminpass123" not in serialized
    assert "Bearer " not in serialized


def test_firebase_config_and_token_exchange_rbac(client, monkeypatch, admin_headers):
    from app.infrastructure.config.settings import settings
    from app.infrastructure.security.firebase_auth import FirebaseAuthError

    monkeypatch.setattr(settings, "firebase_enabled", True)
    monkeypatch.setattr(settings, "firebase_project_id", "health-twin-ai")
    monkeypatch.setattr(settings, "firebase_api_key", "test_web_key")
    monkeypatch.setattr(settings, "firebase_auth_domain", "health-twin-ai.firebaseapp.com")

    cfg_r = client.get("/api/v1/auth/firebase/config")
    assert cfg_r.status_code == 200
    cfg = cfg_r.json()
    assert cfg["enabled"] is True
    assert cfg["project_id"] == "health-twin-ai"
    assert cfg["web_api_key_configured"] is True

    # Invalid Firebase token rejected cleanly with generic message (no internal detail leak)
    def _bad_verify(_tok, project_id, **_kw):
        raise FirebaseAuthError("Internal google cert mismatch trace detail")

    monkeypatch.setattr("app.presentation.api.v1.auth_routes.verify_firebase_id_token", _bad_verify)
    bad_r = client.post("/api/v1/auth/firebase/exchange", json={"id_token": "x" * 30})
    assert bad_r.status_code == 401
    assert "Internal google cert" not in bad_r.json()["detail"]

    # Valid token auto-provisions strictly as VIEWER
    monkeypatch.setattr(
        "app.presentation.api.v1.auth_routes.verify_firebase_id_token",
        lambda _tok, project_id, **_kw: {
            "uid": "fb_uid_1",
            "email": "fbuser@example.com",
            "full_name": "Firebase Viewer",
            "email_verified": True,
        },
    )
    ok_r = client.post("/api/v1/auth/firebase/exchange", json={"id_token": "valid_firebase_token_sample_12345"})
    assert ok_r.status_code == 200
    tok = ok_r.json()["access_token"]
    me_r = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {tok}"})
    assert me_r.status_code == 200
    assert me_r.json()["role"] == "viewer"

    # Admin role promotion persists across subsequent Firebase sign-ins
    client.put("/api/v1/users/fbuser@example.com/role", json={"role": "analyst"}, headers=admin_headers)
    ok_r2 = client.post("/api/v1/auth/firebase/exchange", json={"id_token": "valid_firebase_token_sample_12345"})
    assert ok_r2.status_code == 200
    me_r2 = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {ok_r2.json()['access_token']}"})
    assert me_r2.json()["role"] == "analyst"

    # Inactive user blocked from Firebase exchange
    client.put("/api/v1/users/fbuser@example.com/status", json={"is_active": False}, headers=admin_headers)
    deact_r = client.post("/api/v1/auth/firebase/exchange", json={"id_token": "valid_firebase_token_sample_12345"})
    assert deact_r.status_code == 401


def test_firebase_password_register_and_login_rbac(client, monkeypatch):
    from app.infrastructure.config.settings import settings
    from app.infrastructure.security.firebase_auth import FirebaseAuthError

    monkeypatch.setattr(settings, "firebase_enabled", True)
    monkeypatch.setattr(settings, "firebase_project_id", "health-twin-ai")
    monkeypatch.setattr(settings, "firebase_api_key", "test_web_key")

    # Public Firebase registration rejects privilege escalation
    esc = client.post(
        "/api/v1/auth/firebase/register",
        json={"email": "hacker@example.com", "password": "pass1234", "full_name": "Hacker", "role": "administrator"},
    )
    assert esc.status_code == 403

    monkeypatch.setattr(
        "app.presentation.api.v1.auth_routes.firebase_sign_up_with_password",
        lambda email, password, full_name, api_key, project_id: {
            "uid": "fb_uid_2",
            "email": email.lower(),
            "full_name": full_name,
            "email_verified": False,
        },
    )
    reg = client.post(
        "/api/v1/auth/firebase/register",
        json={"email": "newfb@example.com", "password": "pass1234", "full_name": "New Firebase User"},
    )
    assert reg.status_code == 201
    assert reg.json()["role"] == "viewer"

    # Reject duplicate local registration before touching Firebase
    dup = client.post(
        "/api/v1/auth/firebase/register",
        json={"email": "newfb@example.com", "password": "pass1234", "full_name": "New Firebase User"},
    )
    assert dup.status_code == 400

    monkeypatch.setattr(
        "app.presentation.api.v1.auth_routes.firebase_sign_in_with_password",
        lambda email, password, api_key, project_id: (
            {"uid": "fb_uid_2", "email": email.lower(), "full_name": "New Firebase User", "email_verified": False}
            if password == "pass1234"
            else (_ for _ in ()).throw(FirebaseAuthError("Invalid Firebase email or password."))
        ),
    )
    bad_login = client.post("/api/v1/auth/firebase/login", json={"email": "newfb@example.com", "password": "wrongpass1"})
    assert bad_login.status_code == 401
    good_login = client.post("/api/v1/auth/firebase/login", json={"email": "newfb@example.com", "password": "pass1234"})
    assert good_login.status_code == 200
    assert "access_token" in good_login.json()


def test_p0_production_secret_and_demo_startup_validation():
    import pytest
    from app.infrastructure.config.settings import DEFAULT_INSECURE_SECRET_KEY, Settings, validate_security_configuration

    # Development permits default secret for local dev ergonomics
    validate_security_configuration(Settings(environment="development", secret_key=DEFAULT_INSECURE_SECRET_KEY))

    # Production MUST fail closed on default, short, or demo-enabled config
    with pytest.raises(RuntimeError, match="HEALTHTWIN_SECRET_KEY"):
        validate_security_configuration(Settings(environment="production", secret_key=DEFAULT_INSECURE_SECRET_KEY))

    with pytest.raises(RuntimeError, match="at least 32 characters"):
        validate_security_configuration(Settings(environment="production", secret_key="short_secret_12345"))

    with pytest.raises(RuntimeError, match="HEALTHTWIN_DEMO_LOGIN_ENABLED"):
        validate_security_configuration(
            Settings(environment="production", secret_key="S" * 40, demo_login_enabled=True)
        )

    validate_security_configuration(Settings(environment="production", secret_key="S" * 40, demo_login_enabled=False))


def test_p1_firebase_unverified_email_cannot_link_elevated_account(client, monkeypatch, admin_headers):
    from app.infrastructure.config.settings import settings

    monkeypatch.setattr(settings, "firebase_enabled", True)
    monkeypatch.setattr(settings, "firebase_project_id", "health-twin-ai")
    monkeypatch.setattr(settings, "firebase_api_key", "test_web_key")

    # Pre-existing elevated analyst in local RBAC DB
    client.post("/api/v1/auth/register", json={"email": "elevated@example.com", "password": "pass1234", "full_name": "Elevated"})
    client.put("/api/v1/users/elevated@example.com/role", json={"role": "analyst"}, headers=admin_headers)

    # Unverified Firebase token for the same email MUST be rejected (401)
    monkeypatch.setattr(
        "app.presentation.api.v1.auth_routes.verify_firebase_id_token",
        lambda _tok, project_id, **_kw: {
            "uid": "fb_uid_unver",
            "email": "elevated@example.com",
            "full_name": "Attacker",
            "email_verified": False,
        },
    )
    unver_r = client.post("/api/v1/auth/firebase/exchange", json={"id_token": "unverified_firebase_token_sample"})
    assert unver_r.status_code == 401
    assert "Verified email is required" in unver_r.json()["detail"]

    # Verified Firebase token succeeds cleanly and preserves analyst RBAC role
    monkeypatch.setattr(
        "app.presentation.api.v1.auth_routes.verify_firebase_id_token",
        lambda _tok, project_id, **_kw: {
            "uid": "fb_uid_ver",
            "email": "elevated@example.com",
            "full_name": "Verified Analyst",
            "email_verified": True,
        },
    )
    ok_r = client.post("/api/v1/auth/firebase/exchange", json={"id_token": "verified_firebase_token_sample_123"})
    assert ok_r.status_code == 200
    me = client.get("/api/v1/users/me", headers={"Authorization": f"Bearer {ok_r.json()['access_token']}"})
    assert me.json()["role"] == "analyst"


def test_p1_firebase_admin_check_revoked_and_prod_fail_closed(monkeypatch):
    import pytest
    from firebase_admin import auth as fb_admin_auth
    from app.infrastructure.config.settings import settings
    from app.infrastructure.security.firebase_auth import FirebaseAuthError, verify_firebase_id_token

    # 1. Verify Admin SDK check_revoked=True catches revoked tokens when Admin app is present
    captured = {}

    def _mock_revoked(tok, app=None, check_revoked=False, clock_skew_seconds=0):
        captured["check_revoked"] = check_revoked
        raise fb_admin_auth.RevokedIdTokenError("Revoked")

    monkeypatch.setattr("app.infrastructure.security.firebase_auth._get_firebase_admin_app", lambda _pid: object())
    monkeypatch.setattr(fb_admin_auth, "verify_id_token", _mock_revoked)
    with pytest.raises(FirebaseAuthError, match="revoked"):
        verify_firebase_id_token("dummy_token_1234567890", project_id="health-twin-ai", check_revoked=True)
    assert captured["check_revoked"] is True

    # 2. Verify production fails closed if Admin SDK credentials are missing
    monkeypatch.setattr("app.infrastructure.security.firebase_auth._get_firebase_admin_app", lambda _pid: None)
    monkeypatch.setattr(settings, "environment", "production")
    with pytest.raises(FirebaseAuthError, match="Firebase Admin SDK credentials are required in production"):
        verify_firebase_id_token("dummy_token_1234567890", project_id="health-twin-ai", check_revoked=True)


def test_p1_jwt_logout_revokes_access_and_refresh_tokens(client):
    client.post("/api/v1/auth/register", json={"email": "rev@x.com", "password": "pass1234", "full_name": "Rev User"})
    login = client.post("/api/v1/auth/login", json={"email": "rev@x.com", "password": "pass1234"})
    assert login.status_code == 200
    acc = login.json()["access_token"]
    ref = login.json()["refresh_token"]
    hdrs = {"Authorization": f"Bearer {acc}"}

    assert client.get("/api/v1/users/me", headers=hdrs).status_code == 200
    out = client.post("/api/v1/auth/logout", json={"refresh_token": ref}, headers=hdrs)
    assert out.status_code == 204

    # Both access and refresh tokens are now persistently revoked
    me_after = client.get("/api/v1/users/me", headers=hdrs)
    assert me_after.status_code == 401
    assert "revoked" in me_after.json()["detail"].lower()

    ref_after = client.post("/api/v1/auth/refresh", json={"refresh_token": ref})
    assert ref_after.status_code == 401
    assert "revoked" in ref_after.json()["detail"].lower()


def test_p2_failed_login_backoff_and_demo_blocked_in_production(client, monkeypatch):
    from app.infrastructure.config.settings import settings

    # 1. Failed-login exponential backoff triggers HTTP 429 after max_failed_attempts (5)
    client.post("/api/v1/auth/register", json={"email": "brute@x.com", "password": "pass1234", "full_name": "Brute"})
    for _ in range(5):
        r = client.post("/api/v1/auth/login", json={"email": "brute@x.com", "password": "wrongpass99"})
        assert r.status_code == 401
    locked = client.post("/api/v1/auth/login", json={"email": "brute@x.com", "password": "pass1234"})
    assert locked.status_code == 429
    assert "Retry-After" in locked.headers

    # 2. Demo @local.dev accounts rejected in production
    monkeypatch.setattr(settings, "environment", "production")
    monkeypatch.setattr(settings, "secret_key", "P" * 40)
    demo_block = client.post("/api/v1/auth/login", json={"email": "analyst@local.dev", "password": "pass1234"})
    assert demo_block.status_code == 403


def test_scoped_public_demo_session_enforces_flag_and_never_grants_admin(client, monkeypatch):
    from app.infrastructure.config.settings import settings

    # 1. Disabled by default -> config returns False and POST returns 403
    monkeypatch.setattr(settings, "public_demo_roles_enabled", False)
    cfg_off = client.get("/api/v1/auth/demo/config")
    assert cfg_off.status_code == 200
    assert cfg_off.json() == {"enabled": False, "roles": []}
    assert client.post("/api/v1/auth/demo-session", json={"role": "analyst"}).status_code == 403

    # 2. Enabled in production -> ONLY viewer/analyst permitted; administrator rejected with 422
    monkeypatch.setattr(settings, "environment", "production")
    monkeypatch.setattr(settings, "secret_key", "P" * 40)
    monkeypatch.setattr(settings, "public_demo_roles_enabled", True)

    cfg_on = client.get("/api/v1/auth/demo/config")
    assert cfg_on.status_code == 200
    assert cfg_on.json() == {"enabled": True, "roles": ["viewer", "analyst"]}

    assert client.post("/api/v1/auth/demo-session", json={"role": "administrator"}).status_code == 422
    assert client.post("/api/v1/auth/demo-session", json={"role": "healthcare_manager"}).status_code == 422

    # 3. Viewer sandbox session gets viewer RBAC only
    v_res = client.post("/api/v1/auth/demo-session", json={"role": "viewer"})
    assert v_res.status_code == 200
    v_tok = v_res.json()["access_token"]
    v_hdrs = {"Authorization": f"Bearer {v_tok}"}
    assert client.get("/api/v1/users/me", headers=v_hdrs).json()["role"] == "viewer"
    assert client.get("/api/v1/uac/domain", headers=v_hdrs).status_code == 200
    assert client.get("/api/v1/uac/forecast/hhs_care_population", headers=v_hdrs).status_code == 403

    # 4. Analyst sandbox session gets analyst access, NEVER admin endpoints, and revokes cleanly on logout
    a_res = client.post("/api/v1/auth/demo-session", json={"role": "analyst"})
    assert a_res.status_code == 200
    a_acc = a_res.json()["access_token"]
    a_ref = a_res.json()["refresh_token"]
    a_hdrs = {"Authorization": f"Bearer {a_acc}"}
    assert client.get("/api/v1/users/me", headers=a_hdrs).json()["role"] == "analyst"
    assert client.get("/api/v1/users", headers=a_hdrs).status_code == 403
    assert client.get("/api/v1/audit-logs", headers=a_hdrs).status_code == 403

    assert client.post("/api/v1/auth/logout", json={"refresh_token": a_ref}, headers=a_hdrs).status_code == 204
    assert client.get("/api/v1/users/me", headers=a_hdrs).status_code == 401
    assert client.post("/api/v1/auth/refresh", json={"refresh_token": a_ref}).status_code == 401
