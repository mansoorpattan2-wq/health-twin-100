"""
ExplainX AI — Pipeline Orchestrator.

Design rationale
-----------------
Consumes Phase 4's champion/challenger selection, benchmark diagnostics,
and Phase 2's Feature Store directly — no re-training, no re-benchmarking.

**The central architectural decision this orchestrator has to make,
stated plainly:** Phase 4's actual champion model is `seasonal_naive` — a
baseline that uses no engineered features at all. Every SHAP-based module
in this phase (Global/Local Explainability, Interaction Lab, Sensitivity
Lab, Counterfactual Engine) fundamentally requires a feature-based model
to explain. Faking a SHAP explanation for a model that has no features
would misrepresent what the model actually does.

The honest resolution, applied here:
1. The champion (`seasonal_naive`) is explained **natively** — its
   entire logic is "repeat the value from exactly one week ago," which
   is already a complete, exact, zero-ambiguity explanation. No SHAP
   is needed or appropriate for it, and the report says so explicitly.
2. The full SHAP-based explainability suite (Modules 1-5) is run against
   the **best feature-based challenger** from Phase 4 (selected by lowest
   MAE among challengers with `uses_engineered_features=True`) — clearly
   and repeatedly labeled throughout the report as "challenger model
   explainability," never presented as if it were explaining the champion.
3. Drift, Trust, and Responsible AI (Modules 6-8) run against whichever
   model was actually explained via SHAP (the challenger), since they
   depend on the SHAP-derived ranking-stability signal — this is stated
   explicitly in the report rather than silently assumed.

This is itself a Responsible AI finding worth surfacing, not just an
implementation detail: the most operationally trustworthy model
(seasonal_naive, per Phase 4's champion selection) is also the *least*
explainable via modern feature-attribution tooling, precisely because
its simplicity is what makes it robust. That tension is real and this
report names it rather than papering over it.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.explainability.configuration.explainability_config import ExplainabilityConfig
from src.explainability.counterfactual.counterfactual_engine import CounterfactualEngine
from src.explainability.drift.drift_lab import DriftLab
from src.explainability.global_explainability.global_explainer import GlobalExplainer
from src.explainability.global_explainability.interaction_lab import InteractionLab
from src.explainability.local.local_explainer import LocalExplainer
from src.explainability.monitoring.monitoring_snapshot import MonitoringSnapshot, MonitoringSnapshotStore
from src.explainability.reporting.explainability_report import ExplainabilityReportGenerator, ExplainabilityReportSections
from src.explainability.sensitivity.sensitivity_lab import SensitivityLab
from src.explainability.trust_engine.responsible_ai_checks import ResponsibleAIChecker
from src.explainability.trust_engine.trust_engine import TrustEngine
from src.explainability.visualization.explainability_visualization import ExplainabilityVisualizationStudio
from src.utils.exceptions import ExplanationComputationError
from src.utils.feature_alignment import align_features_and_target
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)

_FEATURE_BASED_MODEL_NAMES = {"linear_regression", "random_forest", "xgboost", "lightgbm", "catboost"}
_TREE_MODEL_NAMES = {"random_forest", "xgboost", "lightgbm", "catboost"}

_MODEL_CONSTRUCTORS = {
    "linear_regression": ("src.benchmarking.machine_learning.ml_models", "LinearRegressionForecaster"),
    "random_forest": ("src.benchmarking.machine_learning.ml_models", "RandomForestForecaster"),
    "xgboost": ("src.benchmarking.machine_learning.ml_models", "XGBoostForecaster"),
    "lightgbm": ("src.benchmarking.machine_learning.ml_models", "LightGBMForecaster"),
    "catboost": ("src.benchmarking.machine_learning.ml_models", "CatBoostForecaster"),
}


@dataclass
class ExplainabilityPipelineResult:
    run_id: str
    champion_model: str
    explainability_target_model: str
    explainability_target_is_champion: bool
    trust_score: float
    report_paths: dict[str, str]
    figure_paths: list[str]


class ExplainabilityPipeline:
    """Orchestrates the full Phase 5 ExplainX AI flow against Phase 4's champion/challenger set."""

    def __init__(self, config: ExplainabilityConfig):
        self.config = config
        self.global_explainer = GlobalExplainer(
            config.global_explainability.top_k_features, config.global_explainability.n_bootstrap_samples,
            config.global_explainability.bootstrap_fraction, config.global_explainability.random_state,
        )
        self.interaction_lab = InteractionLab(config.interaction.top_k_for_interactions, config.interaction.max_samples_for_interactions)
        self.local_explainer = LocalExplainer()
        self.sensitivity_lab = SensitivityLab(config.sensitivity.perturbation_fractions, config.sensitivity.n_curve_points)
        self.counterfactual_engine = CounterfactualEngine(config.counterfactual.max_features_to_change, config.counterfactual.max_search_steps)
        self.drift_lab = DriftLab(config.drift.early_window_fraction, config.drift.psi_warning_threshold, config.drift.psi_critical_threshold)
        self.trust_engine = TrustEngine(config.trust)
        self.responsible_ai_checker = ResponsibleAIChecker()
        self.visualization = ExplainabilityVisualizationStudio(config.paths.figures_dir)
        self.report_generator = ExplainabilityReportGenerator()
        self.monitoring_store = MonitoringSnapshotStore(config.paths.monitoring_dir)

    def run(self, feature_store_path: str) -> ExplainabilityPipelineResult:
        run_id = bind_run_id()
        logger.info("ExplainX AI pipeline starting", extra={"run_id": run_id})

        benchmark_diagnostics = self._load_json(self.config.paths.benchmark_diagnostics_path)
        research_diagnostics = self._load_json(self.config.paths.research_diagnostics_path)

        champion_info = benchmark_diagnostics.get("champion_selection", {}).get("champion")
        if not champion_info:
            raise ExplanationComputationError("No champion model found in Phase 4 benchmark diagnostics")
        champion_name = champion_info["model_name"]

        target_name, target_info, is_champion = self._select_explainability_target(benchmark_diagnostics, champion_name)

        raw_df = pd.read_csv(self.config.paths.processed_data_path)
        date_col, target_col = self.config.schema.date_column, self.config.schema.target_column
        feature_df = pd.read_csv(feature_store_path)
        aligned = align_features_and_target(
            raw_df,
            feature_df,
            date_column=date_col,
            target_column=target_col,
            original_cols=set(raw_df.columns),
        )
        y = aligned.y
        X = aligned.X.fillna(0)
        dates = aligned.dates.astype(str)

        fitted_model = self._fit_target_model(target_name, target_info, y, X)

        global_report = self.global_explainer.explain(target_name, fitted_model, X, y)
        interaction_report = None
        if target_name in _TREE_MODEL_NAMES:
            try:
                interaction_report = self.interaction_lab.analyze(target_name, fitted_model, X, global_report.top_drivers + [f for f, _ in global_report.shap_importance[5:8]])
            except ExplanationComputationError as exc:
                logger.warning(
                    f"interaction lab failed for '{target_name}' ({exc}) — this is a known XGBoost 3.x / SHAP "
                    f"shap_interaction_values shape-check incompatibility (see docs/explainability README, "
                    f"Bugs section), not specific to this dataset; falling back to LightGBM for interaction "
                    f"analysis if it is available among Phase 4's benchmarked models",
                    extra={"stage": "explainability_pipeline"},
                )
                interaction_report = self._try_lightgbm_interaction_fallback(benchmark_diagnostics, y, X, global_report)

        n_local = self.config.local_explainability.n_local_examples
        local_row_indices = list(range(len(X) - n_local, len(X)))
        local_explanations = self.local_explainer.explain_rows(target_name, fitted_model, X, dates, local_row_indices)

        top_features = global_report.top_drivers
        sensitivity_report = self.sensitivity_lab.analyze(target_name, fitted_model, X, len(X) - 1, top_features)

        counterfactuals = [
            self.counterfactual_engine.generate(fitted_model, X, len(X) - 1, top_features, change)
            for change in self.config.counterfactual.target_relative_changes
        ]

        early_ranking = [f for f, _ in self._shap_importance_on_slice(target_name, fitted_model, X.iloc[: len(X) // 2])]
        late_ranking = [f for f, _ in self._shap_importance_on_slice(target_name, fitted_model, X.iloc[len(X) // 2:])]
        fold_maes = self._extract_fold_maes(benchmark_diagnostics, target_name)
        drift_report = self.drift_lab.analyze(target_name, fitted_model, X, early_ranking, late_ranking, fold_maes)

        responsible_ai_report = self.responsible_ai_checker.check(fitted_model, X, top_features, global_report.shap_importance, global_report.ranking_stability)

        trust_report = self._compute_trust(target_name, benchmark_diagnostics, research_diagnostics, global_report, drift_report)

        figure_paths = self._generate_visualizations(global_report, local_explanations, interaction_report, sensitivity_report, trust_report, drift_report)

        sections = self._build_report_sections(
            champion_name, target_name, is_champion, global_report, local_explanations, interaction_report,
            sensitivity_report, counterfactuals, drift_report, trust_report, responsible_ai_report,
        )
        report_paths = self.report_generator.save(sections, run_id, self.config.pipeline_version, self.config.paths.reports_dir)

        self._persist_raw_artifacts(
            global_report, local_explanations, interaction_report, sensitivity_report,
            counterfactuals, drift_report, trust_report, responsible_ai_report,
        )

        snapshot = MonitoringSnapshot(
            snapshot_id=MonitoringSnapshotStore.build_snapshot_id(), created_at=pd.Timestamp.utcnow().isoformat(),
            model_name=target_name, trust_score=trust_report.trust_score, confidence_level=trust_report.confidence_level,
            prediction_drift_psi=drift_report.prediction_drift_psi, prediction_drift_severity=drift_report.prediction_drift_severity,
            importance_drift_correlation=drift_report.importance_drift_correlation,
            n_significant_feature_drifts=sum(1 for f in drift_report.feature_drift if f.severity == "significant"),
        )
        self.monitoring_store.save(snapshot)

        logger.info("ExplainX AI pipeline complete", extra={"run_id": run_id, "trust_score": trust_report.trust_score})

        return ExplainabilityPipelineResult(
            run_id=run_id, champion_model=champion_name, explainability_target_model=target_name,
            explainability_target_is_champion=is_champion, trust_score=trust_report.trust_score,
            report_paths=report_paths, figure_paths=figure_paths,
        )

    # ------------------------------------------------------------------

    def _load_json(self, path: str) -> dict:
        p = Path(path)
        if not p.exists():
            raise ExplanationComputationError(f"Required upstream diagnostics file not found: {p}")
        return json.loads(p.read_text(encoding="utf-8"))

    def _select_explainability_target(self, benchmark_diagnostics: dict, champion_name: str) -> tuple[str, dict, bool]:
        if champion_name in _FEATURE_BASED_MODEL_NAMES:
            champion_result = benchmark_diagnostics["validation_results"][champion_name]
            return champion_name, champion_result, True

        logger.info(
            f"Champion '{champion_name}' uses no engineered features — selecting the best feature-based "
            f"challenger for SHAP-based explainability instead (see module docstring for rationale)",
            extra={"stage": "explainability_pipeline"},
        )
        candidates = [
            (name, result) for name, result in benchmark_diagnostics["validation_results"].items()
            if name in _FEATURE_BASED_MODEL_NAMES and result.get("horizon_results")
        ]
        if not candidates:
            raise ExplanationComputationError("No feature-based model available in Phase 4 results to explain")

        def reference_mae(item):
            name, result = item
            horizons = result["horizon_results"]
            first_horizon = sorted(horizons.keys(), key=lambda h: int(h))[0]
            return horizons[first_horizon]["metrics"]["mae"]

        best_name, best_result = min(candidates, key=reference_mae)
        return best_name, best_result, False

    def _fit_target_model(self, model_name: str, model_info: dict, y: pd.Series, X: pd.DataFrame):
        import importlib
        module_path, class_name = _MODEL_CONSTRUCTORS[model_name]
        model_cls = getattr(importlib.import_module(module_path), class_name)
        params = model_info.get("params", {})
        # params logged by Phase 4 may include keys not accepted by the constructor (e.g. defaults
        # already baked in); filter to what the constructor actually accepts for robustness.
        import inspect
        accepted = set(inspect.signature(model_cls.__init__).parameters) - {"self"}
        filtered_params = {k: v for k, v in params.items() if k in accepted}
        model = model_cls(**filtered_params)
        model.fit(y, X)
        return model.fitted_estimator

    def _shap_importance_on_slice(self, model_name: str, fitted_estimator, X_slice: pd.DataFrame):
        import shap
        if model_name in _TREE_MODEL_NAMES:
            explainer = shap.TreeExplainer(fitted_estimator)
        else:
            explainer = shap.LinearExplainer(fitted_estimator, X_slice)
        shap_values = explainer.shap_values(X_slice)
        mean_abs = np.abs(shap_values).mean(axis=0)
        return sorted(zip(X_slice.columns, mean_abs), key=lambda kv: -kv[1])

    def _try_lightgbm_interaction_fallback(self, benchmark_diagnostics: dict, y: pd.Series, X: pd.DataFrame, global_report):
        """
        Fallback used when the primary explainability target's SHAP interaction
        computation fails for reasons unrelated to this dataset (e.g. the known
        XGBoost 3.x / SHAP shap_interaction_values shape-check incompatibility).
        Fits LightGBM (if it was benchmarked in Phase 4) fresh on the same data
        purely for interaction analysis, clearly labeled in the resulting report
        as a substitute — never silently presented as the primary target's own
        interaction structure.
        """
        if "lightgbm" not in benchmark_diagnostics.get("validation_results", {}):
            logger.warning("no lightgbm result available in Phase 4 diagnostics for interaction fallback", extra={"stage": "explainability_pipeline"})
            return None
        try:
            lgbm_info = benchmark_diagnostics["validation_results"]["lightgbm"]
            lgbm_estimator = self._fit_target_model("lightgbm", lgbm_info, y, X)
            return self.interaction_lab.analyze(
                "lightgbm", lgbm_estimator, X, global_report.top_drivers + [f for f, _ in global_report.shap_importance[5:8]]
            )
        except Exception as exc:  # noqa: BLE001 — fallback failing should not abort the whole pipeline
            logger.warning(f"lightgbm interaction fallback also failed: {exc}", extra={"stage": "explainability_pipeline"})
            return None

    def _extract_fold_maes(self, benchmark_diagnostics: dict, model_name: str) -> list[float] | None:
        result = benchmark_diagnostics.get("validation_results", {}).get(model_name)
        if not result:
            return None
        horizons = result.get("horizon_results", {})
        if not horizons:
            return None
        first_horizon = sorted(horizons.keys(), key=lambda h: int(h))[0]
        return horizons[first_horizon].get("fold_maes") or None

    def _compute_trust(self, model_name, benchmark_diagnostics, research_diagnostics, global_report, drift_report):
        result = benchmark_diagnostics["validation_results"][model_name]
        horizons = result["horizon_results"]
        first_horizon = sorted(horizons.keys(), key=lambda h: int(h))[0]
        model_stability_cv = horizons[first_horizon]["prediction_stability_cv"]

        reliability = next(
            (r for r in benchmark_diagnostics.get("reliability_reports", []) if r["model_name"] == model_name), None
        )
        if reliability:
            residual_std = reliability["residual_std"]
            baseline_scale = abs(horizons[first_horizon]["metrics"]["mae"]) + 1e-6
            prediction_confidence = max(0.0, 1.0 - min(1.0, residual_std / (3 * baseline_scale)))
        else:
            prediction_confidence = 0.5

        data_quality_score = research_diagnostics.get("dataset_intelligence", {}).get("dataset_health_score", 0.75)
        forecast_readiness_score = research_diagnostics.get("forecast_readiness", {}).get("overall_score", 0.65)

        return self.trust_engine.score(
            model_stability_cv=model_stability_cv, explanation_consistency=global_report.ranking_stability,
            prediction_confidence=prediction_confidence, data_quality_score=data_quality_score,
            forecast_readiness_score=forecast_readiness_score,
        )

    def _generate_visualizations(self, global_report, local_explanations, interaction_report, sensitivity_report, trust_report, drift_report) -> list[str]:
        paths = []
        paths.append(self.visualization.plot_shap_summary(global_report))
        for explanation in local_explanations[:3]:
            paths.append(self.visualization.plot_waterfall(explanation))
            paths.append(self.visualization.plot_force(explanation))
            paths.append(self.visualization.plot_decision(explanation))
        if interaction_report:
            paths.append(self.visualization.plot_interaction_heatmap(interaction_report))
        paths.append(self.visualization.plot_trust_dashboard(trust_report))
        paths.append(self.visualization.plot_sensitivity_curves(sensitivity_report))
        paths.append(self.visualization.plot_drift_timeline(drift_report))
        return paths

    def _build_report_sections(
        self, champion_name, target_name, is_champion, global_report, local_explanations, interaction_report,
        sensitivity_report, counterfactuals, drift_report, trust_report, responsible_ai_report,
    ) -> ExplainabilityReportSections:
        champion_note = (
            f"The champion model (`{champion_name}`) is explained directly below."
            if is_champion else
            f"**Important:** the Phase 4 champion model is `{champion_name}`, a baseline that uses no "
            f"engineered features and therefore has no SHAP-based explanation to compute — its entire "
            f"logic is natively transparent ('repeat the value from exactly one week ago'), which is "
            f"itself its explanation. The SHAP-based analysis throughout this report is instead run "
            f"against `{target_name}`, the best feature-based **challenger** from Phase 4, explicitly for "
            f"demonstration and comparison — it is not a substitute explanation of the champion's behavior."
        )

        executive_summary = (
            f"{champion_note} Trust Score for `{target_name}`: {trust_report.trust_score:.0f}/100 "
            f"({trust_report.confidence_level})."
        )
        champion_model_explanation = (
            f"`{champion_name}` forecasts by repeating the value observed exactly one seasonal period "
            f"(7 days) earlier — a fully transparent, deterministic rule with no learned parameters and "
            f"no feature dependency, per Phase 4's Model Card for this model."
            if not is_champion else "See Global Drivers below."
        )

        return ExplainabilityReportSections(
            executive_summary=executive_summary,
            champion_model_explanation=champion_model_explanation,
            global_drivers=global_report.to_markdown(),
            local_prediction_analysis="\n".join(e.to_markdown() for e in local_explanations),
            interaction_findings=(
                (
                    f"*Note: interaction analysis below uses `{interaction_report.model_name}` as a fallback "
                    f"(XGBoost's SHAP interaction computation failed — see Limitations), not `{target_name}`.*\n\n"
                    if interaction_report and interaction_report.model_name != target_name else ""
                ) + (interaction_report.to_markdown() if interaction_report else "Not computed for this model family.")
            ),
            sensitivity_analysis=sensitivity_report.to_markdown(),
            counterfactual_examples="\n".join(c.to_markdown() for c in counterfactuals),
            drift_assessment=drift_report.to_markdown(),
            trust_score=trust_report.to_markdown(),
            responsible_ai_notes=responsible_ai_report.to_markdown(),
            operational_interpretation=(
                f"For `{target_name}`, the top operational drivers ({', '.join(global_report.top_drivers[:3])}) "
                f"should be monitored for data-quality issues with elevated priority, since forecast quality "
                f"depends on them most heavily."
            ),
            limitations=(
                "- SHAP-based modules apply only to feature-based models; the actual Phase 4 champion "
                "(a baseline) is explained natively instead, not via SHAP — see the executive summary.\n"
                "- Interaction analysis is capped to the top-K features and a row subsample for runtime reasons.\n"
                "- Counterfactual search is greedy and bounded to historically observed feature ranges; "
                "it may not find a counterfactual for large requested changes.\n"
                "- Drift analysis compares only two halves of available history, not a continuous timeline."
            ),
            future_work=(
                "- Feed this report's trust score and drift snapshot into Phase 6's Decision Intelligence Engine.\n"
                "- Re-run this pipeline whenever Phase 4 promotes a new champion, so explainability always "
                "tracks the currently deployed model.\n"
                "- If a future feature-based model becomes champion, this pipeline explains it directly with "
                "no configuration change needed."
            ),
        )

    def _persist_raw_artifacts(self, global_report, local_explanations, interaction_report, sensitivity_report, counterfactuals, drift_report, trust_report, responsible_ai_report) -> None:
        reports_dir = Path(self.config.paths.reports_dir)
        reports_dir.mkdir(parents=True, exist_ok=True)
        artifacts = {
            "global_explanation": global_report.to_dict(),
            "local_explanations": [e.to_dict() for e in local_explanations],
            "interaction_report": interaction_report.to_dict() if interaction_report else None,
            "sensitivity_report": sensitivity_report.to_dict(),
            "counterfactuals": [c.to_dict() for c in counterfactuals],
            "drift_report": drift_report.to_dict(),
            "trust_report": trust_report.to_dict(),
            "responsible_ai_report": responsible_ai_report.to_dict(),
        }
        (reports_dir / "explainability_diagnostics.json").write_text(json.dumps(artifacts, indent=2, default=str), encoding="utf-8")


def run_explainability_pipeline(config_path: str, feature_store_path: str) -> ExplainabilityPipelineResult:
    """Convenience entry point: load config from YAML and execute the ExplainX AI pipeline."""
    config = ExplainabilityConfig.from_yaml(config_path)
    pipeline = ExplainabilityPipeline(config)
    return pipeline.run(feature_store_path)
