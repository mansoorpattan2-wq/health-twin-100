def test_health_unauthenticated(client):
    r = client.get("/api/v1/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_readiness_reports_components(client):
    r = client.get("/api/v1/readiness")
    assert r.status_code == 200
    assert "components" in r.json()


def test_forecast_requires_auth(client):
    r = client.get("/api/v1/forecast/admissions")
    assert r.status_code == 401


def test_forecast_returns_champion_model_forecast(client, viewer_headers):
    r = client.get("/api/v1/forecast/admissions?horizon=7", headers=viewer_headers)
    assert r.status_code == 200
    body = r.json()
    assert len(body["point_forecast"]) == 7
    assert body["metric"] == "admissions"


def test_forecast_invalid_metric_rejected(client, viewer_headers):
    r = client.get("/api/v1/forecast/not_a_real_metric", headers=viewer_headers)
    assert r.status_code == 400


def test_forecast_matches_phase4_champion(client, viewer_headers):
    """Integration check: the forecast endpoint's model_name must match Phase 4's actual champion selection."""
    import json, pathlib
    diag = json.loads(pathlib.Path("reports/benchmark_suite/benchmark_suite_diagnostics.json").read_text())
    champion_name = diag["champion_selection"]["champion"]["model_name"]
    r = client.get("/api/v1/forecast/admissions?horizon=7", headers=viewer_headers)
    assert r.json()["model_name"] == champion_name


def test_explainability_trust_report(client, viewer_headers):
    r = client.get("/api/v1/explainability/trust", headers=viewer_headers)
    assert r.status_code == 200
    assert "trust_score" in r.json()


def test_explainability_requires_analyst_for_global(client, viewer_headers):
    r = client.get("/api/v1/explainability/global", headers=viewer_headers)
    assert r.status_code == 403


def test_decision_capacity_report(client, viewer_headers):
    r = client.get("/api/v1/decision/capacity", headers=viewer_headers)
    assert r.status_code == 200
    assert "capacity_status" in r.json()


def test_decision_recommendations_requires_manager_role(client, viewer_headers):
    r = client.get("/api/v1/decision/recommendations", headers=viewer_headers)
    assert r.status_code == 403


def test_simulation_list_templates(client, viewer_headers):
    r = client.get("/api/v1/simulation/templates", headers=viewer_headers)
    assert r.status_code == 200
    names = [t["name"] for t in r.json()]
    assert "flu_season" in names


def test_simulation_run_template_requires_analyst(client, viewer_headers):
    r = client.post("/api/v1/simulation/templates/flu_season/run", headers=viewer_headers)
    assert r.status_code == 403


def test_simulation_run_unknown_template_400(client, admin_headers):
    r = client.post("/api/v1/simulation/templates/not_a_template/run", headers=admin_headers)
    assert r.status_code == 400


def test_simulation_run_custom_scenario(client, admin_headers):
    body = {"name": "custom_surge", "admissions_multiplier": 1.4}
    r = client.post("/api/v1/simulation/run", json=body, headers=admin_headers)
    assert r.status_code == 200
    assert r.json()["scenario"]["name"] == "custom_surge"


def test_reports_executive_requires_manager(client, viewer_headers):
    r = client.get("/api/v1/reports/executive", headers=viewer_headers)
    assert r.status_code == 403


def test_ml_actions_write_audit_logs(client, admin_headers):
    r1 = client.get("/api/v1/forecast/admissions?horizon=7", headers=admin_headers)
    assert r1.status_code == 200
    r2 = client.post("/api/v1/simulation/run", json={"name": "audit_sim", "admissions_multiplier": 1.1}, headers=admin_headers)
    assert r2.status_code == 200

    logs = client.get("/api/v1/audit-logs", headers=admin_headers).json()
    actions = {e["action"] for e in logs}
    assert "forecast.generate:admissions" in actions
    assert "simulation.run_custom:audit_sim" in actions


def test_forecast_integration_supports_classical_champion(monkeypatch, client, viewer_headers):
    from app.infrastructure.integrations import forecast_integration as fi

    real_diag = fi.load_benchmark_diagnostics()
    patched = dict(real_diag)
    patched["champion_selection"] = {
        **real_diag["champion_selection"],
        "champion": {**real_diag["champion_selection"]["champion"], "model_name": "sarima"},
    }
    monkeypatch.setattr(fi, "load_benchmark_diagnostics", lambda: patched)

    r = client.get("/api/v1/forecast/admissions?horizon=5", headers=viewer_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["model_name"] == "sarima"
    assert len(body["point_forecast"]) == 5
    assert body["interval_is_approximate"] is False
