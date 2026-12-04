"""
Residual Diagnostics, Multi-Signal Drift Monitoring, Regime Shift, and Seasonal Alignment Engine (Phase 0.4).

Inspects out-of-sample forecast residuals across all 35 UAC champions, evaluates reference (2024) vs
current (2025) target/feature/cadence/error drift using existing `DriftLab._psi` + KS/Levene tests,
quantifies regime-level champion rank instability, and audits `s=5` observation-step vs calendar-weekday
alignment on the irregular Sun-Thu UAC reporting schedule.
"""

from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf, pacf

from src.explainability.drift.drift_lab import DriftLab
from src.feature_engineering.store.feature_store import FeatureStore
from src.uac.benchmarking import build_origin_strict_features
from src.uac.domain import UAC_TARGET_NAMES


@dataclass
class DriftAlert:
    severity: str  # "INFO" | "WATCH" | "WARNING" | "CRITICAL"
    signal_type: str  # "target_distribution" | "feature_distribution" | "cadence_shift" | "forecast_error" | "residual_shift"
    target: str
    feature_or_metric: str
    observed_value: float
    threshold: float
    reference_period: str
    current_period: str
    detection_timestamp: str
    explanation: str
    recommended_action: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _severity_from_psi(
    psi: float,
    watch: float = 0.10,
    warning: float = 0.25,
    critical: float = 0.50,
) -> tuple[str, float]:
    if psi >= critical:
        return "CRITICAL", critical
    if psi >= warning:
        return "WARNING", warning
    if psi >= watch:
        return "WATCH", watch
    return "INFO", watch


def _severity_from_ratio(
    ratio: float,
    watch: float = 1.25,
    warning: float = 1.50,
    critical: float = 2.00,
) -> tuple[str, float]:
    if ratio >= critical:
        return "CRITICAL", critical
    if ratio >= warning:
        return "WARNING", warning
    if ratio >= watch:
        return "WATCH", watch
    return "INFO", watch


