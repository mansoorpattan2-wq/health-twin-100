"""
UAC Decision Intelligence & Scenario Simulation Pipeline Orchestrator (Phase 0.5).

Runs across persisted Phase 0.1-0.4 artifacts to export:
- `uac_decision_insights_summary.json` (all 5 targets x 7 horizons)
- `uac_scenario_benchmark_suite.json` (validated reference what-if scenarios + comparison)
- `uac_decision_dashboard_contracts.json` (8 Streamlit-ready contracts with schema, types, examples, rules)
- `uac_phase05_manifest.json`
- 8 publication-grade matplotlib research charts under `reports/uac_decision_engine/figures/`.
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

from src.uac.decision_intelligence import UACDecisionIntelligenceEngine
from src.uac.domain import UAC_TARGET_NAMES
from src.uac.scenario_simulation import ScenarioRequestSpec, UACScenarioSimulator


class UACDecisionPipeline:
    """Executes Phase 0.5 decision insights, scenario suite, contracts, and charts."""

    def __init__(self, project_root: str | Path, config_path: str | Path | None = None) -> None:
        self.project_root = Path(project_root).resolve()
        self.decision_engine = UACDecisionIntelligenceEngine(self.project_root, config_path=config_path)
        self.simulator = UACScenarioSimulator(self.project_root, config_path=config_path)
        paths = self.decision_engine.config.get("paths", {})
        self.reports_dir = self.project_root / paths.get("reports_dir", "reports/uac_decision_engine")
        self.figures_dir = self.project_root / paths.get("figures_dir", "reports/uac_decision_engine/figures")
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.figures_dir.mkdir(parents=True, exist_ok=True)

    def _write_json(self, filename: str, payload: Any) -> Path:
        out = self.reports_dir / filename
        out.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        return out

    def _run_all_insights(self) -> dict[str, Any]:
        horizons = [("obs", 1), ("obs", 2), ("obs", 3), ("obs", 6), ("cal", 7), ("cal", 14), ("cal", 30)]
        by_horizon: dict[str, Any] = {}
        total_signals = 0
        total_recs = 0
        sev_agg = {"INFO": 0, "WATCH": 0, "WARNING": 0, "CRITICAL": 0}

        for h_type, h_val in horizons:
            digest = self.decision_engine.build_all_insights(horizon_type=h_type, horizon_value=h_val)
            hk = digest["horizon_key"]
            by_horizon[hk] = digest
            total_signals += digest["total_signals"]
            total_recs += digest["total_recommendations"]
            for k, v in digest["signal_counts_by_severity"].items():
                sev_agg[k] = sev_agg.get(k, 0) + v

        return {
            "pipeline_version": self.decision_engine.config.get("pipeline_version", "0.5.0-uac-decision"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "horizons_covered": len(horizons),
                "target_horizon_pairs": len(horizons) * len(UAC_TARGET_NAMES),
                "total_operational_signals": total_signals,
                "total_review_recommendations": total_recs,
                "signal_counts_by_severity": sev_agg,
            },
            "horizons": by_horizon,
        }

    def _run_reference_scenarios(self) -> dict[str, Any]:
        specs = [
            ScenarioRequestSpec(
                scenario_type="transfer_increase",
                name="Transfers +25% (cal_7d)",
                baseline_target="cbp_transfers",
                horizon_type="cal",
                horizon_value=7,
                adjustment_percentage=25.0,
                duration_obs=5,
                description="Hypothetical +25% increase in CBP transfers at 7-day calendar horizon.",
            ),
            ScenarioRequestSpec(
                scenario_type="transfer_decrease",
                name="Transfers -25% (cal_7d)",
                baseline_target="cbp_transfers",
                horizon_type="cal",
                horizon_value=7,
                adjustment_percentage=-25.0,
                duration_obs=5,
                description="Hypothetical -25% decrease in CBP transfers at 7-day calendar horizon.",
            ),
            ScenarioRequestSpec(
                scenario_type="discharge_increase",
                name="Discharges +30% (cal_7d)",
                baseline_target="hhs_discharges",
                horizon_type="cal",
                horizon_value=7,
                adjustment_percentage=30.0,
                duration_obs=5,
                description="Hypothetical +30% increase in HHS discharges at 7-day calendar horizon.",
            ),
            ScenarioRequestSpec(
                scenario_type="discharge_decrease",
                name="Discharges -30% (cal_7d)",
                baseline_target="hhs_discharges",
                horizon_type="cal",
                horizon_value=7,
                adjustment_percentage=-30.0,
                duration_obs=5,
                description="Hypothetical -30% decrease in HHS discharges at 7-day calendar horizon.",
            ),
            ScenarioRequestSpec(
                scenario_type="combined_transfer_discharge",
                name="Combined Tightening (+25% Transfers / -20% Discharges, cal_7d)",
                baseline_target="transfer_discharge_imbalance_proxy",
                horizon_type="cal",
                horizon_value=7,
                transfer_adjustment_percentage=25.0,
                discharge_adjustment_percentage=-20.0,
                duration_obs=5,
                description="Hypothetical net flow pressure scenario (not causal care prediction).",
            ),
            ScenarioRequestSpec(
                scenario_type="combined_transfer_discharge",
                name="Combined Easing (-20% Transfers / +30% Discharges, cal_7d)",
                baseline_target="transfer_discharge_imbalance_proxy",
                horizon_type="cal",
                horizon_value=7,
                transfer_adjustment_percentage=-20.0,
                discharge_adjustment_percentage=30.0,
                duration_obs=5,
                description="Hypothetical net placement drawdown scenario.",
            ),
            ScenarioRequestSpec(
                scenario_type="custom_percentage",
                name="HHS Care Population +10% Custom Sensitivity (cal_7d)",
                baseline_target="hhs_care_population",
                horizon_type="cal",
                horizon_value=7,
                adjustment_percentage=10.0,
                duration_obs=5,
                description="Hypothetical +10% stress assumption on HHS care stock baseline.",
            ),
        ]
        executed = [self.simulator.run_scenario(s, created_by="phase05_pipeline") for s in specs]
        combined_pair = [executed[4], executed[5]]
        comparison = self.simulator.compare_scenarios(combined_pair)
        full_comparison = self.simulator.compare_scenarios(executed)
        return {
            "pipeline_version": self.decision_engine.config.get("pipeline_version", "0.5.0-uac-decision"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "scenario_count": len(executed),
            "scenarios": executed,
            "combined_proxy_comparison": comparison,
            "all_reference_comparison": full_comparison,
        }

    def _build_dashboard_contracts(
        self,
        insights_summary: dict[str, Any],
        scenario_suite: dict[str, Any],
    ) -> dict[str, Any]:
        cal7 = insights_summary["horizons"]["cal_7d"]
        sample_target = cal7["targets"]["hhs_care_population"]
        sample_interp = sample_target["interpretation"]
        sample_scen = scenario_suite["scenarios"][4]
        sample_cmp = scenario_suite["combined_proxy_comparison"]
        hist_df = self.decision_engine._get_df().tail(15)
        hist_rows = [
            {
                "date": str(r["date"]),
                "hhs_care_population": float(r["hhs_care_population"]),
                "hhs_discharges": float(r["hhs_discharges"]),
                "cbp_transfers": float(r["cbp_transfers"]),
            }
            for _, r in hist_df.iterrows()
        ]

        return {
            "schema_version": "0.5.0-uac-decision-contracts",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "contracts": {
                "1_executive_decision_summary": {
                    "schema": "UACDecisionSummaryResponse",
                    "field_descriptions": {
                        "horizon_key": "Active benchmark horizon key (e.g. cal_7d).",
                        "signal_counts_by_severity": "Counts of detected operational signals by INFO/WATCH/WARNING/CRITICAL.",
                        "targets": "Per-target latest observation, point forecast, interval bounds, and reliability indicator.",
                    },
                    "data_types": {
                        "horizon_key": "string",
                        "signal_counts_by_severity": "dict[string, int]",
                        "targets": "dict[string, object]",
                    },
                    "missing_data_behavior": "Missing forecast artifacts mark target status='unavailable'; zero synthetic interpolation.",
                    "provenance": {"source_endpoint": "GET /api/v1/uac/decision-summary", "pipeline_version": "0.5.0-uac-decision"},
                    "validation_rules": ["horizon_type in {'obs','cal'}", "horizon_value in valid Phase 0.3 set"],
                    "example_response": {
                        "horizon_key": cal7["horizon_key"],
                        "signal_counts_by_severity": cal7["signal_counts_by_severity"],
                        "total_signals": cal7["total_signals"],
                        "total_recommendations": cal7["total_recommendations"],
                    },
                },
                "2_forecast_interpretation": {
                    "schema": "UACForecastInterpretation",
                    "field_descriptions": {
                        "output_type": "Distinguishes persisted_champion_forecast from hypothetical outputs.",
                        "forecast_summary": "Direction, absolute & relative delta vs latest observation and trailing 20-obs mean.",
                        "uncertainty_context": "Reliability indicator (non-probability), raw vs non-negative constrained intervals.",
                    },
                    "data_types": {
                        "output_type": "string",
                        "forecast_summary": "object",
                        "uncertainty_context": "object",
                    },
                    "missing_data_behavior": "Explicitly returns status='unavailable' and omits fabricated bounds.",
                    "provenance": sample_interp["provenance"],
                    "validation_rules": ["target in official 5 UAC targets", "no silent horizon substitution"],
                    "example_response": {
                        "target": sample_interp["target"],
                        "horizon_key": sample_interp["horizon_key"],
                        "output_type": sample_interp["output_type"],
                        "forecast_summary": sample_interp["forecast_summary"],
                    },
                },
                "3_operational_signal_monitoring": {
                    "schema": "list[OperationalSignal]",
                    "field_descriptions": {
                        "signal_id": "Deterministic signal identifier.",
                        "signal_category": "Directional, activity, uncertainty, deviation, or degradation category.",
                        "severity": "INFO | WATCH | WARNING | CRITICAL.",
                        "detection_rule": "Explicit threshold expression.",
                    },
                    "data_types": {"observed_value": "float", "forecast_value": "float", "severity": "string"},
                    "missing_data_behavior": "If forecast is unavailable, signals list returns empty [] cleanly.",
                    "provenance": {"source_endpoint": "GET /api/v1/uac/decision-insights/{target}"},
                    "validation_rules": ["Non-causal language mandatory on all recommended_review_action strings."],
                    "example_response": sample_target["operational_signals"][:2],
                },
                "4_scenario_simulator": {
                    "schema": "UACScenarioResponse",
                    "field_descriptions": {
                        "output_type": "Strictly 'hypothetical_scenario_arithmetic' (is_actual_forecast=False).",
                        "assumptions": "Validated percentage or absolute adjustment inputs.",
                        "hypothetical_output": "Adjusted indicator, delta, calculation formula, limitations.",
                    },
                    "data_types": {"scenario_id": "string", "is_actual_forecast": "bool", "adjusted_indicator": "float"},
                    "missing_data_behavior": "Rejects execution with HTTP 404/422 if baseline champion forecast is unavailable.",
                    "provenance": sample_scen["provenance"],
                    "validation_rules": [
                        "adjustment_percentage in [-95.0, 500.0]",
                        "Never silently clamp user input",
                        "Reject negative hypothetical counts on non-negative targets",
                    ],
                    "example_response": {
                        "scenario_id": sample_scen["scenario_id"],
                        "scenario_name": sample_scen["scenario_name"],
                        "is_actual_forecast": sample_scen["is_actual_forecast"],
                        "hypothetical_output": sample_scen["hypothetical_output"],
                    },
                },
                "5_scenario_comparison": {
                    "schema": "UACScenarioComparisonResponse",
                    "field_descriptions": {
                        "baseline_vs_scenario": "Each scenario diff relative to persisted forecast baseline.",
                        "scenario_to_scenario_comparison": "Pairwise deltas across matching target/horizon scenarios.",
                        "objective_ranking_omitted": "Always True — refuses to rank without external objective weights.",
                    },
                    "data_types": {"scenario_count": "int", "objective_ranking_omitted": "bool"},
                    "missing_data_behavior": "Different target/horizon pairs set same_target_and_horizon=False and diff=null.",
                    "provenance": {"source_endpoint": "POST /api/v1/uac/scenarios/compare"},
                    "validation_rules": ["1 <= len(scenarios) <= 10"],
                    "example_response": {
                        "comparison_id": sample_cmp["comparison_id"],
                        "objective_ranking_omitted": sample_cmp["objective_ranking_omitted"],
                        "baseline_vs_scenario": sample_cmp["baseline_vs_scenario"],
                    },
                },
                "6_decision_support_recommendations": {
                    "schema": "list[ReviewRecommendation]",
                    "field_descriptions": {
                        "triggering_evidence": "Exact observed/diagnostic signal that triggered review advice.",
                        "recommended_review_action": "Non-policy planner review guidance.",
                    },
                    "data_types": {"severity": "string", "supporting_references": "object", "limitations": "list[string]"},
                    "missing_data_behavior": "Returns explicit artifact-restoration warning if champion missing.",
                    "provenance": {"source_endpoint": "GET /api/v1/uac/decision-insights/{target}"},
                    "validation_rules": ["Never mention shelter beds, nurse ratios, or budget figures."],
                    "example_response": sample_target["recommendations"][:2],
                },
                "7_uncertainty_and_reliability_context": {
                    "schema": "UncertaintyContext",
                    "field_descriptions": {
                        "reliability_indicator": "Composite 0-100 index (is_probability_of_correctness=False).",
                        "calibration_sample_size": "Rolling conformal warmup/evaluation counts.",
                    },
                    "data_types": {"reliability_indicator": "float", "is_probability_of_correctness": "bool"},
                    "missing_data_behavior": "Marks uncertainty_context.status='unavailable' rather than guessing.",
                    "provenance": {"phase04_source": "uac_reliability_report.json"},
                    "validation_rules": ["Never relabel indicator as probability."],
                    "example_response": sample_interp["uncertainty_context"],
                },
                "8_historical_trend_analysis": {
                    "schema": "UACHistoricalContextAndSeries",
                    "field_descriptions": {
                        "historical_context": "Latest date, trailing 5/20 obs means, 2025 regime stats, p85/p95.",
                        "recent_observations": "Irregular Sun-Thu observations without synthetic gap fill.",
                    },
                    "data_types": {"date": "ISO-8601 string", "values": "float"},
                    "missing_data_behavior": "Preserves agency gap structure cleanly.",
                    "provenance": {"dataset": "data/uac_processed/uac_processed_latest.csv"},
                    "validation_rules": ["Chronological date order strictly preserved."],
                    "example_response": {
                        "summary": sample_interp["historical_context"],
                        "recent_observations": hist_rows[-5:],
                    },
                },
            },
        }

    def _generate_figures(
        self,
        insights_summary: dict[str, Any],
        scenario_suite: dict[str, Any],
    ) -> list[str]:
        plt.rcParams.update({"font.size": 9, "axes.titlesize": 10, "figure.dpi": 140})
        generated: list[str] = []

        def _save(fig: plt.Figure, filename: str) -> None:
            p = self.figures_dir / filename
            fig.tight_layout()
            fig.savefig(p, dpi=140, bbox_inches="tight")
            plt.close(fig)
            generated.append(f"reports/uac_decision_engine/figures/{filename}")

        scenarios = scenario_suite["scenarios"]

        # Fig 01: Baseline vs Hypothetical Scenarios (bar pairs at cal_7d)
        fig, ax = plt.subplots(figsize=(10.5, 4.8))
        sc_sub = scenarios[:4] + [scenarios[6]]  # transfers +-25%, discharges +-30%, care +10%
        lbls = [s["scenario_name"].replace(" (cal_7d)", "") for s in sc_sub]
        base_vals = [s["baseline_forecast"]["point_forecast"] for s in sc_sub]
        hyp_vals = [s["hypothetical_output"]["adjusted_indicator"] for s in sc_sub]
        # Plot percentage deltas so HHS Care (2491) and Flows (8-18) share a readable chart!
        pct_deltas = [s["hypothetical_output"]["percentage_difference"] or 0.0 for s in sc_sub]
        colors = ["#d62728" if p > 0 else "#2ca02c" for p in pct_deltas]
        bars = ax.barh(lbls[::-1], pct_deltas[::-1], color=colors[::-1])
        ax.axvline(0, color="black", linewidth=0.9)
        ax.set_xlabel("Hypothetical Percentage Adjustment vs Baseline Champion Forecast (%)")
        ax.set_title("Baseline vs Hypothetical Scenario Assumptions at cal_7d (HYPOTHETICAL ARITHMETIC — NOT FORECAST)")
        for b, s in zip(bars, sc_sub[::-1]):
            val = b.get_width()
            offset = 1.2 if val >= 0 else -1.2
            ha = "left" if val >= 0 else "right"
            ax.text(
                val + offset,
                b.get_y() + b.get_height() / 2.0,
                f"{s['baseline_forecast']['point_forecast']:.1f} -> {s['hypothetical_output']['adjusted_indicator']:.1f}",
                va="center",
                ha=ha,
                fontsize=8,
            )
        ax.set_xlim(-45, 52)
        ax.grid(axis="x", alpha=0.25)
        _save(fig, "fig01_baseline_vs_hypothetical_scenarios.png")

        # Fig 02: Percentage Sensitivity Grid (cal_7d transfers & discharges vs derived proxy)
        pct_grid = np.linspace(-50.0, 100.0, 16)
        tr_base = scenarios[0]["baseline_forecast"]["point_forecast"]
        dis_base = scenarios[2]["baseline_forecast"]["point_forecast"]
        fig, ax = plt.subplots(figsize=(9.5, 4.5))
        ax.plot(pct_grid, tr_base * (1.0 + pct_grid / 100.0), "o-", label=f"Hypothetical cbp_transfers (base={tr_base:.2f})")
        ax.plot(pct_grid, dis_base * (1.0 + pct_grid / 100.0), "s-", label=f"Hypothetical hhs_discharges (base={dis_base:.2f})")
        ax.plot(
            pct_grid,
            tr_base * (1.0 + pct_grid / 100.0) - dis_base,
            "^--",
            label="Imbalance Proxy if Only Transfers Vary (Signed Valid)",
        )
        ax.axhline(0, color="gray", linestyle=":", linewidth=1.0)
        ax.axvline(0, color="gray", linestyle=":", linewidth=1.0)
        ax.set_xlabel("Hypothetical Assumption Change (%) at cal_7d")
        ax.set_ylabel("Hypothetical Children Count / Proxy Spread")
        ax.set_title("Percentage Scenario Sensitivity Surface (cal_7d; Linear Deterministic Arithmetic)")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.25)
        _save(fig, "fig02_percentage_scenario_sensitivity_grid.png")

        # Fig 03: Target-Wise Projected Changes vs Trailing 20-Obs Mean
        h_keys = ["obs_1", "cal_7d", "cal_14d", "cal_30d"]
        short_t = {
            "hhs_care_population": "HHS Care",
            "hhs_discharges": "HHS Disch",
            "cbp_custody_population": "CBP Cust",
            "cbp_transfers": "CBP Trans",
            "transfer_discharge_imbalance_proxy": "Imbal Proxy",
        }
        fig, ax = plt.subplots(figsize=(10.5, 4.6))
        x = np.arange(len(UAC_TARGET_NAMES))
        w = 0.18
        for idx, hk in enumerate(h_keys):
            vals = []
            for t in UAC_TARGET_NAMES:
                fs = insights_summary["horizons"][hk]["targets"][t]["interpretation"]["forecast_summary"]
                vals.append(fs["pct_change_from_trailing_20obs_mean"] or 0.0)
            ax.bar(x + (idx - 1.5) * w, vals, width=w, label=hk)
        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_xticks(x, [short_t[t] for t in UAC_TARGET_NAMES])
        ax.set_ylabel("Forecast % Difference vs Trailing 20-Obs Mean")
        ax.set_title("Target-Wise Baseline Forecast Deviations Relative to Trailing 20-Observation Mean")
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=0.25)
        _save(fig, "fig03_target_wise_forecast_changes_vs_latest.png")

        # Fig 04: Horizon-Wise Scenario Differences (+25% Transfers & +30% Discharges across all 7 horizons)
        all_h = [("obs", 1), ("obs", 2), ("obs", 3), ("obs", 6), ("cal", 7), ("cal", 14), ("cal", 30)]
        h_lbls, tr_base_h, tr_hyp_h, dis_base_h, dis_hyp_h = [], [], [], [], []
        for ht, hv in all_h:
            st = self.simulator.run_scenario(
                ScenarioRequestSpec("transfer_increase", "tr", "cbp_transfers", ht, hv, adjustment_percentage=25.0)
            )
            sd = self.simulator.run_scenario(
                ScenarioRequestSpec("discharge_increase", "dis", "hhs_discharges", ht, hv, adjustment_percentage=30.0)
            )
            h_lbls.append(st["horizon_key"])
            tr_base_h.append(st["baseline_forecast"]["point_forecast"])
            tr_hyp_h.append(st["hypothetical_output"]["adjusted_indicator"])
            dis_base_h.append(sd["baseline_forecast"]["point_forecast"])
            dis_hyp_h.append(sd["hypothetical_output"]["adjusted_indicator"])

        fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
        xi = np.arange(len(h_lbls))
        axes[0].plot(xi, tr_base_h, "o-", label="Baseline Persisted Forecast")
        axes[0].plot(xi, tr_hyp_h, "s--", color="#d62728", label="Hypothetical +25% Scenario")
        axes[0].set_xticks(xi, h_lbls, rotation=25)
        axes[0].set_title("cbp_transfers Across 7 Horizons (+25% What-If)")
        axes[0].set_ylabel("Children")
        axes[0].legend(fontsize=8)
        axes[0].grid(alpha=0.25)

        axes[1].plot(xi, dis_base_h, "o-", label="Baseline Persisted Forecast")
        axes[1].plot(xi, dis_hyp_h, "s--", color="#2ca02c", label="Hypothetical +30% Scenario")
        axes[1].set_xticks(xi, h_lbls, rotation=25)
        axes[1].set_title("hhs_discharges Across 7 Horizons (+30% What-If)")
        axes[1].set_ylabel("Children")
        axes[1].legend(fontsize=8)
        axes[1].grid(alpha=0.25)
        _save(fig, "fig04_horizon_wise_scenario_differences.png")

        # Fig 05: Combined Scenario Comparison Matrix Chart (cal_7d Signed Proxy)
        s_tight, s_ease = scenarios[4], scenarios[5]
        cats = [
            "Independent Proxy\nChampion (MA)",
            "Component Baseline\n(Transfers - Discharges)",
            "Tightening Scenario\n(+25% Tr / -20% Dis)",
            "Easing Scenario\n(-20% Tr / +30% Dis)",
        ]
        vals = [
            s_tight["baseline_forecast"]["independent_proxy_champion_forecast"],
            s_tight["baseline_forecast"]["component_derived_imbalance_proxy"],
            s_tight["hypothetical_output"]["adjusted_indicator"],
            s_ease["hypothetical_output"]["adjusted_indicator"],
        ]
        fig, ax = plt.subplots(figsize=(9.8, 4.4))
        bar_cols = ["#1f77b4", "#7f7f7f", "#d62728", "#2ca02c"]
        bars = ax.bar(cats, vals, color=bar_cols, width=0.52)
        ax.axhline(0, color="black", linewidth=0.9)
        ax.set_ylabel("Transfer - Discharge Imbalance Proxy (Signed Allowed)")
        ax.set_title("Combined Transfer-Discharge Scenario Comparison at cal_7d (Non-Identity Flow Proxy)")
        for b, v in zip(bars, vals):
            ax.text(
                b.get_x() + b.get_width() / 2.0,
                v + (0.6 if v >= 0 else -1.5),
                f"{v:+.2f}",
                ha="center",
                fontsize=8.5,
                fontweight="bold",
            )
        ax.grid(axis="y", alpha=0.25)
        _save(fig, "fig05_scenario_comparison_matrix_chart.png")

        # Fig 06: Historical vs Multi-Horizon Forecast Trend with Prediction Interval Overlay
        hist_tail = self.decision_engine._get_df().tail(25)
        fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
        for ax, t_name, title in zip(
            axes,
            ["hhs_care_population", "hhs_discharges"],
            ["HHS Care Population (SARIMA Multi-Horizon)", "HHS Discharges (Mixed Champions + Raw Bounds)"],
        ):
            hx = np.arange(len(hist_tail))
            ax.plot(hx, hist_tail[t_name].to_numpy(dtype=float), "k.-", label="Observed History (2025)")
            f_xs = [len(hist_tail) + off for off in (0, 5, 10, 21)]
            f_hks = ["obs_1", "cal_7d", "cal_14d", "cal_30d"]
            pts, lo80s, hi80s = [], [], []
            for hk in f_hks:
                itp = insights_summary["horizons"][hk]["targets"][t_name]["interpretation"]
                pts.append(itp["forecast_summary"]["point_forecast"])
                pi = itp["uncertainty_context"]["prediction_interval_80"]
                lo80s.append(pi["raw_calibrated_lower"])
                hi80s.append(pi["raw_calibrated_upper"])
            ax.fill_between(f_xs, lo80s, hi80s, color="#aec7e8", alpha=0.45, label="Raw Calibrated 80% PI")
            ax.plot(f_xs, pts, "bo--", label="Persisted Champion Forecasts")
            ax.set_title(title)
            ax.set_xlabel("Relative Observation Timeline")
            ax.set_ylabel("Children")
            ax.legend(fontsize=7.5)
            ax.grid(alpha=0.25)
        _save(fig, "fig06_historical_vs_multih_forecast_trend.png")

        # Fig 07: Uncertainty-Aware Scenario Overlay (cal_7d Baselines + 80% CI vs Hypothetical Swings)
        fig, ax = plt.subplots(figsize=(10.5, 4.5))
        pair_scens = [scenarios[0], scenarios[1], scenarios[2], scenarios[3]]
        y_pos = np.arange(len(pair_scens))
        for idx, s in enumerate(pair_scens):
            pi = s["baseline_forecast"]["prediction_interval_80"]
            lo = pi["raw_calibrated_lower"]
            hi = pi["raw_calibrated_upper"]
            base_p = s["baseline_forecast"]["point_forecast"]
            hyp_p = s["hypothetical_output"]["adjusted_indicator"]
            ax.hlines(idx, lo, hi, color="#1f77b4", linewidth=5, alpha=0.35, label="Baseline 80% Conformal Interval" if idx == 0 else "")
            ax.plot(base_p, idx, "ko", label="Baseline Point Forecast" if idx == 0 else "")
            ax.plot(hyp_p, idx, "rD", markersize=7, label="Hypothetical Scenario Output" if idx == 0 else "")
        ax.axvline(0, color="gray", linestyle=":", linewidth=1.0)
        ax.set_yticks(y_pos, [s["scenario_name"] for s in pair_scens])
        ax.set_xlabel("Children Count (cal_7d)")
        ax.set_title("Uncertainty-Aware Comparison: Hypothetical Scenario Shifts Inside Wide 2024-Calibrated 80% Bounds")
        ax.legend(fontsize=8, loc="upper right")
        ax.grid(axis="x", alpha=0.25)
        _save(fig, "fig07_uncertainty_aware_scenario_comparison.png")

        # Fig 08: Operational Signal Severity Counts Across Targets (obs_1 vs cal_7d vs cal_30d)
        fig, ax = plt.subplots(figsize=(9.5, 4.3))
        sevs = ["INFO", "WATCH", "WARNING", "CRITICAL"]
        hk_sample = ["obs_1", "obs_6", "cal_7d", "cal_14d", "cal_30d"]
        x = np.arange(len(hk_sample))
        bottom = np.zeros(len(hk_sample))
        sev_cols = {"INFO": "#2ca02c", "WATCH": "#ff7f0e", "WARNING": "#d62728", "CRITICAL": "#7f0000"}
        for sv in sevs:
            cnts = np.array([insights_summary["horizons"][hk]["signal_counts_by_severity"].get(sv, 0) for hk in hk_sample])
            ax.bar(x, cnts, bottom=bottom, label=sv, color=sev_cols[sv], width=0.5)
            bottom += cnts
        ax.set_xticks(x, hk_sample)
        ax.set_ylabel("Total Signals Detected Across 5 Targets")
        ax.set_title("Operational Signal Distribution Across Representative Horizons")
        ax.legend(fontsize=8)
        ax.grid(axis="y", alpha=0.25)
        _save(fig, "fig08_operational_signals_and_reliability_summary.png")

        return generated

    def run_all(self) -> dict[str, Any]:
        insights_summary = self._run_all_insights()
        scenario_suite = self._run_reference_scenarios()
        contracts = self._build_dashboard_contracts(insights_summary, scenario_suite)
        figures = self._generate_figures(insights_summary, scenario_suite)

        self._write_json("uac_decision_insights_summary.json", insights_summary)
        self._write_json("uac_scenario_benchmark_suite.json", scenario_suite)
        self._write_json("uac_decision_dashboard_contracts.json", contracts)

        manifest = {
            "pipeline_version": self.decision_engine.config.get("pipeline_version", "0.5.0-uac-decision"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "insights_summary": insights_summary["summary"],
            "reference_scenarios_executed": scenario_suite["scenario_count"],
            "dashboard_contracts_count": len(contracts["contracts"]),
            "figure_paths": figures,
        }
        self._write_json("uac_phase05_manifest.json", manifest)
        return manifest


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    pipe = UACDecisionPipeline(root)
    print(json.dumps(pipe.run_all(), indent=2))
