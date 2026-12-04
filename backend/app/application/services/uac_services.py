"""Application services for UAC domain intelligence, readiness, history, and forecast status."""

from __future__ import annotations

from typing import Any

from app.domain.uac import VALID_UAC_METRICS, VALID_UAC_TARGETS, build_uac_domain_metadata
from app.infrastructure.integrations.uac_integration import UACArtifactRepository
from src.uac.domain import UAC_METRICS


class UACDomainService:
    """Orchestrates validated UAC operational domain queries without fabricating forecasts."""

    def __init__(self, repo: UACArtifactRepository | None = None):
        self.repo = repo or UACArtifactRepository()

    def get_domain_overview(self) -> dict[str, Any]:
        return build_uac_domain_metadata().to_dict()

    def get_data_quality(self) -> dict[str, Any]:
        return self.repo.load_quality_report()

    def get_research_diagnostics(self) -> dict[str, Any]:
        return self.repo.load_research_diagnostics()

    def get_readiness_summary(self) -> dict[str, Any]:
        diag = self.repo.load_research_diagnostics()
        return {
            "populated_observations": diag.get("populated_observations"),
            "calendar_span_days": diag.get("calendar_span_days"),
            "cadence_note": diag.get("cadence_note"),
            "overall_readiness": diag.get("overall_readiness"),
            "per_target_readiness": diag.get("per_target_readiness"),
            "strategy_recommendations": diag.get("strategy_recommendations"),
        }

    def get_feature_summary(self) -> dict[str, Any]:
        return self.repo.load_feature_summary()

    def get_boundaries(self) -> dict[str, Any]:
        return self.repo.load_decision_boundaries()

    def get_metric_history(self, metric: str, limit: int = 90) -> dict[str, Any]:
        if metric not in VALID_UAC_METRICS:
            raise ValueError(
                f"Invalid UAC metric '{metric}'. Valid options: {sorted(VALID_UAC_METRICS)}"
            )
        points = self.repo.load_history(metric=metric, limit=limit)
        spec = UAC_METRICS[metric]
        return {
            "metric": metric,
            "spec": spec.to_dict(),
            "cadence_policy": "Irregular agency reporting observations preserved; zero artificial daily backfill.",
            "count": len(points),
            "observations": points,
        }

    def get_forecast_status(self, target: str, horizon: int = 5) -> dict[str, Any]:
        if target not in VALID_UAC_TARGETS:
            raise ValueError(
                f"Invalid UAC forecasting target '{target}'. Valid targets: {sorted(VALID_UAC_TARGETS)}"
            )
        diag = self.repo.load_research_diagnostics()
        bench_cfg = self.repo.load_benchmark_config()
        target_readiness = (diag.get("per_target_readiness") or {}).get(target, {})
        has_champion = self.repo.has_trained_uac_champion(target)
        return {
            "target": target,
            "requested_observation_horizon": horizon,
            "status": "ready" if has_champion else "pending_phase_0_3_benchmark",
            "has_trained_champion": has_champion,
            "target_spec": UAC_METRICS[target].to_dict(),
            "readiness": target_readiness,
            "benchmark_preparation": {
                "execution_status": bench_cfg.get("execution_status"),
                "prepared_observation_horizons": (bench_cfg.get("validation") or {}).get("observation_horizons"),
                "cadence_policy": (bench_cfg.get("validation") or {}).get("cadence_policy"),
                "model_families_prepared": bench_cfg.get("model_families_prepared"),
            },
            "points": [],
            "message": (
                "No Phase 0.3 UAC champion model has been benchmarked yet; "
                "refusing to fabricate predictions prior to walk-forward validation."
                if not has_champion
                else "Champion available."
            ),
        }
