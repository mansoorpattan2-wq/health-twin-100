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


def test_uac_forecast_rbac_and_phase03_serving(client, admin_headers, viewer_headers):
    # Viewer forbidden on forecast serving endpoint
    assert (
        client.get("/api/v1/uac/forecast/hhs_care_population", headers=viewer_headers).status_code
        == 403
    )

    # Viewer can read champions and benchmark summary without internal paths exposed
    champs = client.get("/api/v1/uac/champions", headers=viewer_headers)
    assert champs.status_code == 200
    assert champs.json()["count"] >= 1
    assert "C:\\" not in champs.text and "/home/" not in champs.text

    bench = client.get("/api/v1/uac/benchmarks", headers=viewer_headers)
    assert bench.status_code == 200
    bdata = bench.json()
    assert bdata["deep_learning_gate"]["excluded"] is True
    assert "cross_target_analysis" in bdata
    assert "dataset_path" not in str(bdata["integrity_audit"])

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

    # Serve observation-step forecast (obs_1)
    fc_obs = client.get(
        "/api/v1/uac/forecast/hhs_care_population?horizon_type=obs&horizon=1",
        headers=_headers(analyst_tok),
    )
    assert fc_obs.status_code == 200
    d_obs = fc_obs.json()
    assert d_obs["status"] == "ready"
    assert d_obs["has_trained_champion"] is True
    assert d_obs["horizon_key"] == "obs_1"
    assert d_obs["forecast_value"] is not None
    assert d_obs["lower_bound_80"] is not None and d_obs["upper_bound_80"] is not None
    assert d_obs["champion_model"] is not None
    assert d_obs["model_version"] is not None and d_obs["dataset_version"] is not None
    assert len(d_obs["points"]) == 1

    # Serve calendar-horizon forecast (cal_14d)
    fc_cal = client.get(
        "/api/v1/uac/forecast/hhs_discharges?horizon_type=cal&horizon=14",
        headers=_headers(analyst_tok),
    )
    assert fc_cal.status_code == 200
    d_cal = fc_cal.json()
    assert d_cal["status"] == "ready"
    assert d_cal["horizon_key"] == "cal_14d"
    assert d_cal["horizon_cal_days"] >= 14

    # Invalid target & invalid horizon rejected cleanly
    assert (
        client.get("/api/v1/uac/forecast/clinical_diagnosis", headers=_headers(analyst_tok)).status_code
        == 400
    )
    assert (
        client.get(
            "/api/v1/uac/forecast/hhs_care_population?horizon_type=obs&horizon=5",
            headers=_headers(analyst_tok),
        ).status_code
        == 400
    )

    # Audit log verified persisted for analyst UAC serving
    audits = client.get("/api/v1/audit-logs", headers=admin_headers).json()
    assert any(a["action"] == "uac.forecast.serve:hhs_care_population:obs_1" for a in audits)


