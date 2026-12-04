"""Backend integration & RBAC tests for UAC operational domain endpoints (Phase 0.2)."""

from __future__ import annotations


def _register_and_login(client, email: str, password: str = "StrongPass123!"):
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    assert r.status_code in (201, 409)
    tok = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert tok.status_code == 200
    return tok.json()["access_token"]


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_uac_endpoints_require_authentication(client):
    assert client.get("/api/v1/uac/domain").status_code == 401
    assert client.get("/api/v1/uac/history/hhs_care_population").status_code == 401
    assert client.get("/api/v1/uac/forecast/hhs_care_population").status_code == 401


def test_uac_viewer_can_read_domain_quality_research_readiness_features_history(client):
    token = _register_and_login(client, "uac_viewer@example.com")

    dom = client.get("/api/v1/uac/domain", headers=_headers(token))
    assert dom.status_code == 200
    body = dom.json()
    assert body["official_title"] == "Predictive Forecasting of Care Load & Placement Demand"
    assert body["official_capacity_known"] is False
    assert body["official_staffing_known"] is False
    assert set(body["targets"]) == {
        "hhs_care_population",
        "hhs_discharges",
        "cbp_custody_population",
        "cbp_transfers",
        "transfer_discharge_imbalance_proxy",
    }

    qual = client.get("/api/v1/uac/quality", headers=_headers(token))
    assert qual.status_code == 200
    assert qual.json()["structural_summary"]["raw_row_count"] == 1170
    assert qual.json()["structural_summary"]["populated_row_count"] == 720
    assert qual.json()["structural_summary"]["completely_blank_row_count"] == 450

    res = client.get("/api/v1/uac/research", headers=_headers(token))
    assert res.status_code == 200
    assert res.json()["populated_observations"] == 720

    rdy = client.get("/api/v1/uac/readiness", headers=_headers(token))
    assert rdy.status_code == 200
    assert set(rdy.json()["per_target_readiness"].keys()) == set(body["targets"])

    feat = client.get("/api/v1/uac/features", headers=_headers(token))
    assert feat.status_code == 200
    assert feat.json()["feature_count"] > 100

    bnd = client.get("/api/v1/uac/boundaries", headers=_headers(token))
    assert bnd.status_code == 200
    assert bnd.json()["domain_boundaries"]["is_clinical_system"] is False

    hist = client.get("/api/v1/uac/history/hhs_care_population?limit=30", headers=_headers(token))
    assert hist.status_code == 200
    hdata = hist.json()
    assert hdata["count"] == 30
    assert "observation_gap_days" in hdata["observations"][0]

    bad_hist = client.get("/api/v1/uac/history/nonexistent_metric", headers=_headers(token))
    assert bad_hist.status_code == 400


def test_uac_forecast_rbac_and_no_fabricated_predictions(client, admin_headers, viewer_headers):
    # Viewer forbidden on forecast status endpoint
    assert (
        client.get("/api/v1/uac/forecast/hhs_care_population", headers=viewer_headers).status_code
        == 403
    )

    # Promote an analyst via admin_headers
    _register_and_login(client, "uac_analyst@example.com")
    upd = client.put(
        "/api/v1/users/uac_analyst@example.com/role",
        json={"role": "analyst"},
        headers=admin_headers,
    )
    assert upd.status_code == 200
    analyst_tok = client.post(
        "/api/v1/auth/login",
        json={"email": "uac_analyst@example.com", "password": "StrongPass123!"},
    ).json()["access_token"]

    fc = client.get("/api/v1/uac/forecast/hhs_care_population?horizon=5", headers=_headers(analyst_tok))
    assert fc.status_code == 200
    fc_data = fc.json()
    assert fc_data["status"] == "pending_phase_0_3_benchmark"
    assert fc_data["has_trained_champion"] is False
    assert fc_data["points"] == []

    # Invalid target rejected cleanly
    assert (
        client.get("/api/v1/uac/forecast/clinical_diagnosis", headers=_headers(analyst_tok)).status_code
        == 400
    )

    # Audit log verified persisted for analyst UAC inspection
    audits = client.get("/api/v1/audit-logs", headers=admin_headers).json()
    assert any(a["action"] == "uac.forecast.inspect:hhs_care_population" for a in audits)
