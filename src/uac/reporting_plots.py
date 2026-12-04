"""Reproducible Phase 0.3 Benchmark Research Plots & Tabular Summaries."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def generate_uac_benchmark_charts(
    results_json_path: str | Path,
    processed_csv_path: str | Path,
    figures_dir: str | Path,
) -> list[str]:
    """Generate all required Phase 0.3 reproducible charts from saved JSON/CSV results."""
    fig_dir = Path(figures_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    res = json.loads(Path(results_json_path).read_text(encoding="utf-8"))
    df = pd.read_csv(processed_csv_path).sort_values("date").reset_index(drop=True)
    dates = pd.to_datetime(df["date"])
    saved: list[str] = []

    plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "axes.grid": True, "grid.alpha": 0.3})

    targets = list(res["targets"].keys())

    # 1. Target Time-Series & Chronological Splits Overview
    fig, axes = plt.subplots(len(targets), 1, figsize=(11, 2.5 * len(targets)), sharex=True)
    for ax, t in zip(axes, targets):
        ax.plot(dates, df[t], color="#1e40af", linewidth=1.0)
        ax.axvline(dates.iloc[260], color="#0d9488", linestyle="--", linewidth=1, label="WF Start (260)" if t == targets[0] else None)
        ax.axvline(dates.iloc[500], color="#dc2626", linestyle="--", linewidth=1, label="Locked Test (500)" if t == targets[0] else None)
        ax.set_title(t, fontsize=9)
        ax.set_ylabel("Count", fontsize=8)
    axes[0].legend(loc="upper right", fontsize=8)
    fig.suptitle("UAC Five Operational Targets & Walk-Forward / Locked Holdout Splits", y=1.01)
    fig.tight_layout()
    p1 = fig_dir / "uac_targets_chronological_splits.png"
    fig.savefig(p1, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(p1))

    # 2. Forecast vs Actual & 3. Model Comparison & 5. Residual Diagnostics per Target
    for t in targets:
        t_info = res["targets"][t]

        # 2. Forecast vs Actual (obs_1, obs_6, cal_14d)
        fig, axes = plt.subplots(3, 1, figsize=(11, 8), sharex=True)
        for ax, hk in zip(axes, ["obs_1", "obs_6", "cal_14d"]):
            hinfo = t_info["horizons"][hk]
            cm = hinfo["champion_selection"].get("champion_model")
            if cm:
                tr = hinfo["models"][cm]["trace"]
                tdt = pd.to_datetime([x["actual_observation_timestamp"] for x in tr])
                act = np.array([x["actual"] for x in tr])
                prd = np.array([x["predicted"] for x in tr])
                q80 = hinfo["models"][cm].get("conformal_radius_80") or 0.0
                ax.plot(tdt, act, "o-", markersize=3, color="#111827", label="Actual")
                ax.plot(tdt, prd, "s--", markersize=3, color="#2563eb", label=f"Champion: {cm}")
                if q80 > 0:
                    ax.fill_between(tdt, prd - q80, prd + q80, alpha=0.2, color="#2563eb", label="80% OOS Conformal Band")
                ax.axvline(dates.iloc[500], color="#dc2626", linestyle=":", linewidth=1)
                ax.set_title(f"{t} — {hk} (MAE={hinfo['models'][cm]['full_metrics']['mae']:.1f})", fontsize=9)
                ax.legend(loc="upper right", fontsize=7)
        fig.autofmt_xdate()
        fig.tight_layout()
        pf = fig_dir / f"uac_forecast_vs_actual_{t}.png"
        fig.savefig(pf, dpi=150, bbox_inches="tight")
        plt.close(fig)
        saved.append(str(pf))

        # 3. Model Comparison Bar Chart (MAE at obs_1 & cal_14d)
        m_names = list(t_info["horizons"]["obs_1"]["models"].keys())
        mae_obs1 = [t_info["horizons"]["obs_1"]["models"][m]["full_metrics"]["mae"] for m in m_names]
        mae_cal14 = [t_info["horizons"]["cal_14d"]["models"][m]["full_metrics"]["mae"] for m in m_names]
        x = np.arange(len(m_names))
        w = 0.38
        fig, ax = plt.subplots(figsize=(11, 4.5))
        ax.bar(x - w / 2, mae_obs1, w, label="obs_1 MAE", color="#2563eb")
        ax.bar(x + w / 2, mae_cal14, w, label="cal_14d MAE", color="#0d9488")
        ax.set_xticks(x)
        ax.set_xticklabels(m_names, rotation=35, ha="right", fontsize=8)
        ax.set_title(f"Model MAE Comparison — {t}")
        ax.set_ylabel("MAE")
        ax.legend()
        fig.tight_layout()
        pm = fig_dir / f"uac_model_comparison_{t}.png"
        fig.savefig(pm, dpi=150, bbox_inches="tight")
        plt.close(fig)
        saved.append(str(pm))

        # 5. Residual Diagnostics (Champion on obs_1 & obs_6)
        cm1 = t_info["horizons"]["obs_1"]["champion_selection"].get("champion_model")
        if cm1:
            tr1 = t_info["horizons"]["obs_1"]["models"][cm1]["trace"]
            resids = np.array([x["predicted"] - x["actual"] for x in tr1])
            fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
            axes[0].plot(pd.to_datetime([x["actual_observation_timestamp"] for x in tr1]), resids, "o-", markersize=3, color="#7c3aed")
            axes[0].axhline(0, color="black", linestyle="--", linewidth=0.8)
            axes[0].set_title(f"OOS Residuals Over Time — {t} obs_1 ({cm1})", fontsize=9)
            axes[0].tick_params(axis="x", rotation=25)
            axes[1].hist(resids, bins=12, color="#7c3aed", alpha=0.75)
            axes[1].axvline(0, color="black", linestyle="--", linewidth=0.8)
            axes[1].set_title("Residual Distribution (pred - actual)", fontsize=9)
            fig.tight_layout()
            pr = fig_dir / f"uac_residual_diagnostics_{t}.png"
            fig.savefig(pr, dpi=150, bbox_inches="tight")
            plt.close(fig)
            saved.append(str(pr))

    # 4. Horizon-wise Error Curves (normalized WAPE across all 5 targets)
    h_keys = ["obs_1", "obs_2", "obs_3", "obs_6", "cal_7d", "cal_14d", "cal_30d"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    for t in targets:
        wapes = []
        smapes = []
        for hk in h_keys:
            hinfo = res["targets"][t]["horizons"][hk]
            cm = hinfo["champion_selection"].get("champion_model")
            fm = hinfo["models"][cm]["full_metrics"] if cm else {}
            wapes.append(fm.get("wape") or 0.0)
            smapes.append(fm.get("smape") or 0.0)
        axes[0].plot(h_keys, wapes, "o-", label=t)
        axes[1].plot(h_keys, smapes, "s--", label=t)
    axes[0].set_title("Champion WAPE (%) Across Horizons")
    axes[1].set_title("Champion sMAPE (%) Across Horizons")
    for ax in axes:
        ax.tick_params(axis="x", rotation=30)
        ax.legend(fontsize=7)
    fig.tight_layout()
    ph = fig_dir / "uac_horizon_error_curves.png"
    fig.savefig(ph, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(ph))

    # 6. Prediction Interval Calibration Coverage Chart (80% & 95% nominal lines)
    fig, ax = plt.subplots(figsize=(11, 4.5))
    x = np.arange(len(targets))
    cov80_vals, cov95_vals = [], []
    for t in targets:
        c80s, c95s = [], []
        for hk in h_keys:
            cm = res["targets"][t]["horizons"][hk]["champion_selection"].get("champion_model")
            if cm:
                c80s.append(res["targets"][t]["horizons"][hk]["models"][cm]["calibration_80"]["rolling_oos_conformal"]["empirical_coverage"])
                c95s.append(res["targets"][t]["horizons"][hk]["models"][cm]["calibration_95"]["rolling_oos_conformal"]["empirical_coverage"])
        cov80_vals.append(float(np.mean(c80s)) if c80s else 0.0)
        cov95_vals.append(float(np.mean(c95s)) if c95s else 0.0)
    ax.bar(x - 0.18, cov80_vals, 0.35, label="Mean Empirical 80% Conformal Cov.", color="#2563eb")
    ax.bar(x + 0.18, cov95_vals, 0.35, label="Mean Empirical 95% Conformal Cov.", color="#16a34a")
    ax.axhline(0.80, color="#1d4ed8", linestyle="--", label="80% Nominal")
    ax.axhline(0.95, color="#15803d", linestyle="--", label="95% Nominal")
    ax.set_xticks(x)
    ax.set_xticklabels(targets, rotation=20, ha="right", fontsize=8)
    ax.set_ylim(0, 1.08)
    ax.set_title("Champion Out-of-Sample Prediction Interval Calibration Coverage")
    ax.legend(fontsize=8)
    fig.tight_layout()
    pi = fig_dir / "uac_pi_calibration.png"
    fig.savefig(pi, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(pi))

    # 7. Model Stability (Fold-MAE CV) Heatmap across targets for obs_6
    all_models = list(res["targets"][targets[0]]["horizons"]["obs_6"]["models"].keys())
    cv_mat = np.zeros((len(targets), len(all_models)))
    for i, t in enumerate(targets):
        for j, m in enumerate(all_models):
            minfo = res["targets"][t]["horizons"]["obs_6"]["models"].get(m)
            cv_mat[i, j] = minfo["full_metrics"]["prediction_stability_cv"] if minfo else np.nan
    fig, ax = plt.subplots(figsize=(11, 4.2))
    im = ax.imshow(cv_mat, cmap="YlOrRd", aspect="auto")
    ax.set_yticks(range(len(targets)))
    ax.set_yticklabels(targets, fontsize=8)
    ax.set_xticks(range(len(all_models)))
    ax.set_xticklabels(all_models, rotation=30, ha="right", fontsize=8)
    for i in range(len(targets)):
        for j in range(len(all_models)):
            v = cv_mat[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=7, color="black")
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Fold-to-Fold MAE Coefficient of Variation (obs_6; lower = more stable)")
    fig.tight_layout()
    ps = fig_dir / "uac_model_stability_cv.png"
    fig.savefig(ps, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(ps))

    # 8. Cross-Target Lag & Ablation Chart
    ct = res["cross_target_analysis"]
    abl = ct["controlled_oos_ablation_hhs_care_obs6"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    corr_labels = ["Lag5 Transfers->Care\n(Level)", "Lag5 Transfers->Care\n(Diff)", "Lag1 Custody->Transfers\n(Level)", "Lag1 Disch->Care\n(Diff)"]
    corr_vals = [
        ct["reproduced_lag5_cbp_transfers_vs_hhs_care_level_corr"],
        ct["lag5_cbp_transfers_vs_hhs_care_diff_corr"],
        ct["lag1_cbp_custody_vs_cbp_transfers_corr"],
        ct["lag1_hhs_discharges_vs_hhs_care_diff_corr"],
    ]
    axes[0].bar(corr_labels, corr_vals, color=["#2563eb", "#dc2626", "#0d9488", "#f59e0b"])
    axes[0].axhline(0, color="black", linewidth=0.6)
    axes[0].tick_params(axis="x", rotation=18, labelsize=8)
    axes[0].set_title("Cross-Target Correlation: Level vs First-Difference")
    axes[1].bar(
        ["Target-Only Ridge\n(obs_6)", "+ Upstream CBP Ridge\n(obs_6)"],
        [abl["target_only_ridge_mae"], abl["with_upstream_cbp_ridge_mae"]],
        color=["#64748b", "#2563eb"],
    )
    axes[1].set_title("OOS Ablation: Adding Upstream CBP Origin Features")
    axes[1].set_ylabel("MAE (hhs_care_population)")
    fig.tight_layout()
    pct = fig_dir / "uac_cross_target_lag_analysis.png"
    fig.savefig(pct, dpi=150, bbox_inches="tight")
    plt.close(fig)
    saved.append(str(pct))

    return saved