def test_uac_phase04_explainx_reliability_drift_and_rbac_routes(client, admin_headers, viewer_headers):
    # Unauthenticated access rejected
    assert client.get("/api/v1/uac/explain/hhs_discharges").status_code == 401
    assert client.get("/api/v1/uac/reliability").status_code == 401
    assert client.get("/api/v1/uac/diagnostics/hhs_care_population").status_code == 401
    assert client.get("/api/v1/uac/drift").status_code == 401
    assert client.get("/api/v1/uac/regimes").status_code == 401
    assert client.get("/api/v1/uac/interval-calibration/hhs_care_population").status_code == 401

    # Viewer forbidden on ANALYST+ endpoints (/explain & /diagnostics)
    assert client.get("/api/v1/uac/explain/hhs_discharges", headers=viewer_headers).status_code == 403
    assert client.get("/api/v1/uac/diagnostics/hhs_care_population", headers=viewer_headers).status_code == 403

    # Viewer allowed on /reliability, /reliability/{target}, /drift, /regimes, /interval-calibration/{target}
    rel_all = client.get("/api/v1/uac/reliability", headers=viewer_headers)
    assert rel_all.status_code == 200
    rel_body = rel_all.json()
    assert rel_body["indicator_definition"]["is_probability_of_correctness"] is False
    assert len(rel_body["targets"]) == 5

    rel_target = client.get(
        "/api/v1/uac/reliability/hhs_care_population?horizon=1&horizon_type=obs",
        headers=viewer_headers,
    )
    assert rel_target.status_code == 200
    assert rel_target.json()["horizon_key"] == "obs_1"
    assert "not_probability" in rel_target.json()["indicator_label"]

    drift_res = client.get("/api/v1/uac/drift", headers=viewer_headers)
    assert drift_res.status_code == 200
    assert drift_res.json()["alert_summary"]["total_alerts"] >= 10

    reg_res = client.get("/api/v1/uac/regimes", headers=viewer_headers)
    assert reg_res.status_code == 200
    assert reg_res.json()["seasonal_obs5_alignment_audit"]["same_weekday_match_count"] == 539

    cal_count = client.get(
        "/api/v1/uac/interval-calibration/hhs_discharges?horizon=7&horizon_type=cal",
        headers=viewer_headers,
    )
    assert cal_count.status_code == 200
    assert cal_count.json()["coverage_80"]["constrained_presentation"]["applied"] is True

    cal_proxy = client.get(
        "/api/v1/uac/interval-calibration/transfer_discharge_imbalance_proxy?horizon=7&horizon_type=cal",
        headers=viewer_headers,
    )
    assert cal_proxy.status_code == 200
    assert cal_proxy.json()["coverage_80"]["constrained_presentation"]["applied"] is False
    assert cal_proxy.json()["coverage_80"]["constrained_presentation"]["lower_bound_non_negative"] is None

    # Analyst access to /explain & /diagnostics + audit trail
    _register_and_login(client, "uac_p04_analyst@example.com")
    assert (
        client.put(
            "/api/v1/users/uac_p04_analyst@example.com/role",
            json={"role": "analyst"},
            headers=admin_headers,
        ).status_code
        == 200
    )
    a_tok = client.post(
        "/api/v1/auth/login",
        json={"email": "uac_p04_analyst@example.com", "password": "StrongPass123!"},
    ).json()["access_token"]

    exp_tree = client.get(
        "/api/v1/uac/explain/hhs_discharges?horizon=7&horizon_type=cal",
        headers=_headers(a_tok),
    )
    assert exp_tree.status_code == 200
    et = exp_tree.json()
    assert et["status"] == "ready"
    assert et["shap_applicable"] is True
    assert et["explanation_method"] == "shap_tree_explainer"
    assert "C:\\" not in exp_tree.text and "/home/" not in exp_tree.text

    exp_stat = client.get(
        "/api/v1/uac/explain/hhs_care_population?horizon=1&horizon_type=obs",
        headers=_headers(a_tok),
    )
    assert exp_stat.status_code == 200
    assert exp_stat.json()["shap_applicable"] is False
    assert exp_stat.json()["explanation_method"] == "statistical_structural_decomposition"

    diag_res = client.get(
        "/api/v1/uac/diagnostics/hhs_care_population?horizon=1&horizon_type=obs",
        headers=_headers(a_tok),
    )
    assert diag_res.status_code == 200
    assert diag_res.json()["n_oos_residuals"] == 15

    # Invalid target/horizon rejected cleanly
    assert client.get("/api/v1/uac/explain/invalid_target", headers=_headers(a_tok)).status_code == 400
    assert (
        client.get(
            "/api/v1/uac/reliability/hhs_care_population?horizon=5&horizon_type=obs",
            headers=_headers(a_tok),
        ).status_code
        == 400
    )

    audits = client.get("/api/v1/audit-logs", headers=admin_headers).json()
    assert any(a["action"] == "uac.explain.serve:hhs_discharges:cal_7" for a in audits)
    assert any(a["action"] == "uac.diagnostics.view:hhs_care_population:obs_1" for a in audits)


