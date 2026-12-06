"""Application services for UAC domain intelligence, readiness, history, and forecast status."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.domain.uac import VALID_UAC_METRICS, VALID_UAC_TARGETS, build_uac_domain_metadata
from app.infrastructure.integrations.uac_integration import UACArtifactRepository
from src.uac.domain import UAC_METRICS

_INSIGHTS_CACHE: dict[tuple[str, str, int], dict[str, Any]] = {}
_FORECAST_CACHE: dict[tuple[str, str, str, int, int], dict[str, Any]] = {}
_EXPLAIN_CACHE: dict[tuple[str, str, str, int, int, int], dict[str, Any]] = {}
_BENCH_CACHE: dict[tuple[str, int], dict[str, Any]] = {}
_RELIABILITY_CACHE: dict[tuple[str, int], dict[str, Any]] = {}
_CHAMPIONS_CACHE: dict[tuple[str, int], dict[str, Any]] = {}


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

    def get_forecast_status(
        self,
        target: str,
        horizon: int = 1,
        horizon_type: str = "obs",
    ) -> dict[str, Any]:
        if target not in VALID_UAC_TARGETS:
            raise ValueError(
                f"Invalid UAC forecasting target '{target}'. Valid targets: {sorted(VALID_UAC_TARGETS)}"
            )
        from src.uac.serving import UACForecastServer

        h_key = UACForecastServer.resolve_horizon_key(horizon_type, int(horizon))
        csv_p = Path(self.repo.root) / "data/uac_processed/uac_processed_latest.csv"
        idx_p = Path(self.repo.root) / f"data/uac_model_registry/champion_{target}__{h_key}.json"
        csv_mt = csv_p.stat().st_mtime_ns if csv_p.exists() else -1
        idx_mt = idx_p.stat().st_mtime_ns if idx_p.exists() else -1
        ck = (str(self.repo.root), target, h_key, csv_mt, idx_mt)
        if ck in _FORECAST_CACHE:
            return dict(_FORECAST_CACHE[ck])

        server = UACForecastServer(self.repo.root)
        served = server.forecast(target=target, horizon_type=horizon_type, horizon_value=horizon)
        payload = served.to_public_dict()
        # Preserve clean structured aliases matching Section 14 API spec without exposing paths
        payload["forecast_origin"] = served.origin_timestamp
        payload["forecast_timestamp"] = served.expected_observation_timestamp
        payload["forecast_value"] = served.point_forecast
        payload["lower_bound"] = served.lower_bound_80
        payload["upper_bound"] = served.upper_bound_80
        payload["has_trained_champion"] = served.status == "ready"
        payload["points"] = (
            [
                {
                    "date": served.expected_observation_timestamp,
                    "forecast": served.point_forecast,
                    "lower": served.lower_bound_80,
                    "upper": served.upper_bound_80,
                }
            ]
            if served.status == "ready" and served.point_forecast is not None
            else []
        )
        _FORECAST_CACHE[ck] = payload
        return dict(payload)

    def list_champions(self) -> dict[str, Any]:
        reg_dir = Path(self.repo.root) / "data/uac_model_registry"
        reg_mt = reg_dir.stat().st_mtime_ns if reg_dir.exists() else -1
        ck = (str(self.repo.root), reg_mt)
        if ck in _CHAMPIONS_CACHE:
            return dict(_CHAMPIONS_CACHE[ck])
        from src.uac.serving import UACForecastServer

        champions = UACForecastServer(self.repo.root).list_available_champions()
        payload = {"count": len(champions), "champions": champions}
        _CHAMPIONS_CACHE[ck] = payload
        return dict(payload)

    def get_benchmark_overview(self) -> dict[str, Any]:
        bench_p = Path(self.repo.root) / "reports/uac_benchmark_suite/uac_benchmark_results.json"
        bench_mt = bench_p.stat().st_mtime_ns if bench_p.exists() else -1
        ck = (str(self.repo.root), bench_mt)
        if ck in _BENCH_CACHE:
            return dict(_BENCH_CACHE[ck])

        raw = self.repo.load_benchmark_results()
        # Sanitize to strip any local filesystem paths while preserving full scientific metadata
        audit = dict(raw.get("integrity_audit") or {})
        audit.pop("dataset_path", None)
        if "dataset_sha256" in audit:
            audit["dataset_version"] = str(audit.pop("dataset_sha256"))[:16]
        targets_summary = {}
        for t, tinfo in (raw.get("targets") or {}).items():
            horizons_clean = {}
            for hk, hinfo in (tinfo.get("horizons") or {}).items():
                horizons_clean[hk] = {
                    "horizon_key": hk,
                    "horizon_type": hinfo.get("horizon_type"),
                    "horizon_value": hinfo.get("horizon_value"),
                    "eligible_pairs": hinfo.get("eligible_pairs"),
                    "exact_calendar_matches": hinfo.get("exact_calendar_matches"),
                    "common_origins_count": hinfo.get("common_origins_count"),
                    "champion_selection": hinfo.get("champion_selection"),
                }
            targets_summary[t] = {
                "obs5_seasonality_strength": tinfo.get("obs5_seasonality_strength"),
                "sarima_eligible": tinfo.get("sarima_eligible"),
                "ml_target_formulation": tinfo.get("ml_target_formulation"),
                "excluded_models": tinfo.get("excluded_models"),
                "horizons": horizons_clean,
            }
        out = {
            "run_id": raw.get("run_id"),
            "generated_at_utc": raw.get("generated_at_utc"),
            "pipeline_version": raw.get("pipeline_version"),
            "integrity_audit": audit,
            "deep_learning_gate": raw.get("deep_learning_gate"),
            "cross_target_analysis": raw.get("cross_target_analysis"),
            "targets": targets_summary,
        }
        _BENCH_CACHE[ck] = out
        return dict(out)

    # ------------------------------------------------------------------
    # Phase 0.4: ExplainX & Forecast Reliability
    # ------------------------------------------------------------------

    def _validate_target(self, target: str) -> None:
        if target not in VALID_UAC_TARGETS:
            raise ValueError(
                f"Invalid UAC forecasting target '{target}'. Valid targets: {sorted(VALID_UAC_TARGETS)}"
            )

    def get_explanation(
        self,
        target: str,
        horizon: int = 1,
        horizon_type: str = "obs",
        use_cache: bool = True,
    ) -> dict[str, Any]:
        self._validate_target(target)
        from src.uac.explainx import UACExplainXEngine
        from src.uac.serving import UACForecastServer

        h_key = UACForecastServer.resolve_horizon_key(horizon_type, int(horizon))
        root_p = Path(self.repo.root)
        csv_p = root_p / "data/uac_processed/uac_processed_latest.csv"
        idx_p = root_p / f"data/uac_model_registry/champion_{target}__{h_key}.json"
        exp_p = root_p / "reports/uac_explainability/uac_explainx_summary.json"
        ck = (
            str(root_p),
            target,
            h_key,
            csv_p.stat().st_mtime_ns if csv_p.exists() else -1,
            idx_p.stat().st_mtime_ns if idx_p.exists() else -1,
            exp_p.stat().st_mtime_ns if exp_p.exists() else -1,
        )
        if use_cache and ck in _EXPLAIN_CACHE:
            return dict(_EXPLAIN_CACHE[ck])

        engine = UACExplainXEngine(self.repo.root)
        res = engine.explain(
            target=target,
            horizon_type=horizon_type,
            horizon_value=horizon,
            use_cache=use_cache,
        )
        payload = res.to_public_dict()
        if use_cache:
            _EXPLAIN_CACHE[ck] = payload
        return dict(payload)

    def get_reliability_overview(self) -> dict[str, Any]:
        rel_p = Path(self.repo.root) / "reports/uac_explainability/uac_reliability_report.json"
        rel_mt = rel_p.stat().st_mtime_ns if rel_p.exists() else -1
        ck = (str(self.repo.root), rel_mt)
        if ck in _RELIABILITY_CACHE:
            return dict(_RELIABILITY_CACHE[ck])

        report = self.repo.load_reliability_report()
        compact_targets = {}
        for t, tinfo in (report.get("targets") or {}).items():
            compact_targets[t] = {
                "mean_reliability_indicator": tinfo.get("mean_reliability_indicator"),
                "min_reliability_indicator": tinfo.get("min_reliability_indicator"),
                "max_reliability_indicator": tinfo.get("max_reliability_indicator"),
                "horizons": [
                    {
                        "horizon_key": h.get("horizon_key"),
                        "champion_model": h.get("champion_model"),
                        "model_category": h.get("model_category"),
                        "reliability_indicator": h.get("reliability_indicator"),
                        "reliability_band": h.get("reliability_band"),
                        "confidence_band": h.get("confidence_band"),
                        "component_scores": h.get("component_scores"),
                        "small_sample_calibration_warning": h.get("small_sample_calibration_warning"),
                    }
                    for h in (tinfo.get("horizons") or [])
                ],
            }
        out = {
            "pipeline_version": report.get("pipeline_version"),
            "generated_at_utc": report.get("generated_at_utc"),
            "indicator_definition": report.get("indicator_definition"),
            "empirical_validation": report.get("empirical_validation"),
            "interval_comparison_summary": report.get("interval_comparison_summary"),
            "targets": compact_targets,
        }
        _RELIABILITY_CACHE[ck] = out
        return dict(out)

    def get_target_reliability(
        self,
        target: str,
        horizon: int | None = None,
        horizon_type: str = "obs",
    ) -> dict[str, Any]:
        self._validate_target(target)
        report = self.repo.load_reliability_report()
        t_data = (report.get("targets") or {}).get(target)
        if t_data is None:
            raise FileNotFoundError(f"Reliability data unavailable for target '{target}'.")
        if horizon is not None:
            from src.uac.serving import UACForecastServer

            h_key = UACForecastServer.resolve_horizon_key(horizon_type, int(horizon))
            for rec in t_data.get("horizons") or []:
                if rec.get("horizon_key") == h_key:
                    return rec
            raise ValueError(f"Horizon '{h_key}' unavailable for target '{target}'.")
        return {
            "target": target,
            "indicator_definition": report.get("indicator_definition"),
            **t_data,
        }

    def get_target_diagnostics(
        self,
        target: str,
        horizon: int | None = None,
        horizon_type: str = "obs",
    ) -> dict[str, Any]:
        self._validate_target(target)
        report = self.repo.load_residual_diagnostics()
        t_data = (report.get("targets") or {}).get(target)
        if t_data is None:
            raise FileNotFoundError(f"Residual diagnostics unavailable for target '{target}'.")
        if horizon is not None:
            from src.uac.serving import UACForecastServer

            h_key = UACForecastServer.resolve_horizon_key(horizon_type, int(horizon))
            if h_key not in t_data:
                raise ValueError(f"Diagnostics for horizon '{h_key}' unavailable for target '{target}'.")
            return t_data[h_key]
        return {
            "target": target,
            "pipeline_version": report.get("pipeline_version"),
            "generated_at_utc": report.get("generated_at_utc"),
            "horizons": t_data,
        }

    def get_drift_monitoring(self) -> dict[str, Any]:
        return self.repo.load_drift_monitoring()

    def get_regime_analysis(self) -> dict[str, Any]:
        return self.repo.load_regime_analysis()

    def get_interval_calibration(
        self,
        target: str,
        horizon: int | None = None,
        horizon_type: str = "obs",
    ) -> dict[str, Any]:
        self._validate_target(target)
        report = self.repo.load_interval_calibration_report()
        t_data = (report.get("targets") or {}).get(target)
        if t_data is None:
            raise FileNotFoundError(f"Interval calibration report unavailable for target '{target}'.")
        if horizon is not None:
            from src.uac.serving import UACForecastServer

            h_key = UACForecastServer.resolve_horizon_key(horizon_type, int(horizon))
            if h_key not in t_data:
                raise ValueError(f"Interval calibration unavailable for '{h_key}' on '{target}'.")
            return t_data[h_key]
            return {
            "target": target,
            "pipeline_version": report.get("pipeline_version"),
            "generated_at_utc": report.get("generated_at_utc"),
            "summary": report.get("summary"),
            "horizons": t_data,
        }

    # ------------------------------------------------------------------
    # Phase 0.5: Decision Intelligence & Scenario Simulation
    # ------------------------------------------------------------------

    def get_decision_insights(
        self,
        horizon: int = 1,
        horizon_type: str = "obs",
    ) -> dict[str, Any]:
        from src.uac.serving import UACForecastServer

        h_key = UACForecastServer.resolve_horizon_key(horizon_type, int(horizon))
        root_p = Path(self.repo.root)
        summary_p = root_p / "reports/uac_decision_engine/uac_decision_insights_summary.json"
        csv_p = root_p / "data/uac_processed/uac_processed_latest.csv"
        mtime_sig = (summary_p.stat().st_mtime_ns if summary_p.exists() else 0) + (
            csv_p.stat().st_mtime_ns if csv_p.exists() else 0
        )
        ck = (str(root_p), h_key, mtime_sig)
        if ck in _INSIGHTS_CACHE:
            return _INSIGHTS_CACHE[ck]

        if summary_p.exists():
            try:
                raw_sum = json.loads(summary_p.read_text(encoding="utf-8"))
                horizons_map = raw_sum.get("horizons") or {}
                for hk_item, hd_item in horizons_map.items():
                    if hd_item and len(hd_item.get("targets") or {}) == len(VALID_UAC_TARGETS):
                        _INSIGHTS_CACHE[(str(root_p), str(hk_item), mtime_sig)] = hd_item
                if ck in _INSIGHTS_CACHE:
                    return _INSIGHTS_CACHE[ck]
            except Exception:
                pass

        from src.uac.decision_intelligence import UACDecisionIntelligenceEngine

        engine = UACDecisionIntelligenceEngine(self.repo.root)
        computed = engine.build_all_insights(horizon_type=horizon_type, horizon_value=horizon)
        _INSIGHTS_CACHE[ck] = computed
        return computed

    def get_target_decision_insights(
        self,
        target: str,
        horizon: int = 1,
        horizon_type: str = "obs",
    ) -> dict[str, Any]:
        self._validate_target(target)
        all_h = self.get_decision_insights(horizon=horizon, horizon_type=horizon_type)
        t_data = (all_h.get("targets") or {}).get(target)
        if t_data is not None:
            return t_data
        from src.uac.decision_intelligence import UACDecisionIntelligenceEngine

        engine = UACDecisionIntelligenceEngine(self.repo.root)
        return engine.build_target_insight(target=target, horizon_type=horizon_type, horizon_value=horizon)

    def get_decision_summary(
        self,
        horizon: int = 1,
        horizon_type: str = "obs",
    ) -> dict[str, Any]:
        all_ins = self.get_decision_insights(horizon=horizon, horizon_type=horizon_type)
        targets_overview = {}
        for t, tinfo in all_ins["targets"].items():
            itp = tinfo["interpretation"]
            fs = itp.get("forecast_summary", {})
            unc = itp.get("uncertainty_context", {})
            pi80 = unc.get("prediction_interval_80") or {}
            targets_overview[t] = {
                "status": tinfo["status"],
                "champion_model": (itp.get("provenance") or {}).get("champion_model"),
                "latest_observed": (itp.get("historical_context") or {}).get("latest_observed_value"),
                "point_forecast": fs.get("point_forecast"),
                "forecast_direction": fs.get("forecast_direction"),
                "raw_calibrated_80": [
                    pi80.get("raw_calibrated_lower"),
                    pi80.get("raw_calibrated_upper"),
                ]
                if pi80.get("status") == "ready"
                else None,
                "reliability_indicator": unc.get("reliability_indicator"),
                "reliability_band": unc.get("reliability_band"),
                "signal_count": len(tinfo["operational_signals"]),
            }
        return {
            "pipeline_version": all_ins["pipeline_version"],
            "generated_at_utc": all_ins["generated_at_utc"],
            "horizon_key": all_ins["horizon_key"],
            "signal_counts_by_severity": all_ins["signal_counts_by_severity"],
            "total_signals": all_ins["total_signals"],
            "total_recommendations": all_ins["total_recommendations"],
            "targets_overview": targets_overview,
            "top_recommendations": all_ins["recommendations"][:8],
            "domain_guardrails": all_ins["domain_guardrails"],
            "non_causal_boundary": all_ins["non_causal_boundary"],
        }

    def create_and_persist_scenario(
        self,
        req_data: dict[str, Any],
        created_by: str,
        scenario_repo: Any,
    ) -> dict[str, Any]:
        from src.uac.scenario_simulation import ScenarioRequestSpec, UACScenarioSimulator

        sim = UACScenarioSimulator(self.repo.root)
        spec = ScenarioRequestSpec(**req_data)
        payload = sim.run_scenario(spec, created_by=created_by)
        return scenario_repo.save(payload)

    def list_scenarios(
        self,
        scenario_repo: Any,
        limit: int = 50,
        target: str | None = None,
    ) -> dict[str, Any]:
        if target is not None:
            self._validate_target(target)
        items = scenario_repo.list_scenarios(limit=limit, target=target)
        return {"count": len(items), "scenarios": items}

    def get_scenario(self, scenario_id: str, scenario_repo: Any) -> dict[str, Any]:
        found = scenario_repo.get_by_scenario_id(scenario_id)
        if found is None:
            raise KeyError(f"Scenario '{scenario_id}' not found.")
        return found

    def compare_scenarios(
        self,
        scenario_ids: list[str] | None,
        inline_requests: list[dict[str, Any]] | None,
        created_by: str,
        scenario_repo: Any,
    ) -> dict[str, Any]:
        from src.uac.scenario_simulation import ScenarioRequestSpec, UACScenarioSimulator

        sim = UACScenarioSimulator(self.repo.root)
        loaded: list[dict[str, Any]] = []
        if scenario_ids:
            for sid in scenario_ids:
                item = scenario_repo.get_by_scenario_id(sid)
                if item is None:
                    raise KeyError(f"Persisted scenario '{sid}' not found.")
                loaded.append(item)
        elif inline_requests:
            for rq in inline_requests:
                spec = ScenarioRequestSpec(**rq)
                loaded.append(sim.run_scenario(spec, created_by=created_by))
        return sim.compare_scenarios(loaded)

    def generate_pdf_report(
        self,
        report_type: str = "executive",
        target: str | None = None,
        horizon_key: str = "cal_7d",
        date_start: str | None = None,
        date_end: str | None = None,
        scenario_repo: Any = None,
        generated_by: str | None = None,
    ) -> bytes:
        if target is not None:
            self._validate_target(target)
        from src.uac.pdf_reporting import UACPDFReportGenerator

        saved_scenarios = None
        if scenario_repo is not None and report_type in {"executive", "scenario_comparison"}:
            summaries = scenario_repo.list_scenarios(limit=10, target=target)
            if summaries:
                saved_scenarios = [
                    full
                    for s in summaries
                    for full in [scenario_repo.get_by_scenario_id(s["scenario_id"])]
                    if full is not None
                ]

        gen = UACPDFReportGenerator(self.repo.root)
        return gen.generate_pdf_bytes(
            report_type=report_type,
            target=target,
            horizon_key=horizon_key,
            date_start=date_start,
            date_end=date_end,
            scenarios=saved_scenarios,
            generated_by=generated_by,
        )


def prewarm_uac_caches() -> None:
    """Preload read-only UAC reports and dataset into bounded caches at startup."""
    svc = UACDomainService()
    for fn in (
        lambda: svc.get_metric_history("hhs_care_population", limit=90),
        lambda: svc.get_decision_insights(horizon=7, horizon_type="cal"),
        svc.get_reliability_overview,
        svc.get_drift_monitoring,
        svc.get_regime_analysis,
        svc.get_benchmark_overview,
        svc.list_champions,
        lambda: svc.get_interval_calibration("hhs_care_population"),
    ):
        try:
            fn()
        except FileNotFoundError:
            continue
