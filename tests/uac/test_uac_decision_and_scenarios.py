"""Comprehensive tests for Phase 0.5 UAC Decision Intelligence & Scenario Simulation."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.uac.decision_intelligence import UACDecisionIntelligenceEngine
from src.uac.domain import UAC_TARGET_NAMES
from src.uac.scenario_simulation import ScenarioRequestSpec, UACScenarioSimulator
from src.uac.serving import UACForecastServer

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_decision_insight_interpretation_signals_and_uncertainty():
    engine = UACDecisionIntelligenceEngine(PROJECT_ROOT)
    digest = engine.build_all_insights(horizon_type="cal", horizon_value=7)

    assert digest["horizon_key"] == "cal_7d"
    assert set(digest["targets"].keys()) == set(UAC_TARGET_NAMES)
    assert digest["domain_guardrails"]["official_capacity_known"] is False
    assert digest["domain_guardrails"]["official_staffing_known"] is False

    for t in UAC_TARGET_NAMES:
        ins = digest["targets"][t]
        assert ins["status"] == "ready"
        itp = ins["interpretation"]
        assert itp["output_type"] == "persisted_champion_forecast"
        assert itp["uncertainty_context"]["is_probability_of_correctness"] is False
        assert itp["uncertainty_context"]["calibration_sample_size"] is not None
        assert itp["forecast_summary"]["forecast_direction"] in {"increasing", "decreasing", "stable"}

        # Every signal must contain all required structured attributes
        assert len(ins["operational_signals"]) >= 1
        for sig in ins["operational_signals"]:
            for key in (
                "signal_id",
                "target",
                "horizon_key",
                "signal_category",
                "severity",
                "observed_value",
                "forecast_value",
                "historical_baseline",
                "detection_rule",
                "evidence",
                "timestamp",
                "recommended_review_action",
            ):
                assert key in sig

        # Recommendations never claim hospital beds/staffing shortages
        assert len(ins["recommendations"]) >= 1
        for rec in ins["recommendations"]:
            assert "recommendation_id" in rec
            assert "triggering_evidence" in rec
            assert "supporting_references" in rec
            text = (rec["explanation"] + " " + rec["recommended_review_action"]).lower()
            assert "nurse" not in text and "icu bed" not in text


def test_decision_engine_unavailable_missing_forecast_and_reliability(tmp_path):
    engine = UACDecisionIntelligenceEngine(PROJECT_ROOT)
    # Point forecast server to an empty registry without altering another target/model
    engine.forecast_server = UACForecastServer(tmp_path)
    (tmp_path / "data/uac_model_registry").mkdir(parents=True, exist_ok=True)
    res = engine.build_target_insight("hhs_care_population", "obs", 1)
    assert res["status"] == "unavailable"
    assert res["operational_signals"] == []
    assert "restore or verify champion artifact" in res["recommendations"][0]["recommended_review_action"].lower()

    # Missing reliability file reported explicitly as unavailable (not guessed)
    engine2 = UACDecisionIntelligenceEngine(PROJECT_ROOT)
    engine2.reliability_path = tmp_path / "missing_rel.json"
    engine2._rel_cache = None
    itp2 = engine2.interpret_forecast("hhs_care_population", "obs", 1)
    assert itp2["status"] == "ready"
    assert itp2["uncertainty_context"]["status"] == "unavailable"
    assert itp2["uncertainty_context"]["is_probability_of_correctness"] is False


def test_scenario_simulation_arithmetic_combined_and_reproducibility():
    sim = UACScenarioSimulator(PROJECT_ROOT)

    # 1. Percentage increase
    s_inc = sim.run_scenario(
        ScenarioRequestSpec(
            scenario_type="transfer_increase",
            name="Transfers +25%",
            baseline_target="cbp_transfers",
            horizon_type="cal",
            horizon_value=7,
            adjustment_percentage=25.0,
        ),
        created_by="qa@example.com",
    )
    assert s_inc["is_actual_forecast"] is False
    assert s_inc["output_type"] == "hypothetical_scenario_arithmetic"
    base_tr = s_inc["baseline_forecast"]["point_forecast"]
    assert s_inc["hypothetical_output"]["adjusted_indicator"] == pytest.approx(base_tr * 1.25, abs=1e-3)

    # 2. Reproducibility hash identical across repeated identical requests
    s_inc2 = sim.run_scenario(
        ScenarioRequestSpec(
            scenario_type="transfer_increase",
            name="Transfers +25%",
            baseline_target="cbp_transfers",
            horizon_type="cal",
            horizon_value=7,
            adjustment_percentage=25.0,
        ),
        created_by="qa@example.com",
    )
    assert s_inc["reproducibility_hash"] == s_inc2["reproducibility_hash"]
    assert s_inc["hypothetical_output"]["adjusted_indicator"] == s_inc2["hypothetical_output"]["adjusted_indicator"]

    # 3. Signed proxy allows valid negative outcomes (combined tightening vs easing)
    s_ease = sim.run_scenario(
        ScenarioRequestSpec(
            scenario_type="combined_transfer_discharge",
            name="Combined Easing",
            baseline_target="transfer_discharge_imbalance_proxy",
            horizon_type="cal",
            horizon_value=7,
            transfer_adjustment_percentage=-40.0,
            discharge_adjustment_percentage=50.0,
        )
    )
    assert s_ease["hypothetical_output"]["signed_negative_allowed"] is True
    assert s_ease["hypothetical_output"]["adjusted_indicator"] < 0.0

    # 4. Absolute downward adjustment on signed proxy producing negative result succeeds cleanly
    s_proxy_neg = sim.run_scenario(
        ScenarioRequestSpec(
            scenario_type="custom_absolute",
            name="Signed Proxy -50",
            baseline_target="transfer_discharge_imbalance_proxy",
            horizon_type="obs",
            horizon_value=1,
            absolute_adjustment=-50.0,
        )
    )
    assert s_proxy_neg["hypothetical_output"]["adjusted_indicator"] < 0.0

    # 5. Scenario comparison
    cmp_res = sim.compare_scenarios([s_inc, s_inc2])
    assert cmp_res["objective_ranking_omitted"] is True
    assert len(cmp_res["baseline_vs_scenario"]) == 2
    assert len(cmp_res["scenario_to_scenario_comparison"]) == 1
    assert cmp_res["scenario_to_scenario_comparison"][0]["same_target_and_horizon"] is True
    assert cmp_res["scenario_to_scenario_comparison"][0]["difference_b_minus_a"] == 0.0

    # Cross-target comparison handles incomparability cleanly
    cmp_mixed = sim.compare_scenarios([s_inc, s_ease])
    assert cmp_mixed["scenario_to_scenario_comparison"][0]["same_target_and_horizon"] is False
    assert cmp_mixed["scenario_to_scenario_comparison"][0]["difference_b_minus_a"] is None


def test_scenario_validation_rejects_invalid_and_extreme_without_clamping(tmp_path):
    sim = UACScenarioSimulator(PROJECT_ROOT)

    # Extreme percentage > 500% rejected (NOT clamped!)
    with pytest.raises(ValueError, match="violates configured validation limits"):
        sim.run_scenario(
            ScenarioRequestSpec("custom_percentage", "Extreme", "hhs_care_population", "obs", 1, adjustment_percentage=999.0)
        )

    # Negative output on non-negative count target rejected cleanly
    with pytest.raises(ValueError, match="Invalid negative hypothetical output"):
        sim.run_scenario(
            ScenarioRequestSpec("custom_absolute", "Neg Discharges", "hhs_discharges", "obs", 1, absolute_adjustment=-500.0)
        )

    # Mismatched sign on named template
    with pytest.raises(ValueError, match="strictly positive"):
        sim.run_scenario(
            ScenarioRequestSpec("transfer_increase", "Bad Sign", "cbp_transfers", "obs", 1, adjustment_percentage=-10.0)
        )

    # Providing both pct and abs rejected cleanly
    with pytest.raises(ValueError, match="requires 'adjustment_percentage' only"):
        sim.run_scenario(
            ScenarioRequestSpec(
                "custom_percentage", "Ambiguous", "hhs_care_population", "obs", 1,
                adjustment_percentage=10.0, absolute_adjustment=100.0,
            )
        )
    with pytest.raises(ValueError, match="exactly ONE"):
        sim.run_scenario(
            ScenarioRequestSpec(
                "transfer_increase", "Ambiguous Transfer", "cbp_transfers", "obs", 1,
                adjustment_percentage=10.0, absolute_adjustment=5.0,
            )
        )

    # NaN input rejected
    with pytest.raises(ValueError, match="finite number"):
        sim.run_scenario(
            ScenarioRequestSpec("custom_percentage", "NaN Test", "hhs_care_population", "obs", 1, adjustment_percentage=float("nan"))
        )

    # Missing baseline artifact raises explicit RuntimeError
    sim_empty = UACScenarioSimulator(PROJECT_ROOT)
    sim_empty.decision_engine.forecast_server = UACForecastServer(tmp_path)
    (tmp_path / "data/uac_model_registry").mkdir(parents=True, exist_ok=True)
    with pytest.raises(RuntimeError, match="baseline forecast unavailable"):
        sim_empty.run_scenario(
            ScenarioRequestSpec("custom_percentage", "No Model", "hhs_care_population", "obs", 1, adjustment_percentage=10.0)
        )


def test_persisted_phase05_outputs_contracts_and_figures_exist():
    rep_dir = PROJECT_ROOT / "reports" / "uac_decision_engine"
    for fn in (
        "uac_decision_insights_summary.json",
        "uac_scenario_benchmark_suite.json",
        "uac_decision_dashboard_contracts.json",
        "uac_phase05_manifest.json",
    ):
        p = rep_dir / fn
        assert p.exists() and p.stat().st_size > 100

    contracts = json.loads((rep_dir / "uac_decision_dashboard_contracts.json").read_text(encoding="utf-8"))
    assert len(contracts["contracts"]) == 8
    for cname, cbody in contracts["contracts"].items():
        for req_k in ("schema", "field_descriptions", "data_types", "example_response", "missing_data_behavior", "provenance", "validation_rules"):
            assert req_k in cbody, f"Missing {req_k} in {cname}"

    manifest = json.loads((rep_dir / "uac_phase05_manifest.json").read_text(encoding="utf-8"))
    assert len(manifest["figure_paths"]) == 8
    for rel in manifest["figure_paths"]:
        fp = PROJECT_ROOT / rel
        assert fp.exists() and fp.stat().st_size > 5000