def test_uac_phase05_decision_insights_scenarios_db_and_rbac_routes(client, admin_headers, viewer_headers):
    # Unauthenticated checks across all 7 Phase 0.5 routes
    assert client.get("/api/v1/uac/decision-insights").status_code == 401
    assert client.get("/api/v1/uac/decision-insights/hhs_care_population").status_code == 401
    assert client.get("/api/v1/uac/decision-summary").status_code == 401
    assert client.post("/api/v1/uac/scenarios", json={}).status_code == 401
    assert client.get("/api/v1/uac/scenarios").status_code == 401
    assert client.get("/api/v1/uac/scenarios/scn_none").status_code == 401
    assert client.post("/api/v1/uac/scenarios/compare", json={}).status_code == 401

    # Viewer allowed on GET decision endpoints & scenario listing
    ins_all = client.get("/api/v1/uac/decision-insights?horizon=7&horizon_type=cal", headers=viewer_headers)
    assert ins_all.status_code == 200
    assert ins_all.json()["horizon_key"] == "cal_7d"
    assert len(ins_all.json()["targets"]) == 5

    ins_tgt = client.get("/api/v1/uac/decision-insights/hhs_care_population?horizon=1&horizon_type=obs", headers=viewer_headers)
    assert ins_tgt.status_code == 200
    assert ins_tgt.json()["interpretation"]["uncertainty_context"]["is_probability_of_correctness"] is False

    summary = client.get("/api/v1/uac/decision-summary?horizon=7&horizon_type=cal", headers=viewer_headers)
    assert summary.status_code == 200
    assert summary.json()["domain_guardrails"]["official_capacity_known"] is False

    # Viewer forbidden on scenario creation & comparison
    scen_req = {
        "scenario_type": "transfer_increase",
        "name": "API Transfers +20%",
        "baseline_target": "cbp_transfers",
        "horizon_type": "cal",
        "horizon_value": 7,
        "adjustment_percentage": 20.0,
        "duration_obs": 5,
        "description": "Test what-if scenario",
    }
    assert client.post("/api/v1/uac/scenarios", json=scen_req, headers=viewer_headers).status_code == 403
    assert client.post("/api/v1/uac/scenarios/compare", json={"scenarios": [scen_req]}, headers=viewer_headers).status_code == 403

    # Analyst creates & persists scenarios to SQLAlchemy DB
    _register_and_login(client, "uac_p05_analyst@example.com")
    assert (
        client.put(
            "/api/v1/users/uac_p05_analyst@example.com/role",
            json={"role": "analyst"},
            headers=admin_headers,
        ).status_code
        == 200
    )
    a_tok = client.post(
        "/api/v1/auth/login",
        json={"email": "uac_p05_analyst@example.com", "password": "StrongPass123!"},
    ).json()["access_token"]

    r1 = client.post("/api/v1/uac/scenarios", json=scen_req, headers=_headers(a_tok))
    assert r1.status_code == 201
    s1 = r1.json()
    assert s1["is_actual_forecast"] is False
    assert s1["output_type"] == "hypothetical_scenario_arithmetic"
    assert s1["created_by"] == "uac_p05_analyst@example.com"
    assert "C:\\" not in r1.text and "/home/" not in r1.text

    # Second combined scenario persisted
    comb_req = {
        "scenario_type": "combined_transfer_discharge",
        "name": "Combined API Test",
        "baseline_target": "transfer_discharge_imbalance_proxy",
        "horizon_type": "cal",
        "horizon_value": 7,
        "transfer_adjustment_percentage": -30.0,
        "discharge_adjustment_percentage": 25.0,
        "duration_obs": 5,
    }
    r2 = client.post("/api/v1/uac/scenarios", json=comb_req, headers=_headers(a_tok))
    assert r2.status_code == 201
    s2 = r2.json()
    assert s2["hypothetical_output"]["signed_negative_allowed"] is True

    # Persisted listing & exact ID retrieval work cleanly
    lst = client.get("/api/v1/uac/scenarios", headers=viewer_headers)
    assert lst.status_code == 200
    assert lst.json()["count"] >= 2

    fetched = client.get(f"/api/v1/uac/scenarios/{s1['scenario_id']}", headers=viewer_headers)
    assert fetched.status_code == 200
    assert fetched.json()["reproducibility_hash"] == s1["reproducibility_hash"]

    # Missing scenario ID -> 404
    assert client.get("/api/v1/uac/scenarios/scn_does_not_exist", headers=viewer_headers).status_code == 404

    # Compare persisted IDs
    cmp_res = client.post(
        "/api/v1/uac/scenarios/compare",
        json={"scenario_ids": [s1["scenario_id"], s2["scenario_id"]]},
        headers=_headers(a_tok),
    )
    assert cmp_res.status_code == 200
    cdata = cmp_res.json()
    assert cdata["objective_ranking_omitted"] is True
    assert cdata["scenario_count"] == 2

    # Validation checks: extreme % & negative count output rejected cleanly (400)
    bad_ext = dict(scen_req, adjustment_percentage=700.0)
    assert client.post("/api/v1/uac/scenarios", json=bad_ext, headers=_headers(a_tok)).status_code == 400
    bad_neg = {
        "scenario_type": "custom_absolute",
        "name": "Negative Discharges",
        "baseline_target": "hhs_discharges",
        "horizon_type": "obs",
        "horizon_value": 1,
        "absolute_adjustment": -500.0,
    }
    assert client.post("/api/v1/uac/scenarios", json=bad_neg, headers=_headers(a_tok)).status_code == 400
    assert client.get("/api/v1/uac/decision-insights/bad_target", headers=viewer_headers).status_code == 400

    # Audit log verified persisted for scenario creation & comparison
    audits = client.get("/api/v1/audit-logs", headers=admin_headers).json()
    assert any(a["action"].startswith(f"uac.scenario.create:{s1['scenario_id']}") for a in audits)
    assert any(a["action"].startswith(f"uac.scenario.compare:{cdata['comparison_id']}") for a in audits)


