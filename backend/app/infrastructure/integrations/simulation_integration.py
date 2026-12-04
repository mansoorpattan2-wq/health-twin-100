from __future__ import annotations
from functools import lru_cache
from pathlib import Path
from app.infrastructure.integrations.diagnostics_loader import project_root
from src.decision_engine.configuration.decision_config import DecisionConfig
from src.digital_twin.configuration.digital_twin_config import DigitalTwinConfig
from src.digital_twin.scenario_builder.scenario_builder import Scenario, baseline_scenario
from src.digital_twin.scenario_library.scenario_library import get_builtin_templates, get_template


def _resolve_paths(paths_obj, root: Path) -> None:
    for attr, val in vars(paths_obj).items():
        if isinstance(val, str) and not Path(val).is_absolute():
            setattr(paths_obj, attr, str(root / val))


@lru_cache(maxsize=1)
def _get_pipeline_components():
    root = project_root()
    dt_config = DigitalTwinConfig.from_yaml(root / "configs/digital_twin_config.yaml")
    _resolve_paths(dt_config.paths, root)
    decision_config = DecisionConfig.from_yaml(dt_config.paths.decision_engine_config_path)
    _resolve_paths(decision_config.paths, root)
    from src.digital_twin.pipelines.digital_twin_pipeline import DigitalTwinPipeline
    pipeline = DigitalTwinPipeline(dt_config, decision_config)
    ctx = pipeline._build_baseline_context()
    return pipeline, ctx, dt_config


def run_scenario(scenario: Scenario) -> dict:
    pipeline, ctx, _ = _get_pipeline_components()
    result = pipeline.simulation_engine.simulate(scenario, ctx)
    cost = pipeline.cost_engine.compute(result)
    payload = result.to_dict()
    payload["cost"] = cost.to_dict()
    return payload


def compare_scenarios(scenario_names: list[str]) -> dict:
    pipeline, ctx, _ = _get_pipeline_components()
    scenarios = [baseline_scenario()] + [get_template(name) for name in scenario_names]
    results = [pipeline.simulation_engine.simulate(s, ctx) for s in scenarios]
    costs = [pipeline.cost_engine.compute(r) for r in results]
    comparison = pipeline.comparison_lab.compare(list(zip(results, costs)))
    optimization = pipeline.optimizer.optimize(list(zip(results, costs)))
    return {"comparison": comparison.to_dict(), "optimization": optimization.to_dict()}


def list_templates() -> list[dict]:
    return [t.to_dict() for t in get_builtin_templates()]