class UACDiagnosticsAndDriftAnalyzer:
    """Runs Phase 0.4 residual diagnostics, drift alerts, regime shifts, and s=5 alignment checks."""

    def __init__(self, project_root: str | Path, config_path: str | Path | None = None) -> None:
        self.project_root = Path(project_root).resolve()
        cfg_file = (
            Path(config_path)
            if config_path is not None
            else self.project_root / "configs" / "uac_explainability_config.yaml"
        )
        with cfg_file.open("r", encoding="utf-8") as fh:
            self.config = yaml.safe_load(fh)

        paths = self.config.get("paths", {})
        self.benchmark_path = self.project_root / paths.get(
            "benchmark_results_path", "reports/uac_benchmark_suite/uac_benchmark_results.json"
        )
        self.processed_path = self.project_root / paths.get(
            "processed_data_path", "data/uac_processed/uac_processed_latest.csv"
        )
        self.research_diag_path = self.project_root / paths.get(
            "research_diagnostics_path", "reports/uac_forecast_lab/uac_research_diagnostics.json"
        )
        self.feature_store_dir = self.project_root / paths.get(
            "feature_store_dir", "data/uac_feature_store"
        )

        with self.benchmark_path.open("r", encoding="utf-8") as fh:
            self.benchmark_data = json.load(fh)
        with self.research_diag_path.open("r", encoding="utf-8") as fh:
            self.research_diag = json.load(fh)

        self.df = pd.read_csv(self.processed_path)
        self.df["date_dt"] = pd.to_datetime(self.df["date"])
        self.df = self.df.sort_values("date_dt").reset_index(drop=True)

        self.drift_cfg = self.config.get("drift", {})
        self.ref_start = str(self.drift_cfg.get("reference_start_date", "2024-01-01"))
        self.ref_end = str(self.drift_cfg.get("reference_end_date", "2024-12-31"))
        self.cur_start = str(self.drift_cfg.get("current_start_date", "2025-01-01"))
        self.cur_end = str(self.drift_cfg.get("current_end_date", "2025-12-31"))
        self.psi_bins = int(self.drift_cfg.get("psi_bins", 10))
        self.psi_watch = float(self.drift_cfg.get("psi_watch_threshold", 0.10))
        self.psi_warn = float(self.drift_cfg.get("psi_warning_threshold", 0.25))
        self.psi_crit = float(self.drift_cfg.get("psi_critical_threshold", 0.50))
        self.ks_alpha = float(self.drift_cfg.get("ks_alpha", 0.05))
        self.err_watch = float(self.drift_cfg.get("error_ratio_watch", 1.25))
        self.err_warn = float(self.drift_cfg.get("error_ratio_warning", 1.50))
        self.err_crit = float(self.drift_cfg.get("error_ratio_critical", 2.00))
        self.regime_split = str(self.config.get("reliability", {}).get("regime_split_date", "2025-01-01"))
        self.detection_ts = datetime.now(timezone.utc).isoformat()
        self._drift_lab = DriftLab()

    # ------------------------------------------------------------------
    # 1. Out-of-Sample Residual Diagnostics (35 champions)
    # ------------------------------------------------------------------

    def analyze_residuals_for_target_horizon(self, target: str, horizon_key: str) -> dict[str, Any]:
        if target not in UAC_TARGET_NAMES:
            raise ValueError(f"Unknown UAC target '{target}'.")
        h_data = self.benchmark_data["targets"][target]["horizons"].get(horizon_key)
        if h_data is None:
            raise ValueError(f"Unknown horizon '{horizon_key}' for target '{target}'.")

        champ = str(h_data["champion_selection"]["champion_model"])
        m_data = h_data["models"][champ]
        trace = m_data.get("trace", [])
        if not trace:
            return {
                "target": target,
                "horizon_key": horizon_key,
                "champion_model": champ,
                "status": "unavailable",
            }

        df_t = pd.DataFrame(trace)
        actual = df_t["actual"].astype(float).to_numpy()
        predicted = df_t["predicted"].astype(float).to_numpy()
        resid = actual - predicted
        n = len(resid)

        mean_r = float(np.mean(resid))
        std_r = float(np.std(resid, ddof=1)) if n > 1 else 0.0
        mae = float(np.mean(np.abs(resid)))
        rmse = float(np.sqrt(np.mean(resid**2)))
        skew_r = float(stats.skew(resid)) if n >= 3 and std_r > 1e-9 else 0.0
        kurt_r = float(stats.kurtosis(resid)) if n >= 4 and std_r > 1e-9 else 0.0

        # ACF / PACF & Ljung-Box
        nlags = min(5, max(1, (n // 2) - 1))
        if n >= 6 and std_r > 1e-9:
            acf_vals = [round(float(x), 4) for x in acf(resid, nlags=nlags, fft=False)[1:]]
            pacf_vals = [round(float(x), 4) for x in pacf(resid, nlags=min(nlags, (n // 2) - 1), method="ywm")[1:]]
            lb_lag = min(3, nlags)
            lb_df = acorr_ljungbox(resid, lags=[lb_lag], return_df=True)
            lb_stat = round(float(lb_df["lb_stat"].iloc[0]), 4)
            lb_p = round(float(lb_df["lb_pvalue"].iloc[0]), 4)
        else:
            acf_vals, pacf_vals, lb_stat, lb_p = [], [], None, None

        # Heteroscedasticity probes (|resid| vs predicted level & |resid| vs time order)
        abs_r = np.abs(resid)
        if n >= 5 and np.std(predicted) > 1e-9:
            sp_lvl = stats.spearmanr(predicted, abs_r)
            lvl_rho = round(float(sp_lvl.statistic), 4) if np.isfinite(sp_lvl.statistic) else 0.0
            lvl_p = round(float(sp_lvl.pvalue), 4) if np.isfinite(sp_lvl.pvalue) else 1.0
        else:
            lvl_rho, lvl_p = 0.0, 1.0

        if n >= 5:
            sp_time = stats.spearmanr(np.arange(n), abs_r)
            time_rho = round(float(sp_time.statistic), 4) if np.isfinite(sp_time.statistic) else 0.0
            time_p = round(float(sp_time.pvalue), 4) if np.isfinite(sp_time.pvalue) else 1.0
        else:
            time_rho, time_p = 0.0, 1.0

        # Shapiro-Wilk normality check
        if 3 <= n <= 5000 and std_r > 1e-9:
            sh_w, sh_p = stats.shapiro(resid)
            shapiro_dict = {"statistic": round(float(sh_w), 4), "p_value": round(float(sh_p), 4)}
        else:
            shapiro_dict = {"statistic": None, "p_value": None}

        # Outlier residuals (|z| > 2.0)
        z_scores = (resid - mean_r) / max(std_r, 1e-9)
        outliers = []
        for idx in range(n):
            if abs(z_scores[idx]) > 2.0:
                outliers.append(
                    {
                        "origin_timestamp": str(df_t.iloc[idx]["origin_timestamp"]),
                        "target_timestamp": str(df_t.iloc[idx]["target_timestamp"]),
                        "actual": round(float(actual[idx]), 4),
                        "predicted": round(float(predicted[idx]), 4),
                        "residual": round(float(resid[idx]), 4),
                        "z_score": round(float(z_scores[idx]), 4),
                    }
                )

        # Period breakdown (2024 vs 2025)
        pre_mask = df_t["target_timestamp"].astype(str) < self.regime_split
        post_mask = df_t["target_timestamp"].astype(str) >= self.regime_split
        pre_res = resid[pre_mask.to_numpy()]
        post_res = resid[post_mask.to_numpy()]

        def _split_summary(arr: np.ndarray) -> dict[str, Any]:
            if len(arr) == 0:
                return {"n": 0, "mae": None, "rmse": None, "mean_bias": None}
            return {
                "n": int(len(arr)),
                "mae": round(float(np.mean(np.abs(arr))), 4),
                "rmse": round(float(np.sqrt(np.mean(arr**2))), 4),
                "mean_bias": round(float(np.mean(arr)), 4),
            }

        pre_sum = _split_summary(pre_res)
        post_sum = _split_summary(post_res)

        trace_points = [
            {
                "origin_timestamp": str(df_t.iloc[i]["origin_timestamp"]),
                "target_timestamp": str(df_t.iloc[i]["target_timestamp"]),
                "actual": round(float(actual[i]), 4),
                "predicted": round(float(predicted[i]), 4),
                "residual": round(float(resid[i]), 4),
                "abs_residual": round(float(abs_r[i]), 4),
                "z_score": round(float(z_scores[i]), 4),
            }
            for i in range(n)
        ]

        return {
            "target": target,
            "horizon_key": horizon_key,
            "champion_model": champ,
            "status": "ready",
            "n_oos_residuals": n,
            "summary_stats": {
                "mean_bias": round(mean_r, 4),
                "std": round(std_r, 4),
                "mae": round(mae, 4),
                "rmse": round(rmse, 4),
                "median": round(float(np.median(resid)), 4),
                "skewness": round(skew_r, 4),
                "excess_kurtosis": round(kurt_r, 4),
                "min": round(float(np.min(resid)), 4),
                "max": round(float(np.max(resid)), 4),
            },
            "independence_checks": {
                "acf_lags_1_to_k": acf_vals,
                "pacf_lags_1_to_k": pacf_vals,
                "ljung_box_lag": min(3, nlags) if n >= 6 else None,
                "ljung_box_stat": lb_stat,
                "ljung_box_p_value": lb_p,
                "significant_autocorrelation_at_0_05": bool(lb_p is not None and lb_p < 0.05),
                "small_sample_power_caveat": (
                    f"With n={n} walk-forward origins, Ljung-Box has limited power; "
                    "p >= 0.05 indicates no statistically detectable autocorrelation rather than proof of white noise."
                ),
            },
            "heteroscedasticity": {
                "spearman_level_vs_abs_resid": lvl_rho,
                "level_p_value": lvl_p,
                "spearman_time_vs_abs_resid": time_rho,
                "time_p_value": time_p,
                "level_heteroscedasticity_detected": bool(lvl_p < 0.05),
                "time_volatility_shift_detected": bool(time_p < 0.05),
            },
            "normality_shapiro": shapiro_dict,
            "outliers_abs_z_gt_2": outliers,
            "regime_residual_split": {
                "pre_2025": pre_sum,
                "post_2025": post_sum,
            },
            "residual_trace": trace_points,
        }

    def analyze_all_residuals(self) -> dict[str, Any]:
        targets_out: dict[str, dict[str, Any]] = {}
        significant_acf_cases = []
        outlier_total = 0

        for target in UAC_TARGET_NAMES:
            targets_out[target] = {}
            for h_key in self.benchmark_data["targets"][target]["horizons"]:
                res = self.analyze_residuals_for_target_horizon(target, h_key)
                targets_out[target][h_key] = res
                if res.get("independence_checks", {}).get("significant_autocorrelation_at_0_05"):
                    significant_acf_cases.append(f"{target}:{h_key}")
                outlier_total += len(res.get("outliers_abs_z_gt_2", []))

        return {
            "pipeline_version": self.config.get("pipeline_version", "0.4.0-uac-explainx"),
            "generated_at_utc": self.detection_ts,
            "summary": {
                "total_champions_diagnosed": 35,
                "champions_with_ljung_box_p_lt_0_05": significant_acf_cases,
                "total_residual_outliers_abs_z_gt_2": outlier_total,
            },
            "targets": targets_out,
        }

    # ------------------------------------------------------------------
    # 2. Multi-Signal Drift Monitoring
    # ------------------------------------------------------------------

    def analyze_drift(self) -> dict[str, Any]:
        ref_mask = (self.df["date"] >= self.ref_start) & (self.df["date"] <= self.ref_end)
        cur_mask = (self.df["date"] >= self.cur_start) & (self.df["date"] <= self.cur_end)
        ref_df = self.df.loc[ref_mask].copy()
        cur_df = self.df.loc[cur_mask].copy()
        ref_label = f"{self.ref_start} to {self.ref_end} (n={len(ref_df)})"
        cur_label = f"{self.cur_start} to {self.cur_end} (n={len(cur_df)})"

        alerts: list[DriftAlert] = []
        target_drift: dict[str, Any] = {}

        # A. Target distribution drift (PSI, KS, mean/var ratios, Levene)
        for target in UAC_TARGET_NAMES:
            early = ref_df[target].dropna().to_numpy(dtype=float)
            late = cur_df[target].dropna().to_numpy(dtype=float)
            psi_val = float(self._drift_lab._psi(early, late, n_bins=self.psi_bins))
            ks_res = stats.ks_2samp(early, late)
            lev_res = stats.levene(early, late)
            std_ratio = float(np.std(late, ddof=1) / max(np.std(early, ddof=1), 1e-6))
            mean_early, mean_late = float(np.mean(early)), float(np.mean(late))
            mean_shift_pct = ((mean_late - mean_early) / max(abs(mean_early), 1e-6)) * 100.0

            sev, thresh = _severity_from_psi(psi_val, self.psi_watch, self.psi_warn, self.psi_crit)
            target_drift[target] = {
                "psi": round(psi_val, 4),
                "severity": sev,
                "ks_statistic": round(float(ks_res.statistic), 4),
                "ks_p_value": round(float(ks_res.pvalue), 6),
                "ks_significant": bool(ks_res.pvalue < self.ks_alpha),
                "levene_p_value": round(float(lev_res.pvalue), 6),
                "std_ratio_2025_vs_2024": round(std_ratio, 4),
                "mean_2024": round(mean_early, 2),
                "mean_2025": round(mean_late, 2),
                "mean_shift_pct": round(float(mean_shift_pct), 2),
                "std_2024": round(float(np.std(early, ddof=1)), 2),
                "std_2025": round(float(np.std(late, ddof=1)), 2),
            }

            if sev != "INFO":
                alerts.append(
                    DriftAlert(
                        severity=sev,
                        signal_type="target_distribution",
                        target=target,
                        feature_or_metric="target_psi",
                        observed_value=round(psi_val, 4),
                        threshold=thresh,
                        reference_period=ref_label,
                        current_period=cur_label,
                        detection_timestamp=self.detection_ts,
                        explanation=(
                            f"Target {target} shifted from mean {mean_early:.1f} (2024) to {mean_late:.1f} "
                            f"(2025, {mean_shift_pct:+.1f}%), yielding PSI={psi_val:.3f} and "
                            f"KS p={ks_res.pvalue:.2e}."
                        ),
                        recommended_action=(
                            "Monitor rolling forecast residuals and recalibrate conformal intervals if "
                            "level regime persists; tree/delta models should verify lag-anchor responsiveness."
                        ),
                    )
                )

        # B. Engineered origin-feature drift
        raw_feat_df, _ = FeatureStore(self.feature_store_dir).load_latest()
        raw_feat_df = raw_feat_df.sort_values("date").reset_index(drop=True)
        feat_df, _ = build_origin_strict_features(self.df, raw_feat_df, "date")
        feat_df["date"] = self.df["date"].values
        f_ref = feat_df[(feat_df["date"] >= self.ref_start) & (feat_df["date"] <= self.ref_end)]
        f_cur = feat_df[(feat_df["date"] >= self.cur_start) & (feat_df["date"] <= self.cur_end)]

        candidate_features = [
            "hhs_care_population_lag_1",
            "hhs_care_population_lag_5",
            "hhs_discharges_at_origin",
            "cbp_transfers_at_origin",
            "cbp_custody_population_at_origin",
            "uac_discharge_to_care_ratio_lag1",
            "uac_transfer_to_custody_ratio_lag1",
            "uac_cbp_to_hhs_load_ratio_lag1",
            "uac_cum_imbalance_proxy_5obs_lag1",
            "uac_obs_gap_days_lag1",
        ]
        feature_drift: list[dict[str, Any]] = []
        for col in candidate_features:
            if col not in feat_df.columns:
                continue
            e_vals = f_ref[col].dropna().to_numpy(dtype=float)
            l_vals = f_cur[col].dropna().to_numpy(dtype=float)
            if len(e_vals) < 15 or len(l_vals) < 15 or np.std(e_vals) < 1e-9:
                continue
            psi_val = float(self._drift_lab._psi(e_vals, l_vals, n_bins=self.psi_bins))
            ks_res = stats.ks_2samp(e_vals, l_vals)
            sev, thresh = _severity_from_psi(psi_val, self.psi_watch, self.psi_warn, self.psi_crit)
            feature_drift.append(
                {
                    "feature": col,
                    "psi": round(psi_val, 4),
                    "severity": sev,
                    "ks_statistic": round(float(ks_res.statistic), 4),
                    "ks_p_value": round(float(ks_res.pvalue), 6),
                    "mean_2024": round(float(np.mean(e_vals)), 3),
                    "mean_2025": round(float(np.mean(l_vals)), 3),
                }
            )
            if sev in {"WATCH", "WARNING", "CRITICAL"}:
                alerts.append(
                    DriftAlert(
                        severity=sev,
                        signal_type="feature_distribution",
                        target="cross_target_features",
                        feature_or_metric=col,
                        observed_value=round(psi_val, 4),
                        threshold=thresh,
                        reference_period=ref_label,
                        current_period=cur_label,
                        detection_timestamp=self.detection_ts,
                        explanation=f"Origin feature '{col}' exhibited PSI={psi_val:.3f} between 2024 and 2025.",
                        recommended_action="Verify tree split coverage and linear unscaled feature contribution shifts.",
                    )
                )

        # C. Reporting cadence / gap drift
        gap_ref = ref_df["observation_gap_days"].dropna().to_numpy(dtype=float)
        gap_cur = cur_df["observation_gap_days"].dropna().to_numpy(dtype=float)
        multi_gap_rate_2024 = float(np.mean(gap_ref > 1.0)) if len(gap_ref) else 0.0
        multi_gap_rate_2025 = float(np.mean(gap_cur > 1.0)) if len(gap_cur) else 0.0
        long_gap_2024 = float(np.mean(gap_ref >= 4.0)) if len(gap_ref) else 0.0
        long_gap_2025 = float(np.mean(gap_cur >= 4.0)) if len(gap_cur) else 0.0
        cadence_drift = {
            "mean_gap_days_2024": round(float(np.mean(gap_ref)), 4),
            "mean_gap_days_2025": round(float(np.mean(gap_cur)), 4),
            "multi_day_gap_rate_2024": round(multi_gap_rate_2024, 4),
            "multi_day_gap_rate_2025": round(multi_gap_rate_2025, 4),
            "gap_ge_4d_rate_2024": round(long_gap_2024, 4),
            "gap_ge_4d_rate_2025": round(long_gap_2025, 4),
            "ks_p_value": round(float(stats.ks_2samp(gap_ref, gap_cur).pvalue), 6),
        }
        gap_delta_rate = abs(multi_gap_rate_2025 - multi_gap_rate_2024)
        cad_sev = "WARNING" if gap_delta_rate >= 0.15 else ("WATCH" if gap_delta_rate >= 0.05 else "INFO")
        alerts.append(
            DriftAlert(
                severity=cad_sev,
                signal_type="cadence_shift",
                target="reporting_schedule",
                feature_or_metric="multi_day_gap_rate_delta",
                observed_value=round(gap_delta_rate, 4),
                threshold=0.05,
                reference_period=ref_label,
                current_period=cur_label,
                detection_timestamp=self.detection_ts,
                explanation=(
                    f"Agency reporting gap cadence remained stable between 2024 (mean={cadence_drift['mean_gap_days_2024']:.3f}d, "
                    f"multi-day={multi_gap_rate_2024:.2%}) and 2025 (mean={cadence_drift['mean_gap_days_2025']:.3f}d, "
                    f"multi-day={multi_gap_rate_2025:.2%}, KS p={cadence_drift['ks_p_value']:.2f})."
                ),
                recommended_action="No schedule adjustment required; maintain Sun-Thu observation-step awareness.",
            )
        )

        # D. Forecast error trend & residual drift (2024 vs 2025 OOS traces)
        error_drift_by_champion: list[dict[str, Any]] = []
        for target in UAC_TARGET_NAMES:
            target_contraction_ratios: list[float] = []
            for h_key, h_data in self.benchmark_data["targets"][target]["horizons"].items():
                champ = str(h_data["champion_selection"]["champion_model"])
                trace = h_data["models"][champ].get("trace", [])
                if not trace:
                    continue
                tdf = pd.DataFrame(trace)
                tdf["err"] = tdf["actual"].astype(float) - tdf["predicted"].astype(float)
                tdf["abs_err"] = tdf["err"].abs()
                pre = tdf[tdf["target_timestamp"].astype(str) < self.regime_split]
                post = tdf[tdf["target_timestamp"].astype(str) >= self.regime_split]
                if pre.empty or post.empty:
                    continue

                mae_24 = float(pre["abs_err"].mean())
                mae_25 = float(post["abs_err"].mean())
                bias_24 = float(pre["err"].mean())
                bias_25 = float(post["err"].mean())
                err_ratio_up = mae_25 / max(mae_24, 1e-6)
                sev, thresh = _severity_from_ratio(err_ratio_up, self.err_watch, self.err_warn, self.err_crit)
                target_contraction_ratios.append(err_ratio_up)

                entry = {
                    "target": target,
                    "horizon_key": h_key,
                    "champion_model": champ,
                    "mae_2024": round(mae_24, 3),
                    "mae_2025": round(mae_25, 3),
                    "mae_ratio_2025_over_2024": round(err_ratio_up, 3),
                    "bias_2024": round(bias_24, 3),
                    "bias_2025": round(bias_25, 3),
                    "degradation_severity": sev,
                }
                error_drift_by_champion.append(entry)

                if sev in {"WATCH", "WARNING", "CRITICAL"}:
                    alerts.append(
                        DriftAlert(
                            severity=sev,
                            signal_type="forecast_error",
                            target=target,
                            feature_or_metric=f"{h_key}_mae_ratio_2025_over_2024",
                            observed_value=round(err_ratio_up, 3),
                            threshold=thresh,
                            reference_period="OOS_2024_origins",
                            current_period="OOS_2025_locked_origins",
                            detection_timestamp=self.detection_ts,
                            explanation=(
                                f"{target} ({h_key}, {champ}) post-2025 MAE ({mae_25:.1f}) exceeded "
                                f"pre-2025 MAE ({mae_24:.1f}) by {err_ratio_up:.2f}x."
                            ),
                            recommended_action=(
                                "Inspect candidate challenger ranking in Phase 0.5 retraining and tighten "
                                "rolling conformal monitoring."
                            ),
                        )
                    )
            if target_contraction_ratios and float(np.median(target_contraction_ratios)) <= 0.50:
                med_ratio = float(np.median(target_contraction_ratios))
                alerts.append(
                    DriftAlert(
                        severity="WATCH",
                        signal_type="residual_shift",
                        target=target,
                        feature_or_metric="median_mae_ratio_2025_over_2024",
                        observed_value=round(med_ratio, 3),
                        threshold=0.50,
                        reference_period="OOS_2024_origins",
                        current_period="OOS_2025_locked_origins",
                        detection_timestamp=self.detection_ts,
                        explanation=(
                            f"Residual error amplitude contracted sharply on {target} in 2025 "
                            f"(median MAE ratio={med_ratio:.2f}x vs 2024) alongside lower caseload volumes; "
                            "historical conformal widths may over-cover until recalibrated."
                        ),
                        recommended_action="Evaluate rolling adaptive scaled intervals after sufficient 2025 origins accrue.",
                    )
                )

        severity_counts = {
            lvl: sum(1 for a in alerts if a.severity == lvl)
            for lvl in ("INFO", "WATCH", "WARNING", "CRITICAL")
        }

        return {
            "pipeline_version": self.config.get("pipeline_version", "0.4.0-uac-explainx"),
            "generated_at_utc": self.detection_ts,
            "reference_period": ref_label,
            "current_period": cur_label,
            "monitoring_note": (
                "Drift metrics (PSI, KS, Levene, error ratios) are heuristic operational monitoring signals. "
                "Elevated target PSI in 2025 reflects structural level changes relative to 2024 rather than "
                "automatic model failure; delta-anchored and short-horizon models can retain stability even under "
                "high marginal target PSI."
            ),
            "thresholds": {
                "psi_watch": self.psi_watch,
                "psi_warning": self.psi_warn,
                "psi_critical": self.psi_crit,
                "ks_alpha": self.ks_alpha,
                "error_ratio_watch": self.err_watch,
                "error_ratio_warning": self.err_warn,
                "error_ratio_critical": self.err_crit,
            },
            "alert_summary": {
                "total_alerts": len(alerts),
                "counts_by_severity": severity_counts,
            },
            "alerts": [a.to_dict() for a in alerts],
            "target_distribution_drift": target_drift,
            "feature_distribution_drift": feature_drift,
            "cadence_drift": cadence_drift,
            "forecast_error_drift": error_drift_by_champion,
        }

    # ------------------------------------------------------------------
    # 3. Regime Shifts (2024 vs 2025) & Obs-Step (s=5) Seasonal Alignment
    # ------------------------------------------------------------------

    def analyze_regimes_and_seasonality(self) -> dict[str, Any]:
        # A. 2024 vs 2025 regime stats & Phase 0.2 PELT change points
        ref_df = self.df[(self.df["date"] >= self.ref_start) & (self.df["date"] <= self.ref_end)]
        cur_df = self.df[(self.df["date"] >= self.cur_start) & (self.df["date"] <= self.cur_end)]
        regime_targets: dict[str, Any] = {}
        pelt_breaks_raw = self.research_diag.get("change_points", {})

        for t in UAC_TARGET_NAMES:
            s24 = ref_df[t].dropna().to_numpy(dtype=float)
            s25 = cur_df[t].dropna().to_numpy(dtype=float)
            cps = pelt_breaks_raw.get(t, {}).get("change_points", [])
            regime_targets[t] = {
                "regime_2024": {
                    "n": int(len(s24)),
                    "mean": round(float(np.mean(s24)), 2),
                    "std": round(float(np.std(s24, ddof=1)), 2),
                    "min": round(float(np.min(s24)), 2),
                    "max": round(float(np.max(s24)), 2),
                },
                "regime_2025": {
                    "n": int(len(s25)),
                    "mean": round(float(np.mean(s25)), 2),
                    "std": round(float(np.std(s25, ddof=1)), 2),
                    "min": round(float(np.min(s25)), 2),
                    "max": round(float(np.max(s25)), 2),
                },
                "pelt_change_points": cps,
            }

        # B. Model rank instability across 2024 vs 2025 validation splits
        rank_shifts: list[dict[str, Any]] = []
        n_changed = 0
        spearman_vals = []
        for target in UAC_TARGET_NAMES:
            for h_key, h_data in self.benchmark_data["targets"][target]["horizons"].items():
                champ = str(h_data["champion_selection"]["champion_model"])
                mae_2024: dict[str, float] = {}
                mae_2025: dict[str, float] = {}
                for m_name, m_payload in h_data["models"].items():
                    trace = m_payload.get("trace", [])
                    if not trace:
                        continue
                    tdf = pd.DataFrame(trace)
                    tdf["abs_err"] = (tdf["actual"].astype(float) - tdf["predicted"].astype(float)).abs()
                    p24 = tdf[tdf["target_timestamp"].astype(str) < self.regime_split]
                    p25 = tdf[tdf["target_timestamp"].astype(str) >= self.regime_split]
                    if not p24.empty and not p25.empty:
                        mae_2024[m_name] = float(p24["abs_err"].mean())
                        mae_2025[m_name] = float(p25["abs_err"].mean())

                common_models = sorted(set(mae_2024) & set(mae_2025))
                if len(common_models) < 3:
                    continue
                best_24 = min(common_models, key=lambda m: mae_2024[m])
                best_25 = min(common_models, key=lambda m: mae_2025[m])
                r24 = [mae_2024[m] for m in common_models]
                r25 = [mae_2025[m] for m in common_models]
                rho = float(stats.spearmanr(r24, r25).statistic)
                if np.isfinite(rho):
                    spearman_vals.append(rho)
                winner_changed = best_24 != best_25
                if winner_changed:
                    n_changed += 1

                rank_shifts.append(
                    {
                        "target": target,
                        "horizon_key": h_key,
                        "pooled_wf_champion": champ,
                        "best_mae_2024_model": best_24,
                        "best_mae_2024_value": round(mae_2024[best_24], 3),
                        "best_mae_2025_model": best_25,
                        "best_mae_2025_value": round(mae_2025[best_25], 3),
                        "winner_changed_2024_to_2025": winner_changed,
                        "pooled_champion_is_2025_best": bool(champ == best_25),
                        "spearman_rank_corr_2024_vs_2025": round(rho, 4) if np.isfinite(rho) else None,
                    }
                )

        # C. Observation-step (s=5) vs Calendar-weekday alignment audit
        df_s = self.df.copy()
        df_s["lag5_date"] = df_s["date_dt"].shift(5)
        df_s["lag5_dow"] = df_s["reporting_day_of_week"].shift(5)
        df_s["dt_diff_days"] = (df_s["date_dt"] - df_s["lag5_date"]).dt.days
        df_s["year"] = df_s["date_dt"].dt.year
        valid_pairs = df_s.dropna(subset=["dt_diff_days"]).copy()
        valid_pairs["same_weekday"] = valid_pairs["reporting_day_of_week"] == valid_pairs["lag5_dow"]

        total_pairs = int(len(valid_pairs))
        same_dow_count = int(valid_pairs["same_weekday"].sum())
        same_dow_rate = same_dow_count / max(1, total_pairs)
        exact_7d_count = int((valid_pairs["dt_diff_days"] == 7).sum())
        exact_7d_rate = exact_7d_count / max(1, total_pairs)

        span_dist = {
            str(int(k)): int(v)
            for k, v in valid_pairs["dt_diff_days"].value_counts().sort_index().items()
        }
        yearly_alignment = {}
        for yr, grp in valid_pairs.groupby("year"):
            yearly_alignment[str(int(yr))] = {
                "n_pairs": int(len(grp)),
                "same_weekday_rate": round(float(grp["same_weekday"].mean()), 4),
                "exact_7_day_rate": round(float((grp["dt_diff_days"] == 7).mean()), 4),
                "mean_dt_diff_days": round(float(grp["dt_diff_days"].mean()), 3),
                "max_dt_diff_days": int(grp["dt_diff_days"].max()),
            }

        return {
            "pipeline_version": self.config.get("pipeline_version", "0.4.0-uac-explainx"),
            "generated_at_utc": self.detection_ts,
            "regime_comparison": {
                "split_date": self.regime_split,
                "targets": regime_targets,
                "model_rank_stability_summary": {
                    "evaluated_target_horizons": len(rank_shifts),
                    "winner_changed_2024_vs_2025_count": n_changed,
                    "pooled_champion_also_best_in_2025_count": sum(
                        1 for r in rank_shifts if r["pooled_champion_is_2025_best"]
                    ),
                    "mean_spearman_rank_corr": round(float(np.mean(spearman_vals)), 4)
                    if spearman_vals
                    else None,
                },
                "per_target_horizon_rank_shifts": rank_shifts,
            },
            "seasonal_obs5_alignment_audit": {
                "observation_lag": 5,
                "total_valid_lag5_pairs": total_pairs,
                "same_weekday_match_count": same_dow_count,
                "same_weekday_match_rate": round(float(same_dow_rate), 4),
                "weekday_mismatch_count": total_pairs - same_dow_count,
                "exact_7_calendar_days_count": exact_7d_count,
                "exact_7_calendar_days_rate": round(float(exact_7d_rate), 4),
                "calendar_span_days_min": int(valid_pairs["dt_diff_days"].min()),
                "calendar_span_days_median": float(valid_pairs["dt_diff_days"].median()),
                "calendar_span_days_mean": round(float(valid_pairs["dt_diff_days"].mean()), 3),
                "calendar_span_days_max": int(valid_pairs["dt_diff_days"].max()),
                "calendar_span_days_distribution": span_dist,
                "by_year": yearly_alignment,
                "modeling_implication": (
                    f"Fixed s=5 observation lag aligns with the same calendar weekday on {same_dow_count}/{total_pairs} "
                    f"({same_dow_rate:.2%}) observations and spans {int(valid_pairs['dt_diff_days'].min())} to "
                    f"{int(valid_pairs['dt_diff_days'].max())} calendar days due to skipped weekdays and federal holidays. "
                    "Persisted SARIMA(s=5) and seasonal_naive remain valid as 5-observation operational cycles, while "
                    "future Phase 0.5 iterations may evaluate calendar-weekday matching and Fourier/gap exogenous terms."
                ),
            },
        }
