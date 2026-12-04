"""
Forecast Benchmark Suite — Pipeline Orchestrator.

Design rationale
-----------------
Consumes Phase 1's processed dataset, Phase 2's Feature Store output, and
Phase 3's `forecast_lab_diagnostics.json` directly — it does not
re-ingest, re-engineer features, or re-run statistical diagnostics.
Exactly as instructed, previous phases' outputs configure this phase's
models: the Stationarity Lab's recommended transformation sets ARIMA/
SARIMA's differencing order, the Seasonality Lab's dominant strength
gates ETS's seasonal component, and the Strategy Engine's recommended
model families feed directly into the Champion Selection Engine's
readiness-alignment score.

**Scope decision, stated plainly:** this pipeline benchmarks one primary
target column end-to-end (configurable; defaults to the first entry in
`schema.target_columns`) rather than all four Phase 1 metrics
simultaneously. Given SARIMA refitting per walk-forward fold and Optuna
trials per tree model, benchmarking all four metrics in one run would
multiply an already substantial runtime for limited additional
demonstration value — the same pipeline runs identically for any other
metric by changing `schema.target_columns[0]`. This mirrors the
MVP-scope discipline established in Master Prompt 1 (modular monolith,
no premature scale) applied to a runtime tradeoff instead of an
infrastructure one.

Order of operations: baselines and classical models first (need only the
raw target series), then Optuna-tuned ML models (need Phase 2 features),
then the Deep Learning Gate (evidence check, expected to skip on this
dataset), then walk-forward validation for every model, then the
cross-cutting synthesis stages (champion selection, reliability center,
explainability, model cards) each consuming validation results directly,
then visualization and reporting last since both are pure presentation.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.benchmarking.baselines.baseline_models import build_baseline_models
from src.benchmarking.champion_selection.champion_selector import ChampionSelectionEngine
from src.benchmarking.classical.classical_models import build_classical_models
from src.benchmarking.configuration.benchmark_config import BenchmarkConfig
from src.benchmarking.deep_learning.deep_learning_gate import DeepLearningGate
from src.benchmarking.evaluation.shap_explainer import SHAPExplainer
from src.benchmarking.experiment_tracking.mlflow_tracker import MLflowExperimentTracker
from src.benchmarking.machine_learning.ml_models import (
    CatBoostForecaster, LightGBMForecaster, LinearRegressionForecaster, RandomForestForecaster, XGBoostForecaster,
)
from src.benchmarking.model_registry.benchmark_registry import BenchmarkModelRegistry, BenchmarkRunRecord
from src.benchmarking.model_registry.model_card import ModelCardGenerator
from src.benchmarking.optimization.optuna_optimizer import OptunaOptimizer
from src.benchmarking.reporting.benchmark_report import BenchmarkReportGenerator, BenchmarkReportSections
from src.benchmarking.forecasting_pipeline.reliability_center import ForecastReliabilityCenter
from src.benchmarking.validation.walk_forward import ModelValidationResult, WalkForwardValidator
from src.benchmarking.visualization.benchmark_visualization import BenchmarkVisualizationStudio
from src.utils.exceptions import VisualizationError
from src.utils.feature_alignment import align_features_and_target
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)

_FAMILY_KEYWORDS_TO_MODEL_NAMES = {
    "seasonal naive": {"last_value", "seasonal_naive", "moving_average", "drift"},
    "sarima": {"arima", "sarima", "ets"},
    "gradient boosting": {"xgboost", "lightgbm", "catboost", "random_forest"},
    "linear regression": {"linear_regression"},
    "deep learning": {"experimental_lstm"},
}


@dataclass
class BenchmarkPipelineResult:
    run_id: str
    target_column: str
    champion_model: str | None
    champion_score: float | None
    report_paths: dict[str, str]
    figure_paths: list[str]
    model_card_paths: list[str]


class ForecastBenchmarkPipeline:
    """Orchestrates the full Phase 4 Forecast Benchmark Suite flow for one target column."""

    def __init__(self, config: BenchmarkConfig):
        self.config = config
        self.validator = WalkForwardValidator(
            config.validation.horizons, config.validation.window_strategy,
            config.validation.min_train_size, config.validation.step_size,
        )
        self.optimizer = OptunaOptimizer(config.optuna)
        self.deep_learning_gate = DeepLearningGate(config.deep_learning_gate)
        self.champion_selector = ChampionSelectionEngine(config.champion_selection)
        self.reliability_center = ForecastReliabilityCenter()
        self.shap_explainer = SHAPExplainer()
        self.model_card_generator = ModelCardGenerator()
        self.report_generator = BenchmarkReportGenerator()
        self.registry = BenchmarkModelRegistry(config.paths.model_registry_dir)
        self.tracker = MLflowExperimentTracker(config.paths.mlflow_tracking_dir)
        self.visualization = BenchmarkVisualizationStudio(config.paths.figures_dir)

    def run(self, feature_store_path: str, dataset_version: str, feature_version: str) -> BenchmarkPipelineResult:
        run_id = bind_run_id()
        logger.info("Forecast Benchmark Suite starting", extra={"run_id": run_id})

        target_column = self.config.schema.target_columns[0]
        date_column = self.config.schema.date_column

        raw_df = pd.read_csv(self.config.paths.processed_data_path)
        feature_df = pd.read_csv(feature_store_path)
        aligned = align_features_and_target(
            raw_df,
            feature_df,
            date_column=date_column,
            target_column=target_column,
            original_cols=set(raw_df.columns),
        )
        y = aligned.y
        X = aligned.X
        engineered_cols = list(X.columns)
        df = pd.DataFrame({date_column: aligned.dates, target_column: y})

        diagnostics = self._load_phase3_diagnostics()
        recommended_model_names = self._map_recommended_families(diagnostics)
        historical_coverage_days = diagnostics.get("dataset_intelligence", {}).get("historical_coverage_days", len(df))
        readiness_score = diagnostics.get("forecast_readiness", {}).get("overall_score", 0.5)
        stationarity_diag = diagnostics.get("stationarity_lab", {}).get(target_column, {})
        seasonality_diag = diagnostics.get("seasonality_lab", {}).get(target_column, {})
        recommended_transformation = stationarity_diag.get("recommended_transformation", "none")
        seasonality_strength = seasonality_diag.get("dominant_strength", 0.3)

        all_results: list[ModelValidationResult] = []
        all_params: dict[str, dict] = {}
        fitted_models: dict[str, object] = {}
        fitted_tree_models: dict[str, object] = {}

        # --- Baselines ---
        for model in build_baseline_models(seasonal_period=self.config.validation.seasonal_period):
            params_snapshot = model.get_params()
            model_cls = type(model)
            factory = lambda cls=model_cls, p=params_snapshot: cls(**p)
            result, params = self._validate_one(factory, y, None)
            if result:
                all_results.append(result)
                all_params[result.model_name] = params
                full_model = factory().fit(y)
                fitted_models[result.model_name] = full_model

        # --- Classical ---
        for model in build_classical_models(self.config.validation.seasonal_period, recommended_transformation, seasonality_strength):
            params_snapshot = model.get_params()
            model_cls = type(model)
            factory = lambda cls=model_cls, p=params_snapshot: cls(**self._classical_ctor_args(cls, p))
            result, params = self._validate_one(factory, y, None)
            if result:
                all_results.append(result)
                all_params[result.model_name] = params
                try:
                    fitted_models[result.model_name] = factory().fit(y)
                except Exception as exc:  # noqa: BLE001
                    logger.warning(f"full-history fit skipped for {result.model_name}: {exc}", extra={"stage": "benchmark_pipeline"})

        # --- ML models (Optuna-tuned) ---
        ml_builders = self._build_optimized_ml_factories(y, X)
        for model_name, factory in ml_builders.items():
            result, params = self._validate_one(factory, y, X)
            if result:
                all_results.append(result)
                all_params[result.model_name] = params
                fitted_model = factory()
                fitted_model.fit(y, X.loc[y.index])
                fitted_tree_models[model_name] = fitted_model
                fitted_models[model_name] = fitted_model

        # --- Deep Learning Gate ---
        dl_decision = self.deep_learning_gate.evaluate(historical_coverage_days, readiness_score)
        logger.info(f"deep learning gate decision: {dl_decision.reason}", extra={"stage": "deep_learning_gate"})

        # --- MLflow logging + Registry persistence ---
        for result in all_results:
            metrics_flat = {}
            for h, hr in result.horizon_results.items():
                for k, v in hr.metrics.to_dict().items():
                    if isinstance(v, (int, float)):
                        metrics_flat[f"h{h}_{k}"] = v
            mlflow_run_id = self.tracker.log_run(
                model_name=result.model_name, model_version="1.0.0", dataset_version=dataset_version,
                feature_version=feature_version, params=all_params.get(result.model_name, {}),
                metrics=metrics_flat, runtime_seconds=result.total_training_time_seconds,
                random_seed=self.config.validation.random_state, tags={"category": result.category},
            )
            artifact_path_str: str | None = None
            feature_cols: list[str] | None = None
            full_fitted = fitted_models.get(result.model_name)
            if full_fitted is not None:
                artifact_path = self.registry.save_model(
                    run_id=run_id,
                    model_name=result.model_name,
                    model=full_fitted,
                    target_column=target_column,
                )
                artifact_path_str = str(artifact_path)
                feature_cols = getattr(full_fitted, "feature_columns", None)
            self.registry.save(BenchmarkRunRecord(
                run_id=run_id, model_name=result.model_name, category=result.category,
                params=all_params.get(result.model_name, {}), validation_result=result.to_dict(),
                mlflow_run_id=mlflow_run_id, dataset_version=dataset_version, feature_version=feature_version,
                created_at=pd.Timestamp.utcnow().isoformat(),
                target_column=target_column,
                feature_columns=feature_cols,
                artifact_path=artifact_path_str,
            ))

        # --- Champion Selection ---
        reference_horizon = self.config.validation.horizons[0]
        selection_report = self.champion_selector.select(all_results, reference_horizon, recommended_model_names)

        # --- Forecast Reliability Center ---
        reliability_reports = []
        for result in all_results:
            if reference_horizon in result.horizon_results:
                supports_ci = result.category == "classical" and result.model_name in ("arima", "sarima")
                reliability_reports.append(
                    self.reliability_center.analyze(result.model_name, result.horizon_results[reference_horizon], supports_ci)
                )

        # --- Explainability ---
        explainability_reports = []
        for model_name, fitted_model in fitted_tree_models.items():
            if model_name == "linear_regression":
                continue
            X_sample = X.loc[y.index].fillna(X.median(numeric_only=True)).iloc[-100:]
            report = self.shap_explainer.explain(model_name, fitted_model.fitted_estimator, X_sample)
            if report:
                explainability_reports.append(report)

        # --- Model Cards ---
        model_cards = []
        for result in all_results:
            is_champion = selection_report.champion is not None and selection_report.champion.model_name == result.model_name
            card = self.model_card_generator.generate(result, all_params.get(result.model_name, {}), dataset_version, feature_version, is_champion)
            model_cards.append(card)

        # --- Visualizations ---
        figure_paths = self._generate_visualizations(all_results, selection_report, explainability_reports, reference_horizon)

        # --- Report ---
        sections = self._build_report_sections(
            all_results, selection_report, dl_decision, dataset_version, feature_version,
            target_column, len(engineered_cols), reference_horizon,
        )
        report_paths = self.report_generator.save(sections, run_id, self.config.pipeline_version, self.config.paths.reports_dir)

        model_card_paths = self._persist_model_cards(model_cards)
        self._persist_raw_artifacts(all_results, selection_report, reliability_reports, explainability_reports, dl_decision)

        logger.info(
            "Forecast Benchmark Suite complete",
            extra={"run_id": run_id, "champion": selection_report.champion.model_name if selection_report.champion else None},
        )

        return BenchmarkPipelineResult(
            run_id=run_id, target_column=target_column,
            champion_model=selection_report.champion.model_name if selection_report.champion else None,
            champion_score=selection_report.champion.composite_score if selection_report.champion else None,
            report_paths=report_paths, figure_paths=figure_paths, model_card_paths=model_card_paths,
        )

    # ------------------------------------------------------------------

    def _classical_ctor_args(self, cls, params: dict) -> dict:
        if "order" in params:  # SARIMA reports order/seasonal_order tuples, not flat kwargs
            p, d, q = params["order"]
            P, D, Q, s = params["seasonal_order"]
            return {"p": p, "d": d, "q": q, "P": P, "D": D, "Q": Q, "seasonal_period": s}
        return params

    def _validate_one(self, factory, y: pd.Series, X: pd.DataFrame | None) -> tuple[ModelValidationResult | None, dict]:
        probe = factory()
        params = probe.get_params()
        try:
            result = self.validator.validate(factory, y, X)
            return result, params
        except Exception as exc:  # noqa: BLE001 — one model family failing should not abort the whole suite
            logger.warning(f"benchmark: {probe.name} could not be validated: {exc}", extra={"stage": "benchmark_pipeline"})
            return None, params

    def _build_optimized_ml_factories(self, y: pd.Series, X: pd.DataFrame):
        aligned_X = X.loc[y.index]
        factories = {"linear_regression": lambda: LinearRegressionForecaster(random_state=self.config.validation.random_state)}

        optimization_jobs = {
            "random_forest": (self.optimizer.optimize_random_forest, RandomForestForecaster),
            "xgboost": (self.optimizer.optimize_xgboost, XGBoostForecaster),
            "lightgbm": (self.optimizer.optimize_lightgbm, LightGBMForecaster),
            "catboost": (self.optimizer.optimize_catboost, CatBoostForecaster),
        }
        self._optimization_results = {}
        for model_name, (optimize_fn, model_cls) in optimization_jobs.items():
            try:
                opt_result = optimize_fn(y, aligned_X)
                self._optimization_results[model_name] = opt_result
                best_params = opt_result.best_params
                factories[model_name] = lambda cls=model_cls, p=best_params: cls(random_state=self.config.validation.random_state, **p)
            except Exception as exc:  # noqa: BLE001
                logger.warning(f"optimization failed for {model_name}, falling back to defaults: {exc}", extra={"stage": "optimization"})
                factories[model_name] = lambda cls=model_cls: cls(random_state=self.config.validation.random_state)
        return factories

    def _load_phase3_diagnostics(self) -> dict:
        path = Path(self.config.paths.research_diagnostics_path)
        if not path.exists():
            logger.warning(f"Phase 3 diagnostics not found at {path}; proceeding with neutral defaults", extra={"stage": "benchmark_pipeline"})
            return {}
        return json.loads(path.read_text(encoding="utf-8"))

    def _map_recommended_families(self, diagnostics: dict) -> set[str]:
        strategy_entries = diagnostics.get("strategy_engine", [])
        recommended: set[str] = set()
        for entry in strategy_entries:
            if not entry.get("recommended"):
                continue
            family = entry.get("model_family", "").lower()
            for keyword, names in _FAMILY_KEYWORDS_TO_MODEL_NAMES.items():
                if keyword in family:
                    recommended |= names
        return recommended

    def _generate_visualizations(self, all_results, selection_report, explainability_reports, reference_horizon) -> list[str]:
        paths = []
        try:
            paths.append(self.visualization.plot_leaderboard(selection_report))
        except VisualizationError as exc:
            logger.warning(f"leaderboard chart skipped: {exc}", extra={"stage": "visualization"})

        for horizon in self.config.validation.horizons:
            try:
                paths.append(self.visualization.plot_metric_comparison(all_results, horizon, "mae"))
            except VisualizationError as exc:
                logger.warning(f"metric comparison chart skipped for horizon {horizon}: {exc}", extra={"stage": "visualization"})

        champion_name = selection_report.champion.model_name if selection_report.champion else None
        for result in all_results:
            if result.model_name != champion_name or reference_horizon not in result.horizon_results:
                continue
            hr = result.horizon_results[reference_horizon]
            try:
                paths.append(self.visualization.plot_residuals(result.model_name, hr.all_actual, hr.all_predicted))
                paths.append(self.visualization.plot_prediction_vs_actual(result.model_name, hr.all_actual, hr.all_predicted))
                paths.append(self.visualization.plot_horizon_comparison(result))
            except VisualizationError as exc:
                logger.warning(f"champion charts skipped: {exc}", extra={"stage": "visualization"})

        for report in explainability_reports:
            try:
                paths.append(self.visualization.plot_shap_summary(report))
            except VisualizationError as exc:
                logger.warning(f"SHAP chart skipped for {report.model_name}: {exc}", extra={"stage": "visualization"})

        for opt_result in getattr(self, "_optimization_results", {}).values():
            try:
                paths.append(self.visualization.plot_optimization_history(opt_result))
            except VisualizationError as exc:
                logger.warning(f"optimization history chart skipped: {exc}", extra={"stage": "visualization"})

        return paths

    def _build_report_sections(
        self, all_results, selection_report, dl_decision, dataset_version, feature_version,
        target_column, n_features, reference_horizon,
    ) -> BenchmarkReportSections:
        champion_name = selection_report.champion.model_name if selection_report.champion else "none"
        executive_summary = (
            f"Benchmarked {len(all_results)} model(s) across {len(self.config.validation.horizons)} forecast horizons "
            f"({', '.join(str(h) for h in self.config.validation.horizons)} days) for `{target_column}`. "
            f"Champion model: **{champion_name}**"
            + (f" (composite score {selection_report.champion.composite_score:.3f})." if selection_report.champion else ".")
            + f" {dl_decision.reason}"
        )
        methodology = (
            "Leakage-free walk-forward validation (see Module 5) drove every model through an identical "
            "fold sequence. Baseline and classical models were configured using Phase 3's Stationarity and "
            "Seasonality Lab findings; machine learning models were tuned via Optuna against a held-out "
            "validation split before their tuned configuration was evaluated in the same walk-forward loop."
        )
        dataset_used = f"Phase 1 processed dataset version `{dataset_version}`, target column `{target_column}`."
        feature_set = f"Phase 2 Feature Store version `{feature_version}`, {n_features} engineered features available to feature-based models."
        validation_strategy = (
            f"Window strategy: {self.config.validation.window_strategy}; minimum training size: "
            f"{self.config.validation.min_train_size} days; step size: {self.config.validation.step_size} days; "
            f"horizons evaluated: {self.config.validation.horizons}."
        )
        benchmark_results = "\n".join(
            f"- `{r.model_name}` ({r.category}): " + ", ".join(
                f"{h}d MAE={hr.metrics.mae:.3f}" for h, hr in sorted(r.horizon_results.items())
            )
            for r in all_results
        ) or "No models produced successful evaluation results."
        champion_model_section = selection_report.champion.reason if selection_report.champion else "No champion could be selected."
        rejected_models_section = "\n".join(f"- `{r.model_name}`: {r.reason}" for r in selection_report.rejected) or "None."
        performance_comparison = "\n".join(f"- `{c.model_name}` (score={c.composite_score:.3f}): {c.reason}" for c in selection_report.challengers) or "No challengers within the configured margin."
        operational_interpretation = (
            (f"The champion model's {reference_horizon}-day MAE of {selection_report.champion.reference_mae:.2f}")
            if selection_report.champion else "N/A"
        ) + " represents the expected average daily forecast error an operations manager should anticipate at that horizon."
        limitations = (
            "- This run benchmarks a single target column; other Phase 1 metrics require a separate run.\n"
            "- Optuna optimization uses a single held-out split (not full walk-forward) per trial for runtime reasons; "
            "final evaluation still uses proper walk-forward validation.\n"
            "- Calibration analysis (Forecast Reliability Center) is an approximation based on pooled residual spread, "
            "not exact empirical interval coverage.\n"
            f"- {dl_decision.reason}"
        )
        future_improvements = (
            "- Re-run this pipeline per target column and per facility as more sites onboard.\n"
            "- Revisit the Deep Learning Gate automatically as historical coverage grows past its threshold.\n"
            "- Feed champion/challenger results into Phase 5's Explainable AI Center for deployment-facing explanations."
        )
        deployment_recommendation = (
            f"Deploy `{champion_name}` behind the existing Recommendation Engine (Master Prompt 1 architecture), "
            f"with challengers retained for ongoing comparison and automatic re-evaluation on a retraining schedule."
            if selection_report.champion else "No model is currently recommended for deployment."
        )

        return BenchmarkReportSections(
            executive_summary=executive_summary, methodology=methodology, dataset_used=dataset_used,
            feature_set=feature_set, validation_strategy=validation_strategy, benchmark_results=benchmark_results,
            champion_model=champion_model_section, rejected_models=rejected_models_section,
            performance_comparison=performance_comparison, operational_interpretation=operational_interpretation,
            limitations=limitations, future_improvements=future_improvements,
            deployment_recommendation=deployment_recommendation,
        )

    def _persist_model_cards(self, model_cards) -> list[str]:
        cards_dir = Path(self.config.paths.model_cards_dir)
        cards_dir.mkdir(parents=True, exist_ok=True)
        paths = []
        for card in model_cards:
            path = cards_dir / f"model_card_{card.model_name}.md"
            path.write_text(card.to_markdown(), encoding="utf-8")
            paths.append(str(path))
        return paths

    def _persist_raw_artifacts(self, all_results, selection_report, reliability_reports, explainability_reports, dl_decision) -> None:
        reports_dir = Path(self.config.paths.reports_dir)
        reports_dir.mkdir(parents=True, exist_ok=True)
        artifacts = {
            "validation_results": {r.model_name: r.to_dict() for r in all_results},
            "champion_selection": selection_report.to_dict(),
            "reliability_reports": [r.to_dict() for r in reliability_reports],
            "explainability_reports": [r.to_dict() for r in explainability_reports],
            "deep_learning_gate_decision": dl_decision.to_dict(),
        }
        (reports_dir / "benchmark_suite_diagnostics.json").write_text(json.dumps(artifacts, indent=2, default=str), encoding="utf-8")


def run_benchmark_pipeline(
    config_path: str, feature_store_path: str, dataset_version: str, feature_version: str
) -> BenchmarkPipelineResult:
    """Convenience entry point: load config from YAML and execute the Forecast Benchmark Suite."""
    config = BenchmarkConfig.from_yaml(config_path)
    pipeline = ForecastBenchmarkPipeline(config)
    return pipeline.run(feature_store_path, dataset_version, feature_version)
