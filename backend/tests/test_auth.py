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
