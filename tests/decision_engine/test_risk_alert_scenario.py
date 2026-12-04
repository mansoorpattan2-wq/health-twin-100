"""Unit tests for the Risk Engine, Early Warning Engine, and Scenario Rule Engine."""

from __future__ import annotations

from src.alert_engine.early_warning_engine import AlertSeverity, EarlyWarningEngine
from src.decision_engine.configuration.decision_config import AlertSettings, RiskWeights
from src.risk_engine.risk_engine import RiskEngine, RiskLevel
from src.scenario_rules.scenario_rule_engine import ScenarioContext, ScenarioRuleEngine


def test_risk_engine_every_dimension_has_evidence():
    engine = RiskEngine(RiskWeights())
    report = engine.assess(
        capacity_health_score=0.9, forecast_interval_width_ratio=0.1, drift_severity="none",
        prediction_stability_cv=0.1, staffing_shortfall_ratio=0.0, resource_shortfall_ratio=0.0,
    )
    for dim in report.dimensions:
        assert dim.evidence  # every risk score must include evidence, enforced structurally


def test_risk_engine_low_inputs_produce_low_overall_risk():
    engine = RiskEngine(RiskWeights())
    report = engine.assess(0.95, 0.05, "none", 0.05, 0.0, 0.0)
    assert report.overall_level == RiskLevel.LOW


def test_risk_engine_high_inputs_produce_elevated_risk():
    engine = RiskEngine(RiskWeights())
    report = engine.assess(0.2, 0.8, "significant", 0.8, 0.5, 0.5)
    assert report.overall_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)


def test_early_warning_detects_surge(sample_admissions_forecast, sample_occupancy_forecast):
    settings = AlertSettings(surge_relative_threshold=0.20)
    engine = EarlyWarningEngine(settings)
    alerts = engine.generate(
        sample_admissions_forecast, sample_admissions_forecast, "watch", [], 85.0, "none", 0, 0.9,
    )
    surge_alerts = [a for a in alerts if a.alert_type == "admission_surge_detected"]
    assert len(surge_alerts) == 1
    assert surge_alerts[0].evidence


def test_early_warning_trust_decline_alert():
    from src.decision_engine.forecast_generator import MetricForecast
    flat_forecast = MetricForecast(
        metric="admissions", model_name="seasonal_naive", dates=["2026-01-01"], point_forecast=[40.0],
        lower_bound=[38.0], upper_bound=[42.0], interval_is_approximate=True, historical_mean=40.0, historical_std=1.0,
    )
    settings = AlertSettings(trust_decline_threshold=70.0)
    engine = EarlyWarningEngine(settings)
    alerts = engine.generate(flat_forecast, flat_forecast, "normal", [], 50.0, "none", 0, 0.95)
    trust_alerts = [a for a in alerts if a.alert_type == "trust_score_decline"]
    assert len(trust_alerts) == 1
    assert trust_alerts[0].severity == AlertSeverity.WARNING


def test_scenario_engine_detects_admissions_increase(sample_admissions_forecast, sample_occupancy_forecast):
    engine = ScenarioRuleEngine()
    context = ScenarioContext(
        admissions_forecast=sample_admissions_forecast, discharges_forecast=sample_admissions_forecast,
        capacity_status="watch", capacity_buffer_pct=0.2, resource_max_shortfall_ratio=0.0, holiday_dates=set(),
    )
    triggered = engine.evaluate(context)
    names = {s.scenario_name for s in triggered}
    assert "unexpected_surge" in names  # peak 60 vs historical mean 42 is a >30% surge


def test_scenario_engine_no_trigger_on_stable_forecast():
    from src.decision_engine.forecast_generator import MetricForecast
    stable = MetricForecast(
        metric="admissions", model_name="seasonal_naive", dates=["2026-01-01"], point_forecast=[40.0],
        lower_bound=[38.0], upper_bound=[42.0], interval_is_approximate=True, historical_mean=40.0, historical_std=1.0,
    )
    engine = ScenarioRuleEngine()
    context = ScenarioContext(
        admissions_forecast=stable, discharges_forecast=stable, capacity_status="normal",
        capacity_buffer_pct=0.4, resource_max_shortfall_ratio=0.0, holiday_dates=set(),
    )
    triggered = engine.evaluate(context)
    assert triggered == []
