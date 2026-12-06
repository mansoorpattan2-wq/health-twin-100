"""Tests for Phase 0.6 PDF reporting, API client, and Streamlit 8-screen dashboard UI."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx
import pytest
from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.api_client import APIClientError, HealthTwinAPIClient  # noqa: E402
from src.uac.pdf_reporting import VALID_REPORT_TYPES, UACPDFReportGenerator  # noqa: E402


# ------------------------------------------------------------------
# 1. Executive PDF Reporting Tests
# ------------------------------------------------------------------


@pytest.mark.parametrize("report_type", sorted(VALID_REPORT_TYPES))
def test_pdf_generator_produces_valid_reports_for_all_types(report_type):
    gen = UACPDFReportGenerator(PROJECT_ROOT)
    tgt = "hhs_care_population" if report_type == "target_focus" else None
    pdf_bytes = gen.generate_pdf_bytes(
        report_type=report_type,
        target=tgt,
        horizon_key="cal_7d",
        date_start="2025-01-01",
        date_end="2025-12-31",
        generated_by="qa@agency.gov",
    )
    assert pdf_bytes.startswith(b"%PDF-1.")
    assert len(pdf_bytes) > 4000


def test_pdf_generator_rejects_invalid_inputs():
    gen = UACPDFReportGenerator(PROJECT_ROOT)
    with pytest.raises(ValueError, match="Invalid report_type"):
        gen.generate_pdf_bytes(report_type="unknown_template")
    with pytest.raises(ValueError, match="Unknown target"):
        gen.generate_pdf_bytes(report_type="target_focus", target="bed_capacity")


# ------------------------------------------------------------------
# 2. Centralized API Client, Auto-Refresh & Error Handling Tests
# ------------------------------------------------------------------


def test_api_client_auto_refreshes_expired_access_token():
    calls: list[tuple[str, str]] = []
    refreshed_tokens: list[tuple[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append((request.method, request.url.path))
        if request.url.path == "/api/v1/users/me":
            if request.headers.get("Authorization") == "Bearer expired_tok":
                return httpx.Response(401, json={"detail": "Token expired"})
            if request.headers.get("Authorization") == "Bearer fresh_tok":
                return httpx.Response(200, json={"email": "a@x.gov", "role": "analyst", "full_name": "Analyst", "is_active": True})
        if request.url.path == "/api/v1/auth/refresh":
            return httpx.Response(200, json={"access_token": "fresh_tok", "refresh_token": "fresh_ref"})
        return httpx.Response(404, json={"detail": "Not found"})

    cli = HealthTwinAPIClient(
        base_url="http://testserver",
        access_token="expired_tok",
        refresh_token="old_ref",
        transport=httpx.MockTransport(handler),
        on_token_refresh=lambda a, r: refreshed_tokens.append((a, r)),
    )
    profile = cli.get_me()
    assert profile["email"] == "a@x.gov"
    assert refreshed_tokens == [("fresh_tok", "fresh_ref")]
    assert calls == [
        ("GET", "/api/v1/users/me"),
        ("POST", "/api/v1/auth/refresh"),
        ("GET", "/api/v1/users/me"),
    ]


def test_api_client_handles_backend_unavailable_without_leaking_secrets():
    def failing_handler(_request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection refused")

    cli = HealthTwinAPIClient(
        base_url="http://127.0.0.1:9999",
        access_token="super_secret_token_value",
        transport=httpx.MockTransport(failing_handler),
    )
    with pytest.raises(APIClientError) as exc_info:
        cli.health()
    assert exc_info.value.is_connection_error is True
    assert "super_secret_token_value" not in str(exc_info.value)


# ------------------------------------------------------------------
# 3. Streamlit UI AppTest Verification Across Auth, Roles & All 8 Screens
# ------------------------------------------------------------------


def _build_fixture_payloads() -> dict[str, object]:
    """Load genuine persisted UAC reports so UI screens render real contracts without fabrication."""
    ins_all = json.loads((PROJECT_ROOT / "reports/uac_decision_engine/uac_decision_insights_summary.json").read_text(encoding="utf-8"))
    cal7 = ins_all["horizons"]["cal_7d"]
    rel = json.loads((PROJECT_ROOT / "reports/uac_explainability/uac_reliability_report.json").read_text(encoding="utf-8"))
    drift = json.loads((PROJECT_ROOT / "reports/uac_explainability/uac_drift_monitoring.json").read_text(encoding="utf-8"))
    reg = json.loads((PROJECT_ROOT / "reports/uac_explainability/uac_regime_analysis.json").read_text(encoding="utf-8"))
    exp = json.loads((PROJECT_ROOT / "reports/uac_explainability/uac_explainx_summary.json").read_text(encoding="utf-8"))
    bench = json.loads((PROJECT_ROOT / "reports/uac_benchmark_suite/uac_benchmark_results.json").read_text(encoding="utf-8"))
    return {
        "insights": cal7,
        "rel": rel,
        "drift": drift,
        "reg": reg,
        "exp": exp,
        "bench": bench,
    }


def test_streamlit_unauthenticated_login_screen_renders_cleanly(monkeypatch):
    def mock_handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/v1/health":
            return httpx.Response(200, json={"status": "ok"})
        if request.url.path == "/api/v1/readiness":
            return httpx.Response(200, json={"ready": True, "components": {"benchmark": "available"}})
        if request.url.path == "/api/v1/version":
            return httpx.Response(200, json={"environment": "production"})
        if request.url.path == "/api/v1/auth/demo/config":
            return httpx.Response(200, json={"enabled": True, "roles": ["viewer", "analyst"]})
        return httpx.Response(404, json={"detail": "not found"})

    monkeypatch.setattr(
        "dashboard.auth.build_client",
        lambda: HealthTwinAPIClient(base_url="http://testserver", transport=httpx.MockTransport(mock_handler)),
    )

    at = AppTest.from_file(str(PROJECT_ROOT / "dashboard/app.py"), default_timeout=20)
    at.run()
    assert not at.exception
    assert any("HealthTwin AI" in m.value for m in at.markdown)
    btn_labels = [b.label for b in at.button]
    assert "Demo Viewer" in btn_labels
    assert "Demo Analyst" in btn_labels
    assert "Demo Admin" not in btn_labels


def test_streamlit_all_eight_screens_render_for_viewer_and_analyst(monkeypatch):
    fx = _build_fixture_payloads()

    def _make_mock_client(role: str) -> HealthTwinAPIClient:
        class StubClient(HealthTwinAPIClient):
            def __init__(self):
                super().__init__(base_url="http://stub", access_token="tok_" + role)

            def get_me(self):
                return {"email": f"{role}@agency.gov", "full_name": f"{role.title()} User", "role": role, "is_active": True}

            def health(self):
                return {"status": "ok"}

            def readiness(self):
                return {"ready": True, "components": {"benchmark": "available", "explainability": "available"}}

            def version(self):
                return {"app_name": "HealthTwin AI", "api_version": "0.1.0", "environment": "test"}

            def get_champions(self):
                return {"count": 35, "champions": []}

            def get_decision_summary(self, horizon=1, horizon_type="obs"):
                targets_over = {}
                for t, tinfo in fx["insights"]["targets"].items():
                    itp = tinfo["interpretation"]
                    fs = itp["forecast_summary"]
                    uc = itp["uncertainty_context"]
                    pi = uc.get("prediction_interval_80", {})
                    targets_over[t] = {
                        "status": "ready",
                        "champion_model": itp["provenance"]["champion_model"],
                        "latest_observed": itp["historical_context"]["latest_observed_value"],
                        "point_forecast": fs["point_forecast"],
                        "forecast_direction": fs["forecast_direction"],
                        "raw_calibrated_80": [pi.get("raw_calibrated_lower"), pi.get("raw_calibrated_upper")],
                        "reliability_indicator": uc.get("reliability_indicator"),
                        "reliability_band": uc.get("reliability_band"),
                    }
                return {
                    "horizon_key": "cal_7d",
                    "total_signals": fx["insights"]["total_signals"],
                    "signal_counts_by_severity": fx["insights"]["signal_counts_by_severity"],
                    "targets_overview": targets_over,
                    "top_recommendations": fx["insights"]["recommendations"][:4],
                }

            def get_decision_insights(self, horizon=1, horizon_type="obs"):
                return fx["insights"]

            def get_history(self, metric, limit=120):
                return {"metric": metric, "observations": [{"date": "2025-12-20", "value": 2472.0}, {"date": "2025-12-21", "value": 2484.0}]}

            def get_drift(self):
                return fx["drift"]

            def get_regimes(self):
                return fx["reg"]

            def get_reliability(self):
                return fx["rel"]

            def get_target_reliability(self, target, horizon=None, horizon_type="obs"):
                return fx["rel"]["targets"][target]

            def get_benchmarks(self):
                return {"targets": {t: {"horizons": {hk: {"champion_selection": hv["champion_selection"]} for hk, hv in tv["horizons"].items()}} for t, tv in fx["bench"]["targets"].items()}}

            def get_interval_calibration(self, target, horizon=None, horizon_type="obs"):
                return {"horizons": fx["rel"]["interval_audits"][target]}

            def get_forecast(self, target, horizon=1, horizon_type="obs"):
                return {"champion_model": "sarima", "point_forecast": 2491.91}

            def get_explain(self, target, horizon=1, horizon_type="obs"):
                return fx["exp"]["targets"]["hhs_discharges"]["cal_7d"] if target == "hhs_discharges" else fx["exp"]["targets"]["hhs_care_population"]["cal_7d"]

            def get_diagnostics(self, target, horizon=None, horizon_type="obs"):
                return {"summary_stats": {"mae": 31.5}, "independence_checks": {"ljung_box_p_value": 0.55}, "heteroscedasticity": {}, "residual_trace": []}

            def list_scenarios(self, limit=50, target=None):
                return {"count": 1, "scenarios": [{"scenario_id": "scn_1", "scenario_name": "Test Scen", "scenario_type": "transfer_increase", "target": "cbp_transfers", "horizon_key": "cal_7d", "baseline_point_forecast": 8.05, "hypothetical_adjusted_indicator": 10.06, "absolute_difference": 2.01, "percentage_difference": 25.0}]}

            def get_scenario(self, scenario_id):
                return {"scenario_id": scenario_id, "output_type": "hypothetical_scenario_arithmetic", "is_actual_forecast": False}

            def download_pdf_report(self, **_kw):
                return b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"

        return StubClient()

    # Stub cached fetchers cleanly to avoid HTTP calls inside AppTest
    import dashboard.views.common as vcommon

    stub_analyst = _make_mock_client("analyst")
    monkeypatch.setattr(vcommon, "cached_get_decision_summary", lambda *_a: stub_analyst.get_decision_summary())
    monkeypatch.setattr(vcommon, "cached_get_decision_insights", lambda *_a: stub_analyst.get_decision_insights())
    monkeypatch.setattr(vcommon, "cached_get_history", lambda _t, _b, _a, m, lim: stub_analyst.get_history(m, lim))
    monkeypatch.setattr(vcommon, "cached_get_drift", lambda *_a: stub_analyst.get_drift())
    monkeypatch.setattr(vcommon, "cached_get_regimes", lambda *_a: stub_analyst.get_regimes())
    monkeypatch.setattr(vcommon, "cached_get_reliability", lambda *_a: stub_analyst.get_reliability())
    monkeypatch.setattr(vcommon, "cached_get_target_reliability", lambda _t, _b, _a, tgt: stub_analyst.get_target_reliability(tgt))
    monkeypatch.setattr(vcommon, "cached_get_benchmarks", lambda *_a: stub_analyst.get_benchmarks())
    monkeypatch.setattr(vcommon, "cached_get_champions", lambda *_a: stub_analyst.get_champions())
    monkeypatch.setattr(vcommon, "cached_get_interval_cal", lambda _t, _b, _a, tgt: stub_analyst.get_interval_calibration(tgt))

    for role in ("viewer", "analyst"):
        stub = _make_mock_client(role)
        monkeypatch.setattr("dashboard.app.build_client", lambda s=stub: s)
        monkeypatch.setattr("dashboard.auth.build_client", lambda s=stub: s)

        at = AppTest.from_file(str(PROJECT_ROOT / "dashboard/app.py"), default_timeout=25)
        at.session_state["auth_access_token"] = "tok_" + role
        at.session_state["auth_refresh_token"] = "ref_" + role
        at.session_state["selected_target"] = "hhs_care_population"

        nav_labels = [
            "01. Executive Overview",
            "02. Forecast Explorer",
            "03. ExplainX",
            "04. Reliability & Model Intelligence",
            "05. Risk, Drift & Regime Monitoring",
            "06. Scenario Simulator",
            "07. Decision Intelligence",
            "08. Reports & Administration",
        ]
        for nav in nav_labels:
            at.session_state["active_screen"] = nav
            at.run()
            assert not at.exception, f"Screen '{nav}' raised exception under role '{role}': {at.exception}"
            assert at.session_state["selected_target"] == "hhs_care_population"
