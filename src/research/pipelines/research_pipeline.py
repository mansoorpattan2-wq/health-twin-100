"""
ForecastLab AI — Pipeline Orchestrator.

Design rationale
-----------------
Consumes Phase 1's processed dataset (for raw target-column diagnostics —
trend, seasonality, stationarity, autocorrelation, change points,
anomalies, distribution) and Phase 2's Feature Store output (for the
Correlation Lab's inter-feature analysis), exactly as instructed: this
phase does not rebuild ingestion, validation, or feature generation — it
reads their already-versioned outputs. As in Phase 1 and Phase 2, the
orchestrator itself holds no analytical logic — it only sequences the
labs in order, threads each lab's output into the readiness/strategy
synthesis stage, and persists every report and figure.

Order of operations mirrors the module numbering in the brief: dataset
intelligence first (establishes whether the data can even support the
labs that follow), then the individual statistical labs, then the
cross-cutting synthesis (readiness + strategy), then visualization and
reporting last since both are pure presentation over everything computed
before them.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.research.anomaly_lab.anomaly_lab import AnomalyLab
from src.research.autocorrelation_lab.autocorrelation_lab import AutocorrelationLab
from src.research.change_point_lab.change_point_lab import ChangePointLab
from src.research.configuration.research_config import ResearchConfig
from src.research.correlation_lab.correlation_lab import CorrelationLab
from src.research.dataset_intelligence.dataset_profiler import DatasetIntelligenceEngine
from src.research.distribution_lab.distribution_lab import DistributionLab
from src.research.forecast_readiness.readiness_engine import ForecastReadinessEngine
from src.research.reporting.research_report import ResearchReportGenerator, ResearchReportSections
from src.research.seasonality_lab.seasonality_lab import SeasonalityLab
from src.research.stationarity_lab.stationarity_lab import StationarityLab
from src.research.strategy_engine.strategy_engine import ForecastStrategyEngine
from src.research.trend_lab.trend_lab import TrendLab
from src.research.visualization.visualization_studio import VisualizationStudio
from src.utils.exceptions import VisualizationError
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)


@dataclass
class ResearchPipelineResult:
    run_id: str
    readiness_score: float
    readiness_confidence: str
    report_paths: dict[str, str]
    figure_paths: list[str]


class ForecastLabPipeline:
    """Orchestrates the full ForecastLab AI (Phase 3) statistical research flow."""

    def __init__(self, config: ResearchConfig):
        self.config = config
        self.dataset_intelligence = DatasetIntelligenceEngine(config.schema.date_column, config.schema.target_columns)
        self.trend_lab = TrendLab(config.diagnostics.seasonal_period, config.diagnostics.min_observations_for_stl)
        self.seasonality_lab = SeasonalityLab()
        self.stationarity_lab = StationarityLab(config.diagnostics.stationarity_alpha, config.diagnostics.seasonal_period)
        self.autocorrelation_lab = AutocorrelationLab(config.diagnostics.max_acf_lags)
        self.change_point_lab = ChangePointLab(config.change_points.method, config.change_points.penalty, config.change_points.min_size)
        self.anomaly_lab = AnomalyLab(
            config.anomaly.rolling_window, config.anomaly.rolling_zscore_threshold,
            config.anomaly.isolation_forest_contamination, config.anomaly.residual_zscore_threshold,
            config.anomaly.random_state,
        )
        self.correlation_lab = CorrelationLab(
            config.correlation.high_correlation_threshold, config.correlation.vif_threshold, config.correlation.max_features_for_vif
        )
        self.distribution_lab = DistributionLab(config.diagnostics.stationarity_alpha)
        self.readiness_engine = ForecastReadinessEngine(config.readiness)
        self.strategy_engine = ForecastStrategyEngine()
        self.report_generator = ResearchReportGenerator()
        self.visualization_studio = VisualizationStudio(config.paths.figures_dir)

    def run(self, feature_store_path: str | None = None) -> ResearchPipelineResult:
        run_id = bind_run_id()
        logger.info("ForecastLab AI pipeline starting", extra={"run_id": run_id})

        df = pd.read_csv(self.config.paths.processed_data_path)
        target_columns = self.config.schema.target_columns
        date_column = self.config.schema.date_column

        dataset_report = self.dataset_intelligence.profile(df)
        trend_results = self.trend_lab.analyze(df, target_columns, date_column)
        seasonality_results = self.seasonality_lab.analyze(df, target_columns, date_column)
        stationarity_results = self.stationarity_lab.analyze(df, target_columns)
        acf_results = self.autocorrelation_lab.analyze(df, target_columns)
        change_point_results = self.change_point_lab.analyze(df, target_columns, date_column)
        anomaly_results = self.anomaly_lab.analyze(df, target_columns, date_column, self.config.diagnostics.seasonal_period)
        distribution_results = self.distribution_lab.analyze(df, target_columns)

        # Correlation Lab consumes Phase 2's feature store output, not raw processed data
        correlation_report = None
        if feature_store_path:
            feature_df = pd.read_csv(feature_store_path)
            original_cols = set(df.columns)
            engineered_cols = [c for c in feature_df.columns if c not in original_cols]
            if engineered_cols:
                correlation_report = self.correlation_lab.analyze(feature_df, engineered_cols)

        anomaly_rate = self._overall_anomaly_rate(anomaly_results, len(df))
        readiness_report = self.readiness_engine.score(
            dataset_health_score=dataset_report.dataset_health_score,
            historical_coverage_days=dataset_report.historical_coverage_days,
            trend_strengths=[t.trend_strength for t in trend_results.values()],
            seasonality_strengths=[s.dominant_strength for s in seasonality_results.values()],
            stationarity_flags=[s.adf_stationary and s.kpss_stationary for s in stationarity_results.values()],
            missing_value_summary=dataset_report.missing_value_summary,
            feature_count=len(correlation_report.correlation_matrix) if correlation_report else 0,
            anomaly_rate=anomaly_rate,
        )

        strategy_recommendations = self.strategy_engine.recommend(
            historical_coverage_days=dataset_report.historical_coverage_days,
            avg_seasonality_strength=float(np.mean([s.dominant_strength for s in seasonality_results.values()])) if seasonality_results else 0.0,
            avg_trend_strength=float(np.mean([t.trend_strength for t in trend_results.values()])) if trend_results else 0.0,
            avg_stationary_fraction=float(np.mean([s.adf_stationary and s.kpss_stationary for s in stationarity_results.values()])) if stationarity_results else 0.0,
            feature_count=len(correlation_report.correlation_matrix) if correlation_report else 0,
            anomaly_rate=anomaly_rate,
        )

        figure_paths = self._generate_visualizations(
            df, date_column, target_columns, acf_results, change_point_results,
            anomaly_results, correlation_report, readiness_report,
        )

        report_sections = self._build_report_sections(
            dataset_report, trend_results, seasonality_results, stationarity_results,
            acf_results, change_point_results, anomaly_results, distribution_results,
            correlation_report, readiness_report, strategy_recommendations, anomaly_rate,
        )
        report_paths = self.report_generator.save(
            report_sections, run_id, self.config.pipeline_version, self.config.paths.reports_dir
        )

        self._persist_lab_reports(
            dataset_report, trend_results, seasonality_results, stationarity_results,
            acf_results, change_point_results, anomaly_results, distribution_results,
            correlation_report, readiness_report, strategy_recommendations,
        )

        logger.info(
            "ForecastLab AI pipeline complete",
            extra={"run_id": run_id, "readiness_score": readiness_report.overall_score},
        )

        return ResearchPipelineResult(
            run_id=run_id,
            readiness_score=readiness_report.overall_score,
            readiness_confidence=readiness_report.confidence,
            report_paths=report_paths,
            figure_paths=figure_paths,
        )

    # ------------------------------------------------------------------

    def _overall_anomaly_rate(self, anomaly_results, n_rows: int) -> float:
        if not anomaly_results or n_rows == 0:
            return 0.0
        total_high_confidence = sum(
            sum(1 for a in diag.anomalies if a.agreement_count >= 2) for diag in anomaly_results.values()
        )
        return total_high_confidence / (n_rows * max(1, len(anomaly_results)))

    def _generate_visualizations(
        self, df, date_column, target_columns, acf_results, change_point_results,
        anomaly_results, correlation_report, readiness_report,
    ) -> list[str]:
        paths = []
        for col in target_columns:
            if col not in df.columns:
                continue
            try:
                paths.append(self.visualization_studio.plot_trend(df, date_column, col))
                paths.append(self.visualization_studio.plot_rolling_statistics(df, date_column, col))
                paths.append(self.visualization_studio.plot_distribution(df, col))
                paths.append(self.visualization_studio.plot_seasonality(df, date_column, col, self.config.diagnostics.seasonal_period))
            except VisualizationError as exc:
                logger.warning(f"visualization skipped: {exc}", extra={"stage": "visualization"})

            if col in acf_results:
                paths.append(self.visualization_studio.plot_acf_pacf(acf_results[col].acf_values, acf_results[col].pacf_values, col))
            if col in change_point_results:
                indices = [cp.index for cp in change_point_results[col].change_points]
                paths.append(self.visualization_studio.plot_change_points(df, date_column, col, indices))
            if col in anomaly_results:
                indices = [a.index for a in anomaly_results[col].anomalies if a.agreement_count >= 2]
                paths.append(self.visualization_studio.plot_anomaly_timeline(df, date_column, col, indices))

        if correlation_report:
            try:
                paths.append(self.visualization_studio.plot_correlation_heatmap(correlation_report.correlation_matrix))
            except VisualizationError as exc:
                logger.warning(f"correlation heatmap skipped: {exc}", extra={"stage": "visualization"})

        paths.append(self.visualization_studio.plot_readiness_dashboard(readiness_report.dimension_scores, readiness_report.overall_score))
        return paths

    def _build_report_sections(
        self, dataset_report, trend_results, seasonality_results, stationarity_results,
        acf_results, change_point_results, anomaly_results, distribution_results,
        correlation_report, readiness_report, strategy_recommendations, anomaly_rate,
    ) -> ResearchReportSections:
        recommended_families = [r.model_family for r in strategy_recommendations if r.recommended]

        executive_summary = (
            f"This dataset scores {readiness_report.overall_score:.1%} on the Forecast Readiness Engine "
            f"({readiness_report.confidence.split(' — ')[0]} confidence) across {dataset_report.observation_count} observations "
            f"spanning {dataset_report.historical_coverage_days} days. Recommended model families to benchmark next: "
            f"{', '.join(recommended_families) if recommended_families else 'none met the evidence bar yet'}."
        )

        dataset_overview = dataset_report.to_markdown()
        trend_findings = "\n".join(t.to_markdown() for t in trend_results.values()) or "No trend diagnostics computed."
        seasonality_findings = "\n".join(s.to_markdown() for s in seasonality_results.values()) or "No seasonality diagnostics computed."
        stationarity_assessment = "\n".join(s.to_markdown() for s in stationarity_results.values()) or "No stationarity diagnostics computed."
        acf_section = "\n".join(a.to_markdown() for a in acf_results.values()) or "No autocorrelation diagnostics computed."
        change_point_analysis = "\n".join(c.to_markdown() for c in change_point_results.values()) or "No change-point diagnostics computed."
        anomaly_summary = "\n".join(a.to_markdown() for a in anomaly_results.values()) or "No anomaly diagnostics computed."
        distribution_section = "\n".join(d.to_markdown() for d in distribution_results.values())
        correlation_insights = correlation_report.to_markdown() if correlation_report else "No engineered feature set was supplied for correlation analysis."
        forecast_readiness = readiness_report.to_markdown()
        strategy_section = "\n".join(r.to_markdown() for r in strategy_recommendations)

        operational_risks = (
            f"- Overall high-confidence anomaly rate: {anomaly_rate:.2%} across target columns.\n"
            f"- {sum(len(c.change_points) for c in change_point_results.values())} structural break(s) detected across target columns; "
            f"review against known operational events.\n"
            f"- {len(correlation_report.multicollinearity_flags) if correlation_report else 0} engineered feature(s) flagged for "
            f"multicollinearity — avoid these in linear model baselines without the Phase 2 correlation filter applied."
        )

        limitations = (
            "- Autocorrelation lab uses `statsmodels` sample size for lag testing.\n"
            "- This is a rules-based, evidence-linked strategy engine — it does not train or validate any model itself; "
            "all recommendations must still be confirmed empirically in Phase 4 benchmarking.\n"
            "- Structural break and anomaly detection are univariate per target column; multivariate joint anomalies "
            "are not modeled in this phase.\n"
            "- Seasonality/trend strength estimates on short series (<90 days) carry low confidence, as flagged explicitly "
            "in the relevant lab outputs."
        )

        future_work = (
            "- Phase 4 (Model Benchmark Suite): benchmark the recommended model families above using walk-forward validation, "
            "per the Master Prompt 2 benchmarking protocol.\n"
            "- Wire the Correlation Lab's `multicollinearity_flags` and the Phase 2 `correlation_filter` selector together "
            "automatically ahead of linear-model training.\n"
            "- Extend the Change Point Lab and Anomaly Lab outputs into the Decision Intelligence Layer's alerting rules "
            "once Phase 4 forecasts are available.\n"
            "- Distribution shift and change-point findings from this phase should inform Phase 4's expanding-vs-rolling "
            "window choice per series."
        )

        distribution_findings_combined = distribution_section or "No distribution diagnostics computed."

        return ResearchReportSections(
            executive_summary=executive_summary,
            dataset_overview=dataset_overview,
            trend_findings=trend_findings,
            seasonality_findings=seasonality_findings,
            stationarity_assessment=stationarity_assessment,
            change_point_analysis=change_point_analysis,
            anomaly_summary=anomaly_summary,
            correlation_insights=correlation_insights + "\n\n### Distribution Findings\n\n" + distribution_findings_combined,
            forecast_readiness=forecast_readiness,
            strategy_recommendations=strategy_section,
            operational_risks=operational_risks,
            limitations=limitations,
            future_work=future_work,
        )

    def _persist_lab_reports(
        self, dataset_report, trend_results, seasonality_results, stationarity_results,
        acf_results, change_point_results, anomaly_results, distribution_results,
        correlation_report, readiness_report, strategy_recommendations,
    ) -> None:
        import json
        reports_dir = Path(self.config.paths.reports_dir)
        reports_dir.mkdir(parents=True, exist_ok=True)

        artifacts = {
            "dataset_intelligence": dataset_report.to_dict(),
            "trend_lab": {k: v.to_dict() for k, v in trend_results.items()},
            "seasonality_lab": {k: v.to_dict() for k, v in seasonality_results.items()},
            "stationarity_lab": {k: v.to_dict() for k, v in stationarity_results.items()},
            "autocorrelation_lab": {k: v.to_dict() for k, v in acf_results.items()},
            "change_point_lab": {k: v.to_dict() for k, v in change_point_results.items()},
            "anomaly_lab": {k: v.to_dict() for k, v in anomaly_results.items()},
            "distribution_lab": {k: v.to_dict() for k, v in distribution_results.items()},
            "correlation_lab": correlation_report.to_dict() if correlation_report else None,
            "forecast_readiness": readiness_report.to_dict(),
            "strategy_engine": [r.to_dict() for r in strategy_recommendations],
        }
        (reports_dir / "forecast_lab_diagnostics.json").write_text(
            json.dumps(artifacts, indent=2, default=str), encoding="utf-8"
        )


def run_research_pipeline(config_path: str | Path, feature_store_path: str | None = None) -> ResearchPipelineResult:
    """Convenience entry point: load config from YAML and execute the ForecastLab AI pipeline."""
    config = ResearchConfig.from_yaml(config_path)
    pipeline = ForecastLabPipeline(config)
    return pipeline.run(feature_store_path=feature_store_path)
