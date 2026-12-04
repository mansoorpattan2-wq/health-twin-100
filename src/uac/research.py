"""
UAC Time-Series Research & Forecasting Readiness Pipeline (Phase 0.2 — Adaptation of Phase 3).

Reuses Phase 3 ForecastLab statistical labs (`TrendLab`, `SeasonalityLab`, `StationarityLab`,
`AutocorrelationLab`, `ChangePointLab`, `AnomalyLab`, `DistributionLab`, `ForecastReadinessEngine`,
`ForecastStrategyEngine`, `VisualizationStudio`) while adding:
- Irregular Sun-Thu reporting cadence diagnostics & observation-step period=5 seasonality check
- Cross-series lead-lag correlation matrix between upstream CBP drivers and HHS outcomes
- Individual per-target Forecast Readiness evaluations across all 5 UAC targets
- Empirical balance-accounting diagnostic plots
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from statsmodels.tsa.seasonal import STL

from src.feature_engineering.store.feature_store import FeatureStore
from src.research.anomaly_lab.anomaly_lab import AnomalyLab
from src.research.autocorrelation_lab.autocorrelation_lab import AutocorrelationLab
from src.research.change_point_lab.change_point_lab import ChangePointLab
from src.research.configuration.research_config import ReadinessWeights
from src.research.distribution_lab.distribution_lab import DistributionLab
from src.research.forecast_readiness.readiness_engine import ForecastReadinessEngine
from src.research.seasonality_lab.seasonality_lab import SeasonalityLab
from src.research.stationarity_lab.stationarity_lab import StationarityLab
from src.research.strategy_engine.strategy_engine import ForecastStrategyEngine
from src.research.trend_lab.trend_lab import TrendLab
from src.research.visualization.visualization_studio import VisualizationStudio
from src.uac.domain import UAC_TARGET_NAMES
from src.utils.exceptions import ConfigurationError
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)


@dataclass
class UACResearchConfig:
    processed_data_path: str = "data/uac_processed/uac_processed_latest.csv"
    feature_store_dir: str = "data/uac_feature_store"
    reports_dir: str = "reports/uac_forecast_lab"
    figures_dir: str = "reports/uac_forecast_lab/figures"
    date_column: str = "date"
    target_columns: list[str] = field(default_factory=lambda: list(UAC_TARGET_NAMES))
    upstream_driver_columns: list[str] = field(default_factory=lambda: ["cbp_apprehensions"])
    observation_seasonal_period: int = 5
    max_acf_lags: int = 30
    stationarity_alpha: float = 0.05
    min_observations_for_stl: int = 21
    cp_method: str = "pelt"
    cp_penalty: float = 10.0
    cp_min_size: int = 10
    anomaly_rolling_window: int = 10
    anomaly_z_threshold: float = 3.0
    anomaly_contamination: float = 0.05
    pipeline_version: str = "0.2.0-uac"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "UACResearchConfig":
        p = Path(path)
        if not p.exists():
            raise ConfigurationError(f"UAC research config not found: {p}")
        with p.open("r", encoding="utf-8") as f:
            raw: dict[str, Any] = yaml.safe_load(f) or {}
        paths = raw.get("paths", {})
        schema = raw.get("schema", {})
        diag = raw.get("diagnostics", {})
        cp = raw.get("change_points", {})
        anom = raw.get("anomaly", {})
        return cls(
            processed_data_path=paths.get("processed_data_path", cls.processed_data_path),
            feature_store_dir=paths.get("feature_store_dir", cls.feature_store_dir),
            reports_dir=paths.get("reports_dir", cls.reports_dir),
            figures_dir=paths.get("figures_dir", cls.figures_dir),
            date_column=schema.get("date_column", "date"),
            target_columns=schema.get("target_columns", list(UAC_TARGET_NAMES)),
            upstream_driver_columns=schema.get("upstream_driver_columns", ["cbp_apprehensions"]),
            observation_seasonal_period=int(diag.get("observation_seasonal_period", 5)),
            max_acf_lags=int(diag.get("max_acf_lags", 30)),
            stationarity_alpha=float(diag.get("stationarity_alpha", 0.05)),
            min_observations_for_stl=int(diag.get("min_observations_for_stl", 21)),
            cp_method=cp.get("method", "pelt"),
            cp_penalty=float(cp.get("penalty", 10.0)),
            cp_min_size=int(cp.get("min_size", 10)),
            anomaly_rolling_window=int(anom.get("rolling_window", 10)),
            anomaly_z_threshold=float(anom.get("rolling_zscore_threshold", 3.0)),
            anomaly_contamination=float(anom.get("isolation_forest_contamination", 0.05)),
            pipeline_version=str(raw.get("pipeline_version", "0.2.0-uac")),
        )


@dataclass
class UACResearchResult:
    run_id: str
    diagnostics_json_path: str
    report_md_path: str
    figure_paths: list[str]
    overall_readiness_score: float
    per_target_readiness: dict[str, dict[str, Any]]
    recommended_families: list[str]


class UACResearchPipeline:
    """Executes Phase 0.2 statistical research and forecasting readiness across all 5 UAC targets."""

    def __init__(self, config: UACResearchConfig, project_root: str | Path | None = None):
        self.config = config
        self.project_root = Path(project_root) if project_root else Path.cwd()

    def _resolve(self, p_str: str) -> Path:
        p = Path(p_str)
        return p if p.is_absolute() else (self.project_root / p)

    @staticmethod
    def _obs_step_seasonality_strength(series: pd.Series, period: int = 5) -> float:
        s = series.dropna().reset_index(drop=True)
        if len(s) < period * 3:
            return 0.0
        stl = STL(s, period=period, robust=True).fit()
        var_resid = float(np.var(stl.resid))
        var_detrend = float(np.var(stl.seasonal + stl.resid))
        if var_detrend <= 1e-12:
            return 0.0
        return round(max(0.0, min(1.0, 1.0 - (var_resid / var_detrend))), 4)

    @staticmethod
    def _cross_lag_correlations(df: pd.DataFrame) -> dict[str, dict[str, float]]:
        drivers = ["cbp_apprehensions", "cbp_custody_population", "cbp_transfers"]
        outcomes = ["hhs_care_population", "hhs_discharges", "transfer_discharge_imbalance_proxy"]
        matrix: dict[str, dict[str, float]] = {}
        for drv in drivers:
            if drv not in df.columns:
                continue
            matrix[drv] = {}
            for out in outcomes:
                if out not in df.columns:
                    continue
                for lag in (0, 1, 3, 5):
                    corr = df[drv].shift(lag).corr(df[out])
                    matrix[drv][f"{out}_lag{lag}"] = round(float(corr), 4) if pd.notna(corr) else 0.0
        return matrix

    def _plot_cadence_and_accounting(self, df: pd.DataFrame, fig_dir: Path) -> str:
        fig, axes = plt.subplots(1, 3, figsize=(14, 4))
        # 1. Weekday frequency
        wd_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        wd_counts = df["reporting_weekday"].value_counts().reindex(wd_order, fill_value=0)
        axes[0].bar(range(7), wd_counts.values, color="#2563eb")
        axes[0].set_xticks(range(7))
        axes[0].set_xticklabels([d[:3] for d in wd_order])
        axes[0].set_title("Observation Count by Weekday")
        axes[0].set_ylabel("Populated Rows")

        # 2. Observation gap distribution
        gaps = df["observation_gap_days"].dropna().astype(int).value_counts().sort_index()
        axes[1].bar([str(k) for k in gaps.index], gaps.values, color="#0d9488")
        axes[1].set_title("Inter-Observation Calendar Gap (Days)")
        axes[1].set_xlabel("Gap (Days)")
        axes[1].set_ylabel("Transitions")

        # 3. 1-day accounting check scatter
        one_day = df[df["observation_gap_days"] == 1].dropna(
            subset=["hhs_care_delta_from_prev_obs", "transfer_discharge_imbalance_proxy"]
        )
        axes[2].scatter(
            one_day["transfer_discharge_imbalance_proxy"],
            one_day["hhs_care_delta_from_prev_obs"],
            alpha=0.4,
            s=14,
            color="#7c3aed",
        )
        lims = [
            min(one_day["transfer_discharge_imbalance_proxy"].min(), one_day["hhs_care_delta_from_prev_obs"].min()),
            max(one_day["transfer_discharge_imbalance_proxy"].max(), one_day["hhs_care_delta_from_prev_obs"].max()),
        ]
        axes[2].plot(lims, lims, "r--", linewidth=1, label="Exact 1:1 identity")
        axes[2].set_title("1-Day Delta HHS Care vs Imbalance Proxy")
        axes[2].set_xlabel("cbp_transfers - hhs_discharges")
        axes[2].set_ylabel("delta(hhs_care_population)")
        axes[2].legend(fontsize=8)

        fig.tight_layout()
        out_path = fig_dir / "uac_cadence_and_accounting.png"
        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return str(out_path)

    def _plot_five_targets_overview(self, df: pd.DataFrame, targets: list[str], fig_dir: Path) -> str:
        fig, axes = plt.subplots(len(targets), 1, figsize=(11, 2.6 * len(targets)), sharex=True)
        dates = pd.to_datetime(df[self.config.date_column])
        colors = ["#2563eb", "#16a34a", "#d97706", "#0891b2", "#7c3aed"]
        for idx, (col, color) in enumerate(zip(targets, colors)):
            ax = axes[idx]
            ax.plot(dates, df[col], linewidth=1.1, color=color)
            ax.set_ylabel(col, fontsize=8)
            ax.set_title(f"{col} (mean={df[col].mean():.1f}, std={df[col].std():.1f})", fontsize=9)
            if col == "transfer_discharge_imbalance_proxy":
                ax.axhline(0, color="black", linewidth=0.7, linestyle="--")
        fig.autofmt_xdate()
        fig.tight_layout()
        out_path = fig_dir / "uac_five_targets_overview.png"
        fig.savefig(out_path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        return str(out_path)

    def run(self) -> UACResearchResult:
        run_id = bind_run_id()
        df = pd.read_csv(self._resolve(self.config.processed_data_path))
        df = df.sort_values(self.config.date_column).reset_index(drop=True)

        targets = [c for c in self.config.target_columns if c in df.columns]
        all_series = targets + [c for c in self.config.upstream_driver_columns if c in df.columns and c not in targets]

        # Feature store count
        fs_dir = self._resolve(self.config.feature_store_dir)
        feature_count = 0
        if fs_dir.exists():
            store = FeatureStore(fs_dir)
            try:
                latest_df, _ = store.load_latest()
                feature_count = max(0, latest_df.shape[1] - 1)
            except Exception:
                feature_count = 0

        # Execute Phase 3 analytical labs on UAC series
        trend_res = TrendLab(
            seasonal_period=self.config.observation_seasonal_period,
            min_observations=self.config.min_observations_for_stl,
        ).analyze(df, all_series, self.config.date_column)

        seas_res = SeasonalityLab().analyze(df, all_series, self.config.date_column)
        obs5_seasonality = {
            col: self._obs_step_seasonality_strength(df[col], self.config.observation_seasonal_period)
            for col in all_series
        }

        stat_res = StationarityLab(
            alpha=self.config.stationarity_alpha,
            seasonal_period=self.config.observation_seasonal_period,
        ).analyze(df, all_series)

        acf_res = AutocorrelationLab(max_lags=self.config.max_acf_lags).analyze(df, all_series)
        cp_res = ChangePointLab(
            method=self.config.cp_method,
            penalty=self.config.cp_penalty,
            min_size=self.config.cp_min_size,
        ).analyze(df, targets, self.config.date_column)

        anom_res = AnomalyLab(
            rolling_window=self.config.anomaly_rolling_window,
            rolling_zscore_threshold=self.config.anomaly_z_threshold,
            isolation_forest_contamination=self.config.anomaly_contamination,
            random_state=42,
        ).analyze(df, targets, self.config.date_column, seasonal_period=self.config.observation_seasonal_period)

        dist_res = DistributionLab(alpha=self.config.stationarity_alpha).analyze(df, all_series)
        cross_corr = self._cross_lag_correlations(df)

        # Calendar coverage vs populated observations
        dt = pd.to_datetime(df[self.config.date_column])
        span_days = int((dt.max() - dt.min()).days + 1)

        # Load Phase 1 UAC quality score if available
        quality_score = 0.99
        qr_path = self.project_root / "reports/uac_data_engineering/uac_data_quality_report.json"
        if qr_path.exists():
            try:
                quality_score = float(json.loads(qr_path.read_text(encoding="utf-8")).get("overall_score", 0.99))
            except Exception:
                pass

        readiness_engine = ForecastReadinessEngine(ReadinessWeights())
        per_target_readiness: dict[str, dict[str, Any]] = {}
        for col in targets:
            t_strength = [trend_res[col].trend_strength] if col in trend_res else [0.5]
            s_strength = [max(obs5_seasonality.get(col, 0.0), seas_res[col].dominant_strength if col in seas_res else 0.0)]
            st_flag = [stat_res[col].adf_stationary and stat_res[col].kpss_stationary] if col in stat_res else [False]
            a_rate = (len(anom_res[col].anomalies) / max(len(df), 1)) if col in anom_res else 0.0

            rep = readiness_engine.score(
                dataset_health_score=quality_score,
                historical_coverage_days=span_days,
                trend_strengths=t_strength,
                seasonality_strengths=s_strength,
                stationarity_flags=st_flag,
                missing_value_summary={col: float(df[col].isna().mean())},
                feature_count=feature_count,
                anomaly_rate=a_rate,
            )
            r_dict = rep.to_dict()
            r_dict["obs_5step_seasonality_strength"] = float(obs5_seasonality.get(col, 0.0))
            r_dict["stl_dominant_calendar_strength"] = float(seas_res[col].dominant_strength) if col in seas_res else 0.0
            r_dict["adf_stationary"] = bool(stat_res[col].adf_stationary) if col in stat_res else None
            r_dict["kpss_stationary"] = bool(stat_res[col].kpss_stationary) if col in stat_res else None
            r_dict["recommended_transform"] = stat_res[col].recommended_transformation if col in stat_res else "inspect"
            r_dict["change_point_count"] = int(len(cp_res[col].change_points)) if col in cp_res else 0
            r_dict["anomaly_count"] = int(len(anom_res[col].anomalies)) if col in anom_res else 0
            r_dict["acf_memory_length_obs"] = int(acf_res[col].memory_length) if col in acf_res else 0
            r_dict["ks_half_split_shift_detected"] = bool(dist_res[col].distribution_shift_detected) if col in dist_res else None
            # Honest caveat for transfer_discharge_imbalance_proxy
            if col == "transfer_discharge_imbalance_proxy":
                r_dict["domain_caveat"] = (
                    "Composite proxy (cbp_transfers - hhs_discharges); inherits non-stationary regime shifts "
                    "and does not satisfy exact HHS balance identity (corr=0.217 on 1-day steps)."
                )
            elif not (st_flag[0]):
                r_dict["domain_caveat"] = "Non-stationary level/regime shift observed across 2023-2025; differencing or regime-aware features required."
            else:
                r_dict["domain_caveat"] = "Standard irregular Sun-Thu observation cadence applies."
            per_target_readiness[col] = r_dict

        # Overall composite readiness across the 5 targets
        all_trends = [trend_res[c].trend_strength for c in targets if c in trend_res]
        all_seas = [obs5_seasonality.get(c, 0.0) for c in targets]
        all_stat = [bool(stat_res[c].adf_stationary and stat_res[c].kpss_stationary) for c in targets if c in stat_res]
        avg_anom_rate = float(np.mean([len(anom_res[c].anomalies) / max(len(df), 1) for c in targets if c in anom_res]))
        overall_readiness = readiness_engine.score(
            dataset_health_score=quality_score,
            historical_coverage_days=span_days,
            trend_strengths=all_trends,
            seasonality_strengths=all_seas,
            stationarity_flags=all_stat,
            missing_value_summary={c: float(df[c].isna().mean()) for c in targets},
            feature_count=feature_count,
            anomaly_rate=avg_anom_rate,
        )

        # Model strategy recommendations (NOTE: historical populated count = 720 < 730 DL threshold!)
        strategy_recs = ForecastStrategyEngine().recommend(
            historical_coverage_days=len(df),  # 720 populated observations (honest effective sample size!)
            avg_seasonality_strength=float(np.mean(all_seas)) if all_seas else 0.0,
            avg_trend_strength=float(np.mean(all_trends)) if all_trends else 0.0,
            avg_stationary_fraction=float(np.mean(all_stat)) if all_stat else 0.0,
            feature_count=feature_count,
            anomaly_rate=avg_anom_rate,
        )

        # Generate figures
        rep_dir = self._resolve(self.config.reports_dir)
        fig_dir = self._resolve(self.config.figures_dir)
        rep_dir.mkdir(parents=True, exist_ok=True)
        fig_dir.mkdir(parents=True, exist_ok=True)

        studio = VisualizationStudio(fig_dir)
        fig_paths: list[str] = [
            self._plot_cadence_and_accounting(df, fig_dir),
            self._plot_five_targets_overview(df, targets, fig_dir),
            studio.plot_readiness_dashboard(overall_readiness.dimension_scores, overall_readiness.overall_score),
        ]
        for col in targets:
            fig_paths.append(studio.plot_trend(df, self.config.date_column, col))
            fig_paths.append(studio.plot_rolling_statistics(df, self.config.date_column, col, window=10))
            if col in acf_res:
                fig_paths.append(studio.plot_acf_pacf(acf_res[col].acf_values, acf_res[col].pacf_values, col))
            if col in cp_res:
                fig_paths.append(studio.plot_change_points(df, self.config.date_column, col, [c.index for c in cp_res[col].change_points]))
            fig_paths.append(studio.plot_distribution(df, col))

        diagnostics_payload = {
            "run_id": run_id,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "pipeline_version": self.config.pipeline_version,
            "populated_observations": len(df),
            "calendar_span_days": span_days,
            "date_min": str(df[self.config.date_column].min()),
            "date_max": str(df[self.config.date_column].max()),
            "cadence_note": "Irregular Sun-Thu (~5 obs/week); observation-step seasonal period = 5 evaluated alongside Phase 3 calendar periods.",
            "overall_readiness": overall_readiness.to_dict(),
            "per_target_readiness": per_target_readiness,
            "trend": {k: v.to_dict() for k, v in trend_res.items()},
            "seasonality_calendar_periods": {k: v.to_dict() for k, v in seas_res.items()},
            "seasonality_obs5_strength": obs5_seasonality,
            "stationarity": {k: v.to_dict() for k, v in stat_res.items()},
            "autocorrelation": {k: v.to_dict() for k, v in acf_res.items()},
            "change_points": {k: v.to_dict() for k, v in cp_res.items()},
            "anomalies": {k: v.to_dict() for k, v in anom_res.items()},
            "distribution": {k: v.to_dict() for k, v in dist_res.items()},
            "cross_series_lag_correlations": cross_corr,
            "strategy_recommendations": [r.to_dict() for r in strategy_recs],
            "figure_paths": fig_paths,
        }

        diag_path = rep_dir / "uac_research_diagnostics.json"
        diag_path.write_text(
            json.dumps(
                diagnostics_payload,
                indent=2,
                default=lambda o: o.item() if hasattr(o, "item") else str(o),
            ),
            encoding="utf-8",
        )

        # Markdown report
        md_lines = [
            "# UAC ForecastLab Time-Series Research & Readiness Report",
            "",
            f"- **Run ID:** `{run_id}`",
            f"- **Sample Size:** `{len(df)}` populated reporting observations (`{span_days}` calendar days: `{df['date'].min()}` to `{df['date'].max()}`)",
            f"- **Composite Forecast Readiness Score:** **{overall_readiness.overall_score:.1%}** (`{overall_readiness.confidence}`)",
            f"- **Cadence Policy:** Observation-indexed across Sun–Thu releases; missing Friday/Saturday & holidays preserved without interpolation.",
            "",
            "## Per-Target Forecasting Readiness Summary",
            "",
            "| Target | Overall Readiness | Confidence | Trend Strength | Obs-5 Seasonality | ADF Stat. | KPSS Stat. | Recommended Transform | Change Points | Anomalies |",
            "|---|---:|---|---:|---:|---|---|---|---:|---:|",
        ]
        for t in targets:
            r = per_target_readiness[t]
            tr = trend_res[t].trend_strength if t in trend_res else 0.0
            md_lines.append(
                f"| `{t}` | {r['overall_score']:.1%} | {r['confidence']} | {tr:.3f} | "
                f"{r['obs_5step_seasonality_strength']:.3f} | {r['adf_stationary']} | "
                f"{r['kpss_stationary']} | {r['recommended_transform']} | "
                f"{r['change_point_count']} | {r['anomaly_count']} |"
            )

        md_lines += ["", "## Model Family Readiness (Prepared for Phase 0.3 — Not Executed Yet)", ""]
        for rec in strategy_recs:
            md_lines.append(rec.to_markdown())

        md_lines += ["", "## Stationarity & Structural Shifts by Series", ""]
        for col in all_series:
            if col in stat_res:
                md_lines.append(stat_res[col].to_markdown())
            if col in dist_res:
                md_lines.append(dist_res[col].to_markdown())

        md_path = rep_dir / "uac_research_report.md"
        md_path.write_text("\n".join(md_lines), encoding="utf-8")

        return UACResearchResult(
            run_id=run_id,
            diagnostics_json_path=str(diag_path),
            report_md_path=str(md_path),
            figure_paths=fig_paths,
            overall_readiness_score=overall_readiness.overall_score,
            per_target_readiness=per_target_readiness,
            recommended_families=[r.model_family for r in strategy_recs if r.recommended],
        )
