"""Comprehensive ML, ExplainX, Reliability, Calibration, Drift & Regime tests (Phase 0.4)."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from src.uac.diagnostics_drift import UACDiagnosticsAndDriftAnalyzer
from src.uac.domain import UAC_TARGET_NAMES
from src.uac.explainx import CAUSAL_NON_CLAIM, UACExplainXEngine
from src.uac.reliability import (
    SIGNED_PROXY_TARGET,
    UACReliabilityAnalyzer,
    evaluate_adaptive_scaled_conformal_intervals,
    wilson_binomial_ci,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_explainx_tree_shap_and_residual_delta_reconciliation(tmp_path):
    engine = UACExplainXEngine(PROJECT_ROOT, cache_dir=tmp_path / "cache")

    # Flow target tree champion: hhs_discharges cal_7d (catboost)
    res_flow = engine.explain("hhs_discharges", "cal", 7, use_cache=True)
    assert res_flow.status == "ready"
    assert res_flow.explanation_method == "shap_tree_explainer"
    assert res_flow.shap_applicable is True
    assert res_flow.consistency_check["passed"] is True
    assert res_flow.consistency_check["reconstruction_abs_error"] < 1e-4
    assert len(res_flow.global_importance) > 0
    assert "mean_abs_shap" in res_flow.global_importance[0]
    assert "permutation_mae_delta" in res_flow.global_importance[0]
    assert res_flow.causal_disclaimer == CAUSAL_NON_CLAIM

    # Second call with use_cache=True hits disk cache
    res_flow_cached = engine.explain("hhs_discharges", "cal", 7, use_cache=True)
    assert res_flow_cached.cache_hit is True
    assert res_flow_cached.explained_prediction == res_flow.explained_prediction

    # Stock delta-anchored tree champion: cbp_custody_population obs_1 (lightgbm)
    res_stock = engine.explain("cbp_custody_population", "obs", 1, use_cache=False)
    assert res_stock.status == "ready"
    assert res_stock.shap_applicable is True
    assert res_stock.structural_details["use_residual_delta"] is True
    anchor = res_stock.structural_details["origin_anchor_value"]
    raw_delta = res_stock.structural_details["raw_estimator_prediction"]
    assert res_stock.explained_prediction == pytest.approx(anchor + raw_delta, abs=1e-2)
    assert res_stock.consistency_check["reconstruction_abs_error"] < 1e-4


def test_explainx_linear_statistical_and_baseline_contracts(tmp_path):
    engine = UACExplainXEngine(PROJECT_ROOT, cache_dir=tmp_path / "cache")

    # Linear Ridge champion: cbp_transfers obs_1
    res_lin = engine.explain("cbp_transfers", "obs", 1, use_cache=False)
    assert res_lin.status == "ready"
    assert res_lin.explanation_method == "linear_ridge_standardized_decomposition"
    assert res_lin.shap_applicable is False
    assert res_lin.consistency_check["passed"] is True
    assert res_lin.consistency_check["reconstruction_abs_error"] < 1e-5
    assert "unscaled_effective_coef" in res_lin.global_importance[0]
    assert res_lin.structural_details["collinearity_warning"] is True

    # Statistical SARIMA champion: hhs_care_population obs_1 (must disclose obs-5 cadence)
    res_stat = engine.explain("hhs_care_population", "obs", 1, use_cache=False)
    assert res_stat.status == "ready"
    assert res_stat.explanation_method == "statistical_structural_decomposition"
    assert res_stat.shap_applicable is False
    assert len(res_stat.structural_details["recent_observations_window"]) >= 5
    assert any("seasonal_period=5" in note for note in res_stat.limitations)

    # Baseline seasonal_naive champion: hhs_discharges obs_3
    res_base = engine.explain("hhs_discharges", "obs", 3, use_cache=False)
    assert res_base.status == "ready"
    assert res_base.explanation_method == "deterministic_baseline_rule"
    assert res_base.shap_applicable is False


def test_explainx_rejects_invalid_and_handles_missing_artifact(tmp_path):
    engine = UACExplainXEngine(PROJECT_ROOT, cache_dir=tmp_path / "cache")
    with pytest.raises(ValueError, match="Unknown UAC target"):
        engine.explain("clinical_risk_score", "obs", 1)
    with pytest.raises(ValueError):
        engine.explain("hhs_care_population", "obs", 99)

    # Empty registry -> unavailable cleanly (no crash, no fake values)
    empty_engine = UACExplainXEngine(PROJECT_ROOT, cache_dir=tmp_path / "cache2")
    empty_engine.registry_dir = tmp_path / "missing_reg"
    empty_engine.registry_dir.mkdir()
    unavail = empty_engine.explain("hhs_care_population", "obs", 1, use_cache=False)
    assert unavail.status == "unavailable"
    assert unavail.explained_prediction is None


def test_reliability_indicator_and_small_sample_intervals():
    analyzer = UACReliabilityAnalyzer(PROJECT_ROOT)
    report = analyzer.run_all()

    assert report["indicator_definition"]["is_probability_of_correctness"] is False
    assert abs(sum(report["indicator_definition"]["weights"].values()) - 1.0) < 1e-9
    assert report["empirical_validation"]["n_target_horizon_pairs"] == 35
    assert report["interval_comparison_summary"]["total_champions"] == 35
    assert report["interval_comparison_summary"]["champions_with_small_sample_warning"] == 35
    assert report["interval_comparison_summary"]["signed_target_non_negative_excluded"] == SIGNED_PROXY_TARGET

    for t in UAC_TARGET_NAMES:
        hs = report["targets"][t]["horizons"]
        assert len(hs) == 7
        for h in hs:
            assert 0.0 <= h["reliability_indicator"] <= 100.0
            assert "not_probability" in h["indicator_label"]
            assert h["small_sample_calibration_warning"] is True
            # Verify raw calibrated bounds untouched vs constrained presentation split
            aud80 = h["interval_summary_80"]
            raw_lo = aud80["raw_latest_calibrated_bounds"]["raw_lower"]
            raw_hi = aud80["raw_latest_calibrated_bounds"]["raw_upper"]
            assert raw_lo <= raw_hi
            if t == SIGNED_PROXY_TARGET:
                assert aud80["constrained_presentation"]["applied"] is False
                assert aud80["constrained_presentation"]["lower_bound_non_negative"] is None
            else:
                assert aud80["constrained_presentation"]["applied"] is True
                assert aud80["constrained_presentation"]["lower_bound_non_negative"] == max(0.0, raw_lo)

    # Wilson Binomial CI sanity for n=9 small sample
    lo, hi = wilson_binomial_ci(9, 9)
    assert lo < 0.80 and hi == 1.0  # proves 9/9=100% does NOT guarantee 100% future coverage


def test_adaptive_scaled_conformal_is_strictly_causal():
    actual = np.array([100.0, 105.0, 95.0, 110.0, 90.0, 102.0, 98.0, 104.0, 101.0, 99.0])
    pred = np.full(10, 100.0)
    base_res = evaluate_adaptive_scaled_conformal_intervals(actual, pred, nominal_coverage=0.80, min_calib=6)

    # Corrupt future observation at index 9 ONLY; early OOS evaluation should be identical in prefix count
    actual_mod = actual.copy()
    actual_mod[9] = 5000.0
    mod_res = evaluate_adaptive_scaled_conformal_intervals(actual_mod, pred, nominal_coverage=0.80, min_calib=6)
    assert base_res["evaluated_sample_size"] == 4
    assert mod_res["evaluated_sample_size"] == 4
    assert mod_res["average_width"] == base_res["average_width"]  # widths depend only on prior residuals!


def test_diagnostics_drift_and_seasonal_obs5_alignment():
    diag = UACDiagnosticsAndDriftAnalyzer(PROJECT_ROOT)
    res_report = diag.analyze_all_residuals()
    assert res_report["summary"]["total_champions_diagnosed"] == 35
    sample_r = res_report["targets"]["hhs_care_population"]["obs_1"]
    assert sample_r["n_oos_residuals"] == 15
    assert "ljung_box_p_value" in sample_r["independence_checks"]
    assert "pre_2025" in sample_r["regime_residual_split"]
    assert "post_2025" in sample_r["regime_residual_split"]

    drift_report = diag.analyze_drift()
    assert drift_report["alert_summary"]["total_alerts"] >= 10
    assert set(drift_report["alert_summary"]["counts_by_severity"].keys()) == {"INFO", "WATCH", "WARNING", "CRITICAL"}
    assert drift_report["alert_summary"]["counts_by_severity"]["INFO"] >= 1
    assert drift_report["alert_summary"]["counts_by_severity"]["CRITICAL"] >= 5

    reg_report = diag.analyze_regimes_and_seasonality()
    s5 = reg_report["seasonal_obs5_alignment_audit"]
    assert s5["total_valid_lag5_pairs"] == 715
    assert s5["same_weekday_match_count"] == 539
    assert s5["same_weekday_match_rate"] == pytest.approx(539 / 715, abs=1e-4)
    assert s5["calendar_span_days_min"] == 5
    assert s5["calendar_span_days_max"] == 17


def test_persisted_phase04_reports_contracts_and_13_figures_exist():
    rep_dir = PROJECT_ROOT / "reports" / "uac_explainability"
    required_files = [
        "uac_explainx_summary.json",
        "uac_reliability_report.json",
        "uac_interval_calibration_report.json",
        "uac_residual_diagnostics.json",
        "uac_drift_monitoring.json",
        "uac_regime_analysis.json",
        "uac_dashboard_contracts.json",
        "uac_phase04_manifest.json",
        "uac_reliability_summary.csv",
    ]
    for fn in required_files:
        p = rep_dir / fn
        assert p.exists() and p.stat().st_size > 100

    contracts = json.loads((rep_dir / "uac_dashboard_contracts.json").read_text(encoding="utf-8"))
    assert len(contracts["contracts"]) == 10

    manifest = json.loads((rep_dir / "uac_phase04_manifest.json").read_text(encoding="utf-8"))
    assert manifest["explainx_summary"]["ready_count"] == 35
    assert manifest["explainx_summary"]["tree_shap_max_reconstruction_error_overall"] == 0.0
    assert len(manifest["figure_paths"]) == 13
    for rel in manifest["figure_paths"]:
        fig_p = PROJECT_ROOT / rel
        assert fig_p.exists() and fig_p.stat().st_size > 5000
