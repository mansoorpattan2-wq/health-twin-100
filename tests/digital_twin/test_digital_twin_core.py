"""Core + regression tests for the Digital Twin platform."""
from __future__ import annotations
import pandas as pd
import pytest
from src.decision_engine.configuration.decision_config import CapacitySettings, ResourceSettings, RiskWeights
from src.decision_engine.forecast_generator import MetricForecast
from src.digital_twin.configuration.digital_twin_config import CostSettings, UncertaintySettings, OptimizationWeights
from src.digital_twin.cost_engine.cost_engine import CostEfficiencyEngine
from src.digital_twin.recommendation_optimizer.recommendation_optimizer import RecommendationOptimizer
from src.digital_twin.scenario_builder.scenario_builder import Scenario, ScenarioBuilder, baseline_scenario
from src.digital_twin.simulation_engine.simulation_engine import BaselineContext, DigitalTwinSimulationEngine
from src.utils.exceptions import ScenarioDefinitionError


def _forecast(dates, points):
    return MetricForecast(metric="x", model_name="seasonal_naive", dates=dates, point_forecast=points,
                           lower_bound=[p * 0.9 for p in points], upper_bound=[p * 1.1 for p in points],
                           interval_is_approximate=True, historical_mean=sum(points) / len(points), historical_std=1.0)


@pytest.fixture
def baseline_ctx():
    dates = [f"2026-02-{i+1:02d}" for i in range(7)]
    admissions = _forecast(dates, [40.0] * 7)
    discharges = _forecast(dates, [38.0] * 7)
    occupancy = _forecast(dates, [0.6] * 7)
    decision_cfg_paths = type("P", (), {"processed_data_path": "x"})()
    from src.decision_engine.configuration.decision_config import DecisionConfig, DecisionSchemaConfig, AlertSettings, PriorityWeights, ConfidenceWeights
    decision_config = DecisionConfig(
        paths=decision_cfg_paths, schema=DecisionSchemaConfig(), capacity=CapacitySettings(total_bed_capacity=60),
        risk=RiskWeights(), resources=ResourceSettings(current_nurses=10, current_case_workers=4, current_support_staff=5),
        alerts=AlertSettings(), priority=PriorityWeights(), confidence=ConfidenceWeights(),
    )
    return BaselineContext(
        admissions_forecast=admissions, discharges_forecast=discharges,
        occupancy_series=pd.Series([0.6] * 30), occupancy_forecast=occupancy,
        decision_config=decision_config, trust_score=80.0, drift_severity="none",
        n_significant_feature_drifts=0, ranking_stability=0.9, data_quality_score=0.9,
        prediction_stability_cv=0.1, reference_date="2026-02-01",
    )


def test_scenario_validation_rejects_empty_name():
    with pytest.raises(ScenarioDefinitionError):
        Scenario(name="").validate()


def test_scenario_validation_rejects_negative_multiplier():
    with pytest.raises(ScenarioDefinitionError):
        Scenario(name="x", admissions_multiplier=-1.0).validate()


def test_scenario_builder_save_and_load_roundtrip(tmp_path):
    builder = ScenarioBuilder(tmp_path)
    s = builder.build(name="test_scenario", admissions_multiplier=1.2)
    builder.save(s)
    loaded = builder.load("test_scenario")
    assert loaded.admissions_multiplier == 1.2


def test_baseline_scenario_is_identity():
    s = baseline_scenario()
    assert s.admissions_multiplier == 1.0 and s.bed_capacity_delta == 0


def test_simulation_engine_baseline_and_scenario_use_same_code_path(baseline_ctx):
    engine = DigitalTwinSimulationEngine(UncertaintySettings())
    baseline_result = engine.simulate(baseline_scenario(), baseline_ctx)
    surge = Scenario(name="surge", admissions_multiplier=1.5)
    surge_result = engine.simulate(surge, baseline_ctx)
    assert surge_result.admissions_forecast.point_forecast[0] > baseline_result.admissions_forecast.point_forecast[0]


def test_confidence_reflects_resource_shortfall_not_just_forecast_interval(baseline_ctx):
    """Regression test for the real bug found during Phase 7 validation: Decision Confidence was
    identical between baseline and a severe-staff-shortage scenario because the Confidence Engine
    never saw resource/staffing risk. A shortfall must now measurably reduce confidence."""
    engine = DigitalTwinSimulationEngine(UncertaintySettings())
    baseline_result = engine.simulate(baseline_scenario(), baseline_ctx)
    shortage = Scenario(name="shortage", nurse_delta=-8.0, support_staff_delta=-4.0)
    shortage_result = engine.simulate(shortage, baseline_ctx)
    assert shortage_result.confidence_report.decision_confidence_score < baseline_result.confidence_report.decision_confidence_score


def test_cost_engine_transparent_breakdown_sums_to_total(baseline_ctx):
    engine = DigitalTwinSimulationEngine(UncertaintySettings())
    result = engine.simulate(baseline_scenario(), baseline_ctx)
    cost_engine = CostEfficiencyEngine(CostSettings())
    breakdown = cost_engine.compute(result)
    assert breakdown.total_cost == pytest.approx(
        breakdown.staffing_cost + breakdown.expansion_cost + breakdown.emergency_cost + breakdown.shortfall_penalty_cost
    )


def test_optimizer_never_crowns_a_scenario_with_zero_results():
    optimizer = RecommendationOptimizer(OptimizationWeights())
    with pytest.raises(Exception):
        optimizer.optimize([])


def test_optimizer_best_is_none_when_all_rejected(baseline_ctx):
    engine = DigitalTwinSimulationEngine(UncertaintySettings())
    result = engine.simulate(baseline_scenario(), baseline_ctx)
    cost_engine = CostEfficiencyEngine(CostSettings())
    cost = cost_engine.compute(result)
    weights = OptimizationWeights(rejection_score_threshold=2.0)
    optimizer = RecommendationOptimizer(weights)
    report = optimizer.optimize([(result, cost)])
    assert report.best is None
    assert len(report.rejected) == 1