def test_uac_phase06_executive_pdf_report_endpoint_and_audit(client, admin_headers, viewer_headers):
    # Unauthenticated PDF request rejected
    assert client.get("/api/v1/uac/reports/pdf").status_code == 401

    # Viewer allowed to download Executive PDF report
    r_exec = client.get("/api/v1/uac/reports/pdf?report_type=executive&horizon_key=cal_7d", headers=viewer_headers)
    assert r_exec.status_code == 200
    assert r_exec.headers["content-type"] == "application/pdf"
    assert r_exec.content.startswith(b"%PDF-1.")
    assert len(r_exec.content) > 5000

    # Target focus PDF filtered cleanly
    r_tgt = client.get(
        "/api/v1/uac/reports/pdf?report_type=target_focus&target=hhs_discharges&date_start=2025-01-01&date_end=2025-12-31",
        headers=viewer_headers,
    )
    assert r_tgt.status_code == 200
    assert r_tgt.content.startswith(b"%PDF-1.")

    # Invalid target or report_type rejected cleanly
    assert (
        client.get("/api/v1/uac/reports/pdf?report_type=target_focus&target=invalid_metric", headers=viewer_headers).status_code
        == 400
    )
    assert (
        client.get("/api/v1/uac/reports/pdf?report_type=nonexistent_tpl", headers=viewer_headers).status_code
        == 422
    )

    # Audit trail records PDF generation without secrets
    audits = client.get("/api/v1/audit-logs", headers=admin_headers).json()
    assert any(a["action"] == "uac.reports.pdf:executive:all" for a in audits)
    assert any(a["action"] == "uac.reports.pdf:target_focus:hhs_discharges" for a in audits)
