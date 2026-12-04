"""
ExplainX & Forecast Reliability Orchestration Pipeline (Phase 0.4).

Executes end-to-end across all 35 persisted UAC target x horizon champions:
1. Model-specific ExplainX generation & disk cache population.
2. Composite `reliability_indicator` (0-100) + empirical validation.
3. Small-sample prediction interval calibration audit + adaptive comparison.
4. Out-of-sample residual diagnostics + multi-signal drift monitoring.
5. 2024 vs 2025 regime shift & `s=5` weekday alignment verification.
6. Exports structured JSON/CSV artifacts, 10 Streamlit-ready payload contracts,
   and 13 publication-grade matplotlib figures under `reports/uac_explainability/figures/`.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml

from src.uac.diagnostics_drift import UACDiagnosticsAndDriftAnalyzer
from src.uac.domain import UAC_TARGET_NAMES
from src.uac.explainx import UACExplainXEngine
from src.uac.reliability import UACReliabilityAnalyzer

MODEL_SHORT = {
    "sarima": "SAR",
    "arima": "ARI",
    "ets": "ETS",
    "linear_regression": "LIN",
    "random_forest": "RF",
    "gradient_boosting": "GB",
    "lightgbm": "LGBM",
    "catboost": "CAT",
    "xgboost": "XGB",
    "last_value": "LV",
    "seasonal_naive": "SN",
    "moving_average": "MA",
    "drift": "DRF",
}


class UACExplainXPipeline:
    """Runs Phase 0.4 ExplainX, Reliability, Diagnostics, Drift, and Visual Reporting."""

    def __init__(self, project_root: str | Path, config_path: str | Path | None = None) -> None:
        self.project_root = Path(project_root).resolve()
        self.config_path = (
            Path(config_path)
            if config_path is not None
            else self.project_root / "configs" / "uac_explainability_config.yaml"
        )
        with self.config_path.open("r", encoding="utf-8") as fh:
            self.config = yaml.safe_load(fh)

        paths = self.config.get("paths", {})
        self.reports_dir = self.project_root / paths.get("reports_dir", "reports/uac_explainability")
        self.cache_dir = self.project_root / paths.get("cache_dir", "reports/uac_explainability/cache")
        self.figures_dir = self.project_root / paths.get("figures_dir", "reports/uac_explainability/figures")
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.figures_dir.mkdir(parents=True, exist_ok=True)

        exp_cfg = self.config.get("explainability", {})
        self.explain_engine = UACExplainXEngine(
            project_root=self.project_root,
            cache_dir=self.cache_dir,
            global_shap_max_samples=int(exp_cfg.get("global_shap_max_samples", 120)),
            permutation_repeats=int(exp_cfg.get("permutation_repeats", 5)),
            top_k_features=int(exp_cfg.get("top_k_features", 12)),
            collinearity_corr_threshold=float(exp_cfg.get("collinearity_corr_threshold", 0.80)),
        )
        self.reliability_analyzer = UACReliabilityAnalyzer(
            project_root=self.project_root,
            config_path=self.config_path,
        )
        self.diag_analyzer = UACDiagnosticsAndDriftAnalyzer(
            project_root=self.project_root,
            config_path=self.config_path,
        )

    def _write_json(self, filename: str, payload: Any) -> Path:
        out_path = self.reports_dir / filename
        out_path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        return out_path

    def _run_all_explanations(self) -> dict[str, Any]:
        bench = self.reliability_analyzer.benchmark_data
        by_target: dict[str, dict[str, Any]] = {}
        method_counts: dict[str, int] = {}
        shap_count = 0
        tree_max_errors: list[float] = []
        ready_count = 0

        for target in UAC_TARGET_NAMES:
            by_target[target] = {}
            for h_key, h_data in bench["targets"][target]["horizons"].items():
                h_type = str(h_data["horizon_type"])
                h_val = int(h_data["horizon_value"])
                res = self.explain_engine.explain(
                    target=target,
                    horizon_type=h_type,
                    horizon_value=h_val,
                    use_cache=True,
                )
                d = res.to_public_dict()
                by_target[target][h_key] = d
                if res.status == "ready":
                    ready_count += 1
                meth = str(res.explanation_method or "unavailable")
                method_counts[meth] = method_counts.get(meth, 0) + 1
                if res.shap_applicable:
                    shap_count += 1
                    err = res.consistency_check.get("reconstruction_abs_error")
                    if err is not None:
                        tree_max_errors.append(float(err))

        return {
            "pipeline_version": self.config.get("pipeline_version", "0.4.0-uac-explainx"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "total_champions": 35,
                "ready_count": ready_count,
                "shap_applicable_count": shap_count,
                "non_shap_count": 35 - shap_count,
                "explanation_method_counts": method_counts,
                "tree_shap_max_reconstruction_error_overall": round(max(tree_max_errors), 6)
                if tree_max_errors
                else None,
            },
            "targets": by_target,
        }

    def _build_dashboard_contracts(
        self,
        explain_summary: dict[str, Any],
        reliability_report: dict[str, Any],
        residual_report: dict[str, Any],
        drift_report: dict[str, Any],
        regime_report: dict[str, Any],
    ) -> dict[str, Any]:
        """Builds validated representative payload contracts for 10 Phase 0.5 dashboard panels."""
        sample_tree = explain_summary["targets"]["hhs_discharges"]["obs_1"]
        sample_lin = explain_summary["targets"]["hhs_care_population"]["obs_6"]
        sample_stat = explain_summary["targets"]["hhs_care_population"]["obs_1"]
        sample_rel = reliability_report["targets"]["hhs_care_population"]["horizons"][0]
        sample_res = residual_report["targets"]["hhs_care_population"]["obs_1"]

        return {
            "schema_version": "0.4.0-dashboard-contracts",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "contracts": {
                "1_champion_summary_card": {
                    "target": sample_rel["target"],
                    "horizon_key": sample_rel["horizon_key"],
                    "champion_model": sample_rel["champion_model"],
                    "model_category": sample_rel["model_category"],
                    "reliability_indicator": sample_rel["reliability_indicator"],
                    "reliability_band": sample_rel["reliability_band"],
                },
                "2_explanation_waterfall_local": {
                    "target": sample_tree["target"],
                    "horizon_key": sample_tree["horizon_key"],
                    "baseline_reference_prediction": sample_tree["baseline_reference_prediction"],
                    "explained_prediction": sample_tree["explained_prediction"],
                    "local_contributions_top": sample_tree["local_contributions"][:8],
                },
                "3_global_feature_importance_bar": {
                    "target": sample_lin["target"],
                    "horizon_key": sample_lin["horizon_key"],
                    "explanation_method": sample_lin["explanation_method"],
                    "global_importance": sample_lin["global_importance"][:10],
                },
                "4_reliability_gauge_breakdown": {
                    "indicator_label": sample_rel["indicator_label"],
                    "reliability_indicator": sample_rel["reliability_indicator"],
                    "component_scores": sample_rel["component_scores"],
                    "weights": sample_rel["weights"],
                },
                "5_prediction_interval_band_chart": {
                    "coverage_80_raw": sample_rel["interval_summary_80"]["raw_latest_calibrated_bounds"],
                    "coverage_80_constrained": sample_rel["interval_summary_80"]["constrained_presentation"],
                    "small_sample_warning": sample_rel["small_sample_calibration_warning"],
                    "evaluated_trace": sample_rel["interval_summary_80"]["evaluated_trace"],
                },
                "6_residual_diagnostics_panel": {
                    "target": sample_res["target"],
                    "horizon_key": sample_res["horizon_key"],
                    "summary_stats": sample_res["summary_stats"],
                    "independence_checks": sample_res["independence_checks"],
                    "residual_trace": sample_res["residual_trace"],
                },
                "7_drift_alerts_table": {
                    "alert_summary": drift_report["alert_summary"],
                    "alerts_sample": drift_report["alerts"][:5],
                },
                "8_regime_shift_comparison": {
                    "model_rank_stability_summary": regime_report["regime_comparison"][
                        "model_rank_stability_summary"
                    ],
                    "targets_overview": {
                        t: {
                            "mean_2024": regime_report["regime_comparison"]["targets"][t]["regime_2024"]["mean"],
                            "mean_2025": regime_report["regime_comparison"]["targets"][t]["regime_2025"]["mean"],
                        }
                        for t in UAC_TARGET_NAMES
                    },
                },
                "9_seasonal_alignment_audit": regime_report["seasonal_obs5_alignment_audit"],
                "10_causal_limitations_banner": {
                    "causal_disclaimer": sample_stat["causal_disclaimer"],
                    "limitations": sample_stat["limitations"],
                },
            },
        }

    # ------------------------------------------------------------------
    # Figures Generation (13 research & operational figures)
    # ------------------------------------------------------------------

    def _generate_figures(
        self,
        explain_summary: dict[str, Any],
        reliability_report: dict[str, Any],
        residual_report: dict[str, Any],
        drift_report: dict[str, Any],
        regime_report: dict[str, Any],
    ) -> list[str]:
        plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "figure.dpi": 140})
        generated: list[str] = []
        horizons_order = ["obs_1", "obs_2", "obs_3", "obs_6", "cal_7d", "cal_14d", "cal_30d"]
        short_target = {
            "hhs_care_population": "HHS Care Pop",
            "hhs_discharges": "HHS Discharges",
            "cbp_custody_population": "CBP Custody Pop",
            "cbp_transfers": "CBP Transfers",
            "transfer_discharge_imbalance_proxy": "Imbalance Proxy",
        }

        def _save(fig: plt.Figure, name: str) -> None:
            path = self.figures_dir / name
            fig.tight_layout()
            fig.savefig(path, dpi=140, bbox_inches="tight")
            plt.close(fig)
            generated.append(f"reports/uac_explainability/figures/{name}")

        # Fig 01: Reliability Heatmap (5 x 7)
        mat = np.zeros((len(UAC_TARGET_NAMES), len(horizons_order)))
        annots = np.empty((len(UAC_TARGET_NAMES), len(horizons_order)), dtype=object)
        for i, t in enumerate(UAC_TARGET_NAMES):
            h_map = {h["horizon_key"]: h for h in reliability_report["targets"][t]["horizons"]}
            for j, hk in enumerate(horizons_order):
                rec = h_map[hk]
                mat[i, j] = rec["reliability_indicator"]
                m_abbr = MODEL_SHORT.get(rec["champion_model"], rec["champion_model"][:4].upper())
                annots[i, j] = f"{rec['reliability_indicator']:.1f}\n({m_abbr})"

        fig, ax = plt.subplots(figsize=(10.5, 4.8))
        im = ax.imshow(mat, cmap="YlGnBu", vmin=40, vmax=95, aspect="auto")
        ax.set_xticks(range(len(horizons_order)), horizons_order)
        ax.set_yticks(range(len(UAC_TARGET_NAMES)), [short_target[t] for t in UAC_TARGET_NAMES])
        ax.set_title("Phase 0.4 Operational Reliability Indicator (0-100, Non-Probability) Across 35 Champions")
        for i in range(len(UAC_TARGET_NAMES)):
            for j in range(len(horizons_order)):
                color = "white" if mat[i, j] >= 75 else "black"
                ax.text(j, i, annots[i, j], ha="center", va="center", color=color, fontsize=8, fontweight="bold")
        fig.colorbar(im, ax=ax, label="reliability_indicator (0-100)")
        _save(fig, "fig01_reliability_heatmap_targets_x_horizons.png")

        # Fig 02: Reliability Component Breakdown by Target (Mean across horizons)
        comps = [
            "accuracy_efficiency",
            "stability_consistency",
            "bias_control",
            "interval_calibration",
            "freshness_and_readiness",
        ]
        comp_means = {c: [] for c in comps}
        for t in UAC_TARGET_NAMES:
            hs = reliability_report["targets"][t]["horizons"]
            for c in comps:
                comp_means[c].append(float(np.mean([h["component_scores"][c] for h in hs])))

        fig, ax = plt.subplots(figsize=(10.5, 4.5))
        x = np.arange(len(UAC_TARGET_NAMES))
        w = 0.15
        for idx, c in enumerate(comps):
            ax.bar(x + (idx - 2) * w, comp_means[c], width=w, label=c.replace("_", " ").title())
        ax.set_xticks(x, [short_target[t] for t in UAC_TARGET_NAMES])
        ax.set_ylim(0, 108)
        ax.set_ylabel("Mean Component Score (0-100)")
        ax.set_title("Mean Reliability Sub-Component Scores by UAC Target (Averaged Across 7 Horizons)")
        ax.legend(ncol=3, fontsize=8, loc="upper right")
        ax.grid(axis="y", alpha=0.25)
        _save(fig, "fig02_reliability_component_breakdown.png")

        # Dynamically pick verified Tree, Delta-Tree, Linear, and Statistical champions
        all_exps = [
            explain_summary["targets"][t][hk]
            for t in UAC_TARGET_NAMES
            for hk in horizons_order
        ]
        tree_flow = next(
            (e for e in all_exps if e["shap_applicable"] and not e["structural_details"].get("use_residual_delta")),
            explain_summary["targets"]["hhs_discharges"]["obs_1"],
        )
        tree_stock = next(
            (e for e in all_exps if e["shap_applicable"] and e["structural_details"].get("use_residual_delta")),
            tree_flow,
        )
        lin_champ = next(
            (e for e in all_exps if e["explanation_method"] == "linear_ridge_standardized_decomposition"),
            all_exps[0],
        )
        stat_champs = [
            e for e in all_exps if e["explanation_method"] == "statistical_structural_decomposition"
        ][:2]

        # Fig 03: Tree SHAP Global Importance
        g_imp = tree_flow["global_importance"][:10][::-1]
        fig, ax = plt.subplots(figsize=(9.5, 4.6))
        names = [g["feature"] for g in g_imp]
        shap_vals = [g["mean_abs_shap"] for g in g_imp]
        ax.barh(names, shap_vals, color="#1f77b4")
        ax.set_xlabel("Mean |SHAP Value| (target scale)")
        ax.set_title(
            f"Tree SHAP Global Importance: {tree_flow['target']} {tree_flow['horizon_key']} ({tree_flow['champion_model']})"
        )
        ax.grid(axis="x", alpha=0.25)
        _save(fig, "fig03_tree_shap_global_importance_hhs_discharges.png")

        # Fig 04: Local SHAP Contributions (Stock vs Flow Tree Champions)
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
        for ax, (ex, subtitle) in zip(
            axes,
            [
                (tree_stock, f"{tree_stock['target']} {tree_stock['horizon_key']} (Delta/Tree)"),
                (tree_flow, f"{tree_flow['target']} {tree_flow['horizon_key']} (Direct Flow Tree)"),
            ],
        ):
            lc = ex["local_contributions"][:8][::-1]
            f_names = [c["feature"] for c in lc]
            vals = [float(c.get("shap_contribution", c.get("contribution", 0.0))) for c in lc]
            colors = ["#2ca02c" if v >= 0 else "#d62728" for v in vals]
            ax.barh(f_names, vals, color=colors)
            ax.axvline(0, color="black", linewidth=0.8)
            ax.set_title(f"{subtitle} [{ex['champion_model']}]")
            ax.set_xlabel("Local SHAP Contribution")
            ax.grid(axis="x", alpha=0.25)
        _save(fig, "fig04_tree_shap_local_waterfall_stock_vs_flow.png")

        # Fig 05: Linear Ridge Local Contributions
        lc_lin = lin_champ["local_contributions"][:10][::-1]
        fig, ax = plt.subplots(figsize=(9.5, 4.6))
        lin_vals = [float(c.get("contribution", 0.0)) for c in lc_lin]
        colors = ["#2ca02c" if v >= 0 else "#d62728" for v in lin_vals]
        ax.barh([c["feature"] for c in lc_lin], lin_vals, color=colors)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel("Exact Linear Contribution (target units)")
        ax.set_title(
            f"Linear Ridge Local Contributions: {lin_champ['target']} {lin_champ['horizon_key']} ({lin_champ['champion_model']})"
        )
        ax.grid(axis="x", alpha=0.25)
        _save(fig, "fig05_linear_standardized_vs_unscaled_contributions.png")

        # Fig 06: Statistical Structural Recent Observations
        fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3))
        for ax, ex in zip(axes, stat_champs):
            rec_win = ex["structural_details"].get("recent_observations_window", [])[-8:]
            ax.plot(range(len(rec_win)), [r["value"] for r in rec_win], marker="o", linewidth=1.8, label="Recent Actuals")
            ax.axhline(ex["explained_prediction"], color="#d62728", linestyle="--", label="Point Forecast")
            ax.set_xticks(range(len(rec_win)), [r["date"] for r in rec_win], rotation=28, ha="right", fontsize=7.5)
            ax.set_title(f"{ex['target']} {ex['horizon_key']} ({ex['champion_model'].upper()})")
            ax.set_ylabel("Observed Target Level")
            ax.legend(fontsize=8)
            ax.grid(alpha=0.25)
        _save(fig, "fig06_statistical_structural_decomposition.png")

        # Fig 07: Interval Empirical Coverage vs Nominal + Wilson 95% CI
        recs_80 = [
            (f"{short_target[t]} {h['horizon_key']}", h["interval_summary_80"]["rolling_oos_conformal"])
            for t in UAC_TARGET_NAMES
            for h in reliability_report["targets"][t]["horizons"]
        ]
        labels_7 = [r[0] for r in recs_80[::2]]
        covs = [r[1]["empirical_coverage"] for r in recs_80[::2]]
        lo_err = [max(0.0, r[1]["empirical_coverage"] - r[1]["wilson_95_ci_coverage"][0]) for r in recs_80[::2]]
        hi_err = [max(0.0, r[1]["wilson_95_ci_coverage"][1] - r[1]["empirical_coverage"]) for r in recs_80[::2]]

        fig, ax = plt.subplots(figsize=(11.5, 4.6))
        xi = np.arange(len(labels_7))
        ax.errorbar(xi, covs, yerr=[lo_err, hi_err], fmt="o", capsize=3, color="#1f77b4", label="Empirical + 95% Wilson CI")
        ax.axhline(0.80, color="#d62728", linestyle="--", linewidth=1.5, label="Nominal 80% Target")
        ax.set_xticks(xi, labels_7, rotation=40, ha="right", fontsize=7.5)
        ax.set_ylim(0.15, 1.05)
        ax.set_ylabel("80% Interval Empirical Coverage")
        ax.set_title("Small-Sample (n=8-9) 80% Conformal Coverage with 95% Binomial Wilson Intervals")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.25)
        _save(fig, "fig07_interval_coverage_vs_nominal_with_wilson_ci.png")

        # Fig 08: Raw vs Non-Negative Constrained Bounds
        count_audit = reliability_report["interval_audits"]["hhs_discharges"]["cal_7d"]["coverage_80"]
        proxy_audit = reliability_report["interval_audits"]["transfer_discharge_imbalance_proxy"]["cal_7d"]["coverage_80"]
        fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
        for ax, aud, title in zip(
            axes,
            [count_audit, proxy_audit],
            [
                "hhs_discharges cal_7d (Non-Negative Clamping Applied for Display)",
                "transfer_discharge_imbalance_proxy cal_7d (Signed: NO Clamping)",
            ],
        ):
            pts = aud["evaluated_trace"]
            ts = [p["target_timestamp"] for p in pts]
            xs = np.arange(len(ts))
            ax.fill_between(
                xs,
                [p["raw_lower"] for p in pts],
                [p["raw_upper"] for p in pts],
                color="#aec7e8",
                alpha=0.5,
                label="Raw Calibrated 80% Band",
            )
            if "constrained_lower_non_negative" in pts[0]:
                ax.plot(xs, [p["constrained_lower_non_negative"] for p in pts], "g--", label="Constrained Lower (>=0)")
            ax.plot(xs, [p["predicted"] for p in pts], "b-", label="Predicted")
            ax.plot(xs, [p["actual"] for p in pts], "ko", markersize=4, label="Actual")
            ax.axhline(0.0, color="gray", linestyle=":", linewidth=1.0)
            ax.set_xticks(xs, ts, rotation=30, ha="right", fontsize=7.5)
            ax.set_title(title, fontsize=9)
            ax.legend(fontsize=7.5)
            ax.grid(alpha=0.25)
        _save(fig, "fig08_raw_vs_non_negative_constrained_intervals.png")

        # Fig 09: Rolling Conformal vs Adaptive Scaled Winkler Score
        rc_scores, ad_scores, bar_lbls = [], [], []
        for t in UAC_TARGET_NAMES:
            aud = reliability_report["interval_audits"][t]["cal_7d"]["coverage_80"]
            rc_scores.append(aud["rolling_oos_conformal"]["interval_score"])
            ad_scores.append(aud["adaptive_scaled_conformal_comparison"]["interval_score"])
            bar_lbls.append(short_target[t])
        fig, ax = plt.subplots(figsize=(9.5, 4.4))
        xi = np.arange(len(bar_lbls))
        ax.bar(xi - 0.18, rc_scores, width=0.35, label="Rolling OOS Conformal (Phase 0.3)")
        ax.bar(xi + 0.18, ad_scores, width=0.35, label="Adaptive Volatility-Scaled Conformal")
        ax.set_xticks(xi, bar_lbls)
        ax.set_ylabel("80% Winkler Interval Score (Lower is Better)")
        ax.set_title("Conformal Interval Audit at cal_7d: Fixed Rolling Conformal vs Adaptive Volatility Scaling")
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=0.25)
        _save(fig, "fig09_rolling_vs_adaptive_conformal_winkler.png")

        # Fig 10: Residual Diagnostics Grid (HHS Care Pop obs_1 & HHS Discharges cal_7d)
        fig, axes = plt.subplots(2, 2, figsize=(11, 6.2))
        for row_idx, (t_name, hk, label) in enumerate(
            [("hhs_care_population", "obs_1", "HHS Care Pop obs_1"), ("hhs_discharges", "cal_7d", "HHS Discharges cal_7d")]
        ):
            r_info = residual_report["targets"][t_name][hk]
            r_trace = r_info["residual_trace"]
            resids = [x["residual"] for x in r_trace]
            dates = [x["target_timestamp"] for x in r_trace]
            axes[row_idx, 0].bar(range(len(resids)), resids, color=["#2ca02c" if v >= 0 else "#d62728" for v in resids])
            axes[row_idx, 0].axhline(0, color="black", linewidth=0.8)
            axes[row_idx, 0].set_xticks(range(len(dates)), dates, rotation=35, ha="right", fontsize=7)
            axes[row_idx, 0].set_title(f"{label} OOS Residuals (Actual - Pred)")
            axes[row_idx, 0].grid(axis="y", alpha=0.25)

            acf_v = r_info["independence_checks"]["acf_lags_1_to_k"]
            lags = list(range(1, len(acf_v) + 1))
            axes[row_idx, 1].bar(lags, acf_v, color="#1f77b4")
            axes[row_idx, 1].axhline(0, color="black", linewidth=0.8)
            ci_bound = 1.96 / np.sqrt(max(1, r_info["n_oos_residuals"]))
            axes[row_idx, 1].axhline(ci_bound, color="red", linestyle="--", linewidth=0.9)
            axes[row_idx, 1].axhline(-ci_bound, color="red", linestyle="--", linewidth=0.9)
            axes[row_idx, 1].set_title(
                f"{label} Residual ACF (LB p={r_info['independence_checks']['ljung_box_p_value']})"
            )
            axes[row_idx, 1].set_xlabel("Lag")
            axes[row_idx, 1].grid(axis="y", alpha=0.25)
        _save(fig, "fig10_residual_diagnostics_summary_grid.png")

        # Fig 11: Drift PSI Across Targets & Top Origin Features
        psi_items = [
            (f"Target: {short_target[t]}", drift_report["target_distribution_drift"][t]["psi"])
            for t in UAC_TARGET_NAMES
        ] + [
            (f"Feat: {fd['feature']}", fd["psi"])
            for fd in drift_report["feature_distribution_drift"][:7]
        ]
        psi_items = psi_items[::-1]
        fig, ax = plt.subplots(figsize=(9.5, 5.2))
        vals = [x[1] for x in psi_items]
        cols = ["#d62728" if v >= 0.5 else "#ff7f0e" if v >= 0.25 else "#bcbd22" if v >= 0.10 else "#2ca02c" for v in vals]
        ax.barh([x[0] for x in psi_items], vals, color=cols)
        ax.axvline(0.10, color="#bcbd22", linestyle="--", label="WATCH (0.10)")
        ax.axvline(0.25, color="#ff7f0e", linestyle="--", label="WARNING (0.25)")
        ax.axvline(0.50, color="#d62728", linestyle="--", label="CRITICAL (0.50)")
        ax.set_xlabel("Population Stability Index (PSI: 2024 Reference vs 2025 Current)")
        ax.set_title("2024 vs 2025 Distribution Drift (Target & Top Origin Features)")
        ax.legend(fontsize=8)
        ax.grid(axis="x", alpha=0.25)
        _save(fig, "fig11_drift_psi_and_ks_heatmap.png")

        # Fig 12: Regime Shift 2024 vs 2025 Spearman Rank Stability
        rshifts = regime_report["regime_comparison"]["per_target_horizon_rank_shifts"]
        fig, ax = plt.subplots(figsize=(11.5, 4.4))
        rhos = [r["spearman_rank_corr_2024_vs_2025"] or 0.0 for r in rshifts]
        lbls = [f"{short_target[r['target']]} {r['horizon_key']}" for r in rshifts]
        c_bars = ["#2ca02c" if r["pooled_champion_is_2025_best"] else "#1f77b4" for r in rshifts]
        ax.bar(range(len(rhos)), rhos, color=c_bars)
        ax.axhline(0.0, color="black", linewidth=0.8)
        ax.set_xticks(range(len(lbls)), lbls, rotation=60, ha="right", fontsize=7)
        ax.set_ylabel("Spearman Rank Corr (2024 vs 2025 Model MAE)")
        ax.set_title("Model Ranking Stability Across Regimes (Green = Pooled Champion Also Best in 2025)")
        ax.grid(axis="y", alpha=0.25)
        _save(fig, "fig12_regime_shift_2024_vs_2025_rank_stability.png")

        # Fig 13: Obs-5 Seasonal Lag Calendar Span Distribution
        s_aud = regime_report["seasonal_obs5_alignment_audit"]
        dist = s_aud["calendar_span_days_distribution"]
        spans = [int(k) for k in dist.keys()]
        counts = [dist[k] for k in dist.keys()]
        fig, ax = plt.subplots(figsize=(9.5, 4.2))
        bars = ax.bar(spans, counts, color=["#2ca02c" if s == 7 else "#ff7f0e" for s in spans])
        ax.set_xticks(spans)
        ax.set_xlabel("Actual Calendar Days Spanned by Fixed 5-Observation Lag (dt[t] - dt[t-5])")
        ax.set_ylabel("Observation Pair Count")
        ax.set_title(
            f"Observation-Step s=5 Alignment Audit: Exact Same-Weekday Match = "
            f"{s_aud['same_weekday_match_count']}/{s_aud['total_valid_lag5_pairs']} ({s_aud['same_weekday_match_rate']:.2%})"
        )
        for b, cnt in zip(bars, counts):
            ax.text(b.get_x() + b.get_width() / 2.0, cnt + 5, str(cnt), ha="center", fontsize=8)
        ax.grid(axis="y", alpha=0.25)
        _save(fig, "fig13_obs5_seasonal_alignment_audit.png")

        return generated

    def run_all(self) -> dict[str, Any]:
        explain_summary = self._run_all_explanations()
        reliability_report = self.reliability_analyzer.run_all()
        residual_report = self.diag_analyzer.analyze_all_residuals()
        drift_report = self.diag_analyzer.analyze_drift()
        regime_report = self.diag_analyzer.analyze_regimes_and_seasonality()

        # Export interval audit subset cleanly
        interval_report = {
            "pipeline_version": self.config.get("pipeline_version", "0.4.0-uac-explainx"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "summary": reliability_report["interval_comparison_summary"],
            "targets": reliability_report["interval_audits"],
        }

        contracts = self._build_dashboard_contracts(
            explain_summary, reliability_report, residual_report, drift_report, regime_report
        )
        figure_paths = self._generate_figures(
            explain_summary, reliability_report, residual_report, drift_report, regime_report
        )

        # Write CSV summary of 35 reliability + key explain/residual metrics
        rows = []
        for t in UAC_TARGET_NAMES:
            for rec in reliability_report["targets"][t]["horizons"]:
                hk = rec["horizon_key"]
                ex = explain_summary["targets"][t][hk]
                rd = residual_report["targets"][t][hk]
                rows.append(
                    {
                        "target": t,
                        "horizon_key": hk,
                        "champion_model": rec["champion_model"],
                        "model_category": rec["model_category"],
                        "reliability_indicator": rec["reliability_indicator"],
                        "reliability_band": rec["reliability_band"],
                        "explanation_method": ex["explanation_method"],
                        "shap_applicable": ex["shap_applicable"],
                        "cov_80_empirical": rec["interval_summary_80"]["rolling_oos_conformal"]["empirical_coverage"],
                        "cov_95_empirical": rec["interval_summary_95"]["rolling_oos_conformal"]["empirical_coverage"],
                        "small_sample_warning": rec["small_sample_calibration_warning"],
                        "residual_mean_bias": rd["summary_stats"]["mean_bias"],
                        "residual_ljung_box_p": rd["independence_checks"]["ljung_box_p_value"],
                        "pre_2025_mae": rec["key_metrics"]["pre_2025_mae"],
                        "post_2025_mae": rec["key_metrics"]["post_2025_mae"],
                    }
                )
        pd.DataFrame(rows).to_csv(self.reports_dir / "uac_reliability_summary.csv", index=False)

        self._write_json("uac_explainx_summary.json", explain_summary)
        self._write_json("uac_reliability_report.json", reliability_report)
        self._write_json("uac_interval_calibration_report.json", interval_report)
        self._write_json("uac_residual_diagnostics.json", residual_report)
        self._write_json("uac_drift_monitoring.json", drift_report)
        self._write_json("uac_regime_analysis.json", regime_report)
        self._write_json("uac_dashboard_contracts.json", contracts)

        manifest = {
            "pipeline_version": self.config.get("pipeline_version", "0.4.0-uac-explainx"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "explainx_summary": explain_summary["summary"],
            "reliability_validation": reliability_report["empirical_validation"],
            "interval_summary": reliability_report["interval_comparison_summary"],
            "residual_summary": residual_report["summary"],
            "drift_alert_summary": drift_report["alert_summary"],
            "regime_rank_summary": regime_report["regime_comparison"]["model_rank_stability_summary"],
            "seasonal_obs5_summary": {
                k: regime_report["seasonal_obs5_alignment_audit"][k]
                for k in (
                    "total_valid_lag5_pairs",
                    "same_weekday_match_count",
                    "same_weekday_match_rate",
                    "exact_7_calendar_days_rate",
                    "calendar_span_days_min",
                    "calendar_span_days_max",
                )
            },
            "figure_paths": figure_paths,
        }
        self._write_json("uac_phase04_manifest.json", manifest)
        return manifest


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    pipeline = UACExplainXPipeline(root)
    result = pipeline.run_all()
    print(json.dumps(result, indent=2))
