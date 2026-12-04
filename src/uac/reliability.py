"""
Forecast Reliability & Prediction Interval Audit Engine (Phase 0.4).

Provides:
1. Composite operational `reliability_indicator` (0-100) per target and horizon using
   explicitly weighted dimensions (accuracy efficiency, stability/consistency, bias control,
   interval calibration, and freshness/readiness). Explicitly NEVER labeled as a probability
   of correctness.
2. Small-sample conformal interval audit with Binomial Wilson 95% CIs on empirical coverage,
   separation of raw calibrated bounds vs non-negative presentation clamping (applied ONLY
   to the four physical non-negative count targets and strictly disabled on signed
   `transfer_discharge_imbalance_proxy`), and out-of-sample comparison against rolling
   volatility-scaled adaptive conformal intervals.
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

from src.uac.calibration import evaluate_rolling_conformal_intervals, winkler_interval_score
from src.uac.domain import UAC_TARGET_NAMES

NON_NEGATIVE_COUNT_TARGETS = frozenset(
    {
        "hhs_care_population",
        "hhs_discharges",
        "cbp_custody_population",
        "cbp_transfers",
    }
)
SIGNED_PROXY_TARGET = "transfer_discharge_imbalance_proxy"

DEFAULT_WEIGHTS = {
    "accuracy_efficiency": 0.30,
    "stability_consistency": 0.25,
    "bias_control": 0.15,
    "interval_calibration": 0.15,
    "freshness_and_readiness": 0.15,
}


def wilson_binomial_ci(successes: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """Exact Wilson score confidence interval for small-sample empirical coverage rates."""
    if total <= 0:
        return (0.0, 1.0)
    p_hat = successes / total
    denom = 1.0 + (z * z) / total
    center = (p_hat + (z * z) / (2.0 * total)) / denom
    half = (z * math.sqrt((p_hat * (1.0 - p_hat) + (z * z) / (4.0 * total)) / total)) / denom
    return (round(max(0.0, center - half), 4), round(min(1.0, center + half), 4))


def evaluate_adaptive_scaled_conformal_intervals(
    actual: np.ndarray,
    predicted: np.ndarray,
    nominal_coverage: float = 0.80,
    min_calib: int = 6,
    local_window: int = 4,
) -> dict[str, Any]:
    """
    Causal rolling volatility-scaled conformal comparison against fixed rolling split-conformal.

    At origin i >= min_calib, uses ONLY prior residuals |actual[:i] - predicted[:i]|:
    computes normalized residuals r_j = abs_err_j / local_scale_j where local_scale_j is the
    trailing `local_window` mean absolute error (strictly prior to j), then multiplies the
    split-conformal quantile of normalized residuals by the current causal local_scale_i.
    """
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    abs_err = np.abs(actual - predicted)
    alpha = 1.0 - nominal_coverage

    eval_actual: list[float] = []
    eval_pred: list[float] = []
    lowers: list[float] = []
    uppers: list[float] = []

    for i in range(min_calib, len(actual)):
        hist_err = abs_err[:i]
        eps = max(float(np.mean(hist_err)) * 0.1, 1e-6)
        local_scales = []
        for j in range(i):
            if j == 0:
                scale_j = float(np.mean(hist_err)) + eps
            else:
                start_j = max(0, j - local_window)
                scale_j = float(np.mean(abs_err[start_j:j])) + eps
            local_scales.append(scale_j)

        norm_scores = hist_err / np.asarray(local_scales, dtype=float)
        n = len(norm_scores)
        q_level = min(1.0, float(np.ceil((n + 1) * (1.0 - alpha)) / n))
        q_norm = float(
            np.quantile(norm_scores, q_level, method="higher" if q_level < 1.0 else "linear")
        )
        current_scale = float(np.mean(abs_err[max(0, i - local_window) : i])) + eps
        # Guard extreme small-sample inflation/shrinkage relative to unweighted mean scale
        mean_hist = float(np.mean(hist_err)) + eps
        scale_ratio = min(2.0, max(0.5, current_scale / mean_hist))
        radius = q_norm * mean_hist * scale_ratio

        eval_actual.append(float(actual[i]))
        eval_pred.append(float(predicted[i]))
        lowers.append(float(predicted[i] - radius))
        uppers.append(float(predicted[i] + radius))

    if len(eval_actual) < 3:
        return {
            "method": "rolling_adaptive_scaled_conformal",
            "nominal_coverage": nominal_coverage,
            "empirical_coverage": 0.0,
            "coverage_gap": -nominal_coverage,
            "average_width": 0.0,
            "interval_score": None,
            "evaluated_sample_size": len(eval_actual),
            "reliable": False,
            "caveat": "Insufficient out-of-sample points for adaptive conformal comparison.",
        }

    y_arr = np.asarray(eval_actual)
    l_arr = np.asarray(lowers)
    u_arr = np.asarray(uppers)
    cov_arr = (y_arr >= l_arr) & (y_arr <= u_arr)
    emp_cov = float(np.mean(cov_arr))
    return {
        "method": "rolling_adaptive_scaled_conformal",
        "nominal_coverage": nominal_coverage,
        "empirical_coverage": round(emp_cov, 4),
        "coverage_gap": round(emp_cov - nominal_coverage, 4),
        "average_width": round(float(np.mean(u_arr - l_arr)), 4),
        "interval_score": round(winkler_interval_score(y_arr, l_arr, u_arr, alpha), 4),
        "evaluated_sample_size": int(len(y_arr)),
        "wilson_95_ci_coverage": list(wilson_binomial_ci(int(np.sum(cov_arr)), int(len(y_arr)))),
        "reliable": bool(len(y_arr) >= 15 and abs(emp_cov - nominal_coverage) <= 0.15),
        "caveat": (
            "Causal trailing-volatility scaled conformal interval evaluated on identical OOS "
            "indices for comparative benchmarking only; persisted Phase 0.3 intervals remain unchanged."
        ),
    }


def _score_band(score: float) -> str:
    if score >= 80.0:
        return "HIGH"
    if score >= 60.0:
        return "MODERATE"
    if score >= 40.0:
        return "ELEVATED_CAUTION"
    return "LOW"


def _confidence_band(score: float, small_sample_cal: bool) -> str:
    if small_sample_cal and score >= 75.0:
        return "MODERATE_HIGH_WITH_SMALL_SAMPLE_CAVEAT"
    if score >= 78.0:
        return "HIGH"
    if score >= 58.0:
        return "MODERATE"
    return "LOW"


@dataclass
class ReliabilityRecord:
    target: str
    horizon_key: str
    horizon_type: str
    horizon_value: int
    champion_model: str
    model_category: str
    reliability_indicator: float
    indicator_label: str
    reliability_band: str
    confidence_band: str
    component_scores: dict[str, float]
    weights: dict[str, float]
    key_metrics: dict[str, Any]
    interval_summary_80: dict[str, Any]
    interval_summary_95: dict[str, Any]
    small_sample_calibration_warning: bool
    caveats: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class UACReliabilityAnalyzer:
    """Computes composite reliability indicators and prediction interval audits across 35 champions."""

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
        self.registry_dir = self.project_root / paths.get(
            "model_registry_dir", "data/uac_model_registry"
        )

        rel_cfg = self.config.get("reliability", {})
        self.weights = dict(rel_cfg.get("weights", DEFAULT_WEIGHTS))
        self.small_sample_threshold = int(rel_cfg.get("small_sample_calibration_threshold", 15))
        self.regime_split_date = str(rel_cfg.get("regime_split_date", "2025-01-01"))

        with self.benchmark_path.open("r", encoding="utf-8") as fh:
            self.benchmark_data = json.load(fh)

        self.processed_df = pd.read_csv(self.processed_path)
        self.processed_df["date_dt"] = pd.to_datetime(self.processed_df["date"])

    def _target_scale_stats(self, target: str) -> dict[str, float]:
        s = self.processed_df[target].dropna().astype(float)
        q75, q25 = np.percentile(s, [75, 25])
        return {
            "std": float(s.std(ddof=1)),
            "iqr": max(float(q75 - q25), 1e-6),
            "mean": float(s.mean()),
            "min": float(s.min()),
            "max": float(s.max()),
        }

    def _manifest_for(self, target: str, horizon_key: str) -> dict[str, Any] | None:
        mpath = self.registry_dir / f"champion_{target}__{horizon_key}.json"
        if not mpath.exists():
            return None
        with mpath.open("r", encoding="utf-8") as fh:
            return json.load(fh)

    def _build_interval_audit_for_trace(
        self,
        target: str,
        horizon_key: str,
        model_payload: dict[str, Any],
        nominal: float,
    ) -> dict[str, Any]:
        cal_key = "calibration_80" if abs(nominal - 0.80) < 0.05 else "calibration_95"
        radius_key = "conformal_radius_80" if abs(nominal - 0.80) < 0.05 else "conformal_radius_95"
        stored_cal = model_payload.get(cal_key, {})
        stored_radius = model_payload.get(radius_key)
        trace = model_payload.get("trace", [])

        actual = np.asarray([float(row["actual"]) for row in trace], dtype=float)
        predicted = np.asarray([float(row["predicted"]) for row in trace], dtype=float)
        timestamps = [str(row["target_timestamp"]) for row in trace]

        lowers, uppers, eval_metrics = evaluate_rolling_conformal_intervals(
            actual, predicted, nominal_coverage=nominal, min_calib=6
        )
        n_eval = int(eval_metrics.evaluated_sample_size)
        n_cov = int(round(eval_metrics.empirical_coverage * n_eval)) if n_eval > 0 else 0
        wilson_lo, wilson_hi = wilson_binomial_ci(n_cov, n_eval)

        # Latest future calibrated bounds from stored Phase 0.3 conformal radius
        latest_pred = float(predicted[-1]) if len(predicted) > 0 else 0.0
        radius_val = float(stored_radius) if stored_radius is not None else float(
            np.mean((uppers - lowers) / 2.0) if len(lowers) > 0 else 0.0
        )
        raw_latest_lower = round(latest_pred - radius_val, 4)
        raw_latest_upper = round(latest_pred + radius_val, 4)

        is_non_neg_target = target in NON_NEGATIVE_COUNT_TARGETS
        if is_non_neg_target:
            clipped_oos = int(np.sum(lowers < 0.0)) if len(lowers) > 0 else 0
            constrained_presentation = {
                "applied": True,
                "lower_bound_non_negative": round(max(0.0, raw_latest_lower), 4),
                "upper_bound": raw_latest_upper,
                "oos_intervals_with_negative_raw_lower": clipped_oos,
                "note": (
                    "Physical non-negative count target: presentation layer may clamp negative lower "
                    "bounds to 0.0, while raw calibrated conformal bounds are preserved untouched for audit."
                ),
            }
        else:
            constrained_presentation = {
                "applied": False,
                "lower_bound_non_negative": None,
                "upper_bound": None,
                "oos_intervals_with_negative_raw_lower": int(np.sum(lowers < 0.0)) if len(lowers) > 0 else 0,
                "reason": (
                    f"{SIGNED_PROXY_TARGET} is a signed transfer-minus-discharge net flow proxy where "
                    "negative values are valid; non-negative lower-bound clamping MUST NOT be applied."
                ),
            }

        adaptive_cmp = evaluate_adaptive_scaled_conformal_intervals(
            actual, predicted, nominal_coverage=nominal, min_calib=6, local_window=4
        )

        # Compare adaptive vs rolling conformal Winkler score
        rc_score = float(eval_metrics.interval_score) if np.isfinite(eval_metrics.interval_score) else None
        ad_score = adaptive_cmp.get("interval_score")
        adaptive_beats_winkler = (
            rc_score is not None and ad_score is not None and float(ad_score) < float(rc_score)
        )
        small_sample = n_eval < self.small_sample_threshold

        # Per-origin trace for visualization (last n_eval points)
        eval_rows = []
        if len(lowers) > 0:
            offset = len(trace) - len(lowers)
            for idx in range(len(lowers)):
                t_row = trace[offset + idx]
                raw_l = float(lowers[idx])
                raw_u = float(uppers[idx])
                row_dict = {
                    "target_timestamp": str(t_row["target_timestamp"]),
                    "actual": float(t_row["actual"]),
                    "predicted": float(t_row["predicted"]),
                    "raw_lower": round(raw_l, 4),
                    "raw_upper": round(raw_u, 4),
                    "covered_raw": bool(raw_l <= float(t_row["actual"]) <= raw_u),
                }
                if is_non_neg_target:
                    row_dict["constrained_lower_non_negative"] = round(max(0.0, raw_l), 4)
                eval_rows.append(row_dict)

        return {
            "target": target,
            "horizon_key": horizon_key,
            "nominal_coverage": nominal,
            "rolling_oos_conformal": {
                **(stored_cal.get("rolling_oos_conformal") or eval_metrics.to_dict()),
                "conformal_radius": round(radius_val, 4),
                "wilson_95_ci_coverage": [wilson_lo, wilson_hi],
                "small_sample_warning": small_sample,
                "small_sample_note": (
                    f"Only {n_eval} out-of-sample evaluation origins (< {self.small_sample_threshold}); "
                    f"observed empirical coverage {eval_metrics.empirical_coverage:.1%} carries a "
                    f"95% Wilson CI of [{wilson_lo:.1%}, {wilson_hi:.1%}] and does not guarantee exact "
                    f"future {nominal:.0%} or 100% coverage."
                    if small_sample
                    else "Adequate evaluation sample size."
                ),
            },
            "raw_latest_calibrated_bounds": {
                "origin_target_timestamp": timestamps[-1] if timestamps else None,
                "point_forecast": round(latest_pred, 4),
                "raw_lower": raw_latest_lower,
                "raw_upper": raw_latest_upper,
                "radius": round(radius_val, 4),
            },
            "constrained_presentation": constrained_presentation,
            "rolling_empirical_quantile": stored_cal.get("rolling_empirical_quantile"),
            "statistical_native_parametric": stored_cal.get("statistical_native_parametric"),
            "adaptive_scaled_conformal_comparison": {
                **adaptive_cmp,
                "improves_winkler_over_rolling_conformal": adaptive_beats_winkler,
                "recommendation": (
                    "With small out-of-sample evaluation sample sizes (n="
                    f"{n_eval}), retain persisted rolling_oos_conformal for reproducibility in Phase 0.3 "
                    "and consider adaptive volatility scaling only once post-deployment rolling history exceeds 20 origins."
                ),
            },
            "evaluated_trace": eval_rows,
        }

    def analyze_target_horizon(self, target: str, horizon_key: str) -> ReliabilityRecord:
        if target not in UAC_TARGET_NAMES:
            raise ValueError(f"Unknown UAC target '{target}'.")
        t_data = self.benchmark_data["targets"][target]
        if horizon_key not in t_data["horizons"]:
            raise ValueError(f"Unknown horizon '{horizon_key}' for target '{target}'.")

        h_data = t_data["horizons"][horizon_key]
        h_type = str(h_data["horizon_type"])
        h_val = int(h_data["horizon_value"])
        champ_sel = h_data["champion_selection"]
        champ_name = str(champ_sel["champion_model"])
        models = h_data["models"]
        champ_payload = models[champ_name]
        full_m = champ_payload["full_metrics"]
        locked_m = champ_payload.get("locked_test_metrics") or {}
        trace = champ_payload.get("trace", [])

        scale = self._target_scale_stats(target)
        norm_mae = float(full_m["mae"]) / scale["std"] if scale["std"] > 0 else 1.0

        # Baseline MAE (best of last_value and seasonal_naive)
        baseline_maes = [
            float(models[b]["full_metrics"]["mae"])
            for b in ("last_value", "seasonal_naive", "moving_average")
            if b in models and models[b].get("full_metrics")
        ]
        best_base_mae = min(baseline_maes) if baseline_maes else float(full_m["mae"])
        skill_ratio = best_base_mae / max(float(full_m["mae"]), 1e-6)
        # Map skill ratio >= 1.0 favorably, bounded [0, 100], combined with normalized MAE penalty
        skill_component = min(100.0, max(0.0, 65.0 + 35.0 * math.tanh(skill_ratio - 1.0)))
        norm_err_component = max(0.0, min(100.0, 100.0 * math.exp(-0.9 * norm_mae)))
        accuracy_score = round(0.55 * skill_component + 0.45 * norm_err_component, 2)

        # Stability & consistency (2024 vs 2025 error drift, fold success, prediction CV)
        trace_df = pd.DataFrame(trace)
        if not trace_df.empty:
            trace_df["abs_err"] = (trace_df["actual"] - trace_df["predicted"]).abs()
            pre_mask = trace_df["target_timestamp"] < self.regime_split_date
            post_mask = trace_df["target_timestamp"] >= self.regime_split_date
            pre_mae = float(trace_df.loc[pre_mask, "abs_err"].mean()) if pre_mask.any() else float(full_m["mae"])
            post_mae = float(trace_df.loc[post_mask, "abs_err"].mean()) if post_mask.any() else float(full_m["mae"])
            ratio_24_25 = max(pre_mae, post_mae) / max(min(pre_mae, post_mae), 1e-6)
        else:
            pre_mae = post_mae = float(full_m["mae"])
            ratio_24_25 = 1.0

        fold_succ = float(champ_payload.get("n_folds_succeeded", 0)) / max(
            1, int(champ_payload.get("n_folds_attempted", 1))
        )
        regime_stability_score = 100.0 * math.exp(-0.55 * max(0.0, ratio_24_25 - 1.0))
        stability_score = round(0.75 * regime_stability_score + 25.0 * fold_succ, 2)

        # Bias control
        bias_to_mae = abs(float(full_m["bias"])) / max(float(full_m["mae"]), 1e-6)
        bias_to_std = abs(float(full_m["bias"])) / max(scale["std"], 1e-6)
        bias_score = round(
            max(0.0, min(100.0, 100.0 * math.exp(-0.85 * bias_to_mae) * math.exp(-0.5 * bias_to_std))),
            2,
        )

        # Interval calibration audit
        audit_80 = self._build_interval_audit_for_trace(target, horizon_key, champ_payload, 0.80)
        audit_95 = self._build_interval_audit_for_trace(target, horizon_key, champ_payload, 0.95)
        rc80 = audit_80["rolling_oos_conformal"]
        rc95 = audit_95["rolling_oos_conformal"]
        gap80 = abs(float(rc80.get("coverage_gap", 0.5)))
        gap95 = abs(float(rc95.get("coverage_gap", 0.5)))
        n_eval_80 = int(rc80.get("evaluated_sample_size", 0))
        small_sample = n_eval_80 < self.small_sample_threshold
        raw_cal_score = 100.0 * max(0.0, 1.0 - 1.8 * ((gap80 + gap95) / 2.0))
        # Modest sample-size discount so tiny n=8/9 samples cannot score a false 100/100
        sample_factor = min(1.0, 0.72 + 0.28 * (n_eval_80 / max(1, self.small_sample_threshold)))
        interval_score = round(raw_cal_score * sample_factor, 2)

        # Freshness & readiness (persisted artifact, dataset match, champion selection status)
        manifest = self._manifest_for(target, horizon_key)
        artifact_ok = False
        if manifest is not None:
            art_rel = manifest.get("artifact_path")
            if art_rel and (self.project_root / art_rel).exists():
                artifact_ok = True
        status_ok = 1.0 if champ_sel.get("status") == "selected" else 0.5
        freshness_score = round((70.0 if artifact_ok else 15.0) + 30.0 * status_ok, 2)

        comp = {
            "accuracy_efficiency": accuracy_score,
            "stability_consistency": stability_score,
            "bias_control": bias_score,
            "interval_calibration": interval_score,
            "freshness_and_readiness": freshness_score,
        }
        w_total = sum(self.weights.values()) or 1.0
        composite = sum(self.weights[k] * comp[k] for k in comp) / w_total
        composite = round(float(max(0.0, min(100.0, composite))), 2)

        caveats: list[str] = [
            "reliability_indicator is a composite operational confidence index (0-100), NOT a probability of forecast correctness."
        ]
        if small_sample:
            caveats.append(
                f"Small conformal evaluation window (n={n_eval_80} < {self.small_sample_threshold}); "
                "empirical coverage has wide binomial uncertainty."
            )
        if ratio_24_25 >= 1.5:
            caveats.append(
                f"Substantial pre/post-2025 error amplitude shift detected (ratio={ratio_24_25:.2f}x)."
            )
        if target == SIGNED_PROXY_TARGET:
            caveats.append(
                "Target is transfer_discharge_imbalance_proxy (signed derived flow proxy; negative values valid)."
            )

        return ReliabilityRecord(
            target=target,
            horizon_key=horizon_key,
            horizon_type=h_type,
            horizon_value=h_val,
            champion_model=champ_name,
            model_category=str(champ_payload["category"]),
            reliability_indicator=composite,
            indicator_label="operational_reliability_indicator_0_to_100_not_probability",
            reliability_band=_score_band(composite),
            confidence_band=_confidence_band(composite, small_sample),
            component_scores=comp,
            weights=dict(self.weights),
            key_metrics={
                "full_mae": round(float(full_m["mae"]), 4),
                "full_rmse": round(float(full_m["rmse"]), 4),
                "full_smape": round(float(full_m["smape"]), 4),
                "full_bias": round(float(full_m["bias"]), 4),
                "normalized_mae_vs_target_std": round(norm_mae, 4),
                "baseline_skill_ratio": round(skill_ratio, 4),
                "locked_2025_mae": round(float(locked_m["mae"]), 4) if "mae" in locked_m else None,
                "pre_2025_mae": round(pre_mae, 4),
                "post_2025_mae": round(post_mae, 4),
                "pre_post_2025_mae_ratio": round(ratio_24_25, 4),
            },
            interval_summary_80=audit_80,
            interval_summary_95=audit_95,
            small_sample_calibration_warning=small_sample,
            caveats=caveats,
        )

    def run_all(self) -> dict[str, Any]:
        records: list[ReliabilityRecord] = []
        by_target: dict[str, list[dict[str, Any]]] = {t: [] for t in UAC_TARGET_NAMES}
        interval_audits: dict[str, dict[str, Any]] = {t: {} for t in UAC_TARGET_NAMES}

        for target in UAC_TARGET_NAMES:
            h_map = self.benchmark_data["targets"][target]["horizons"]
            for horizon_key in h_map:
                rec = self.analyze_target_horizon(target, horizon_key)
                records.append(rec)
                rec_dict = rec.to_dict()
                by_target[target].append(rec_dict)
                interval_audits[target][horizon_key] = {
                    "champion_model": rec.champion_model,
                    "coverage_80": rec.interval_summary_80,
                    "coverage_95": rec.interval_summary_95,
                }

        # Validate reliability_indicator empirically against locked 2025 normalized error
        scores = np.array([r.reliability_indicator for r in records], dtype=float)
        locked_norm_err = np.array(
            [
                (r.key_metrics["locked_2025_mae"] / max(self._target_scale_stats(r.target)["std"], 1e-6))
                if r.key_metrics["locked_2025_mae"] is not None
                else r.key_metrics["normalized_mae_vs_target_std"]
                for r in records
            ],
            dtype=float,
        )
        spearman_res = stats.spearmanr(scores, locked_norm_err)
        pearson_res = stats.pearsonr(scores, locked_norm_err)

        target_summary = {}
        for t in UAC_TARGET_NAMES:
            t_scores = [x["reliability_indicator"] for x in by_target[t]]
            target_summary[t] = {
                "mean_reliability_indicator": round(float(np.mean(t_scores)), 2),
                "min_reliability_indicator": round(float(np.min(t_scores)), 2),
                "max_reliability_indicator": round(float(np.max(t_scores)), 2),
                "horizons": by_target[t],
            }

        # Compare adaptive conformal across all 35 cases (80% & 95%)
        adaptive_80_wins = sum(
            1
            for r in records
            if r.interval_summary_80["adaptive_scaled_conformal_comparison"]["improves_winkler_over_rolling_conformal"]
        )
        adaptive_95_wins = sum(
            1
            for r in records
            if r.interval_summary_95["adaptive_scaled_conformal_comparison"]["improves_winkler_over_rolling_conformal"]
        )

        return {
            "pipeline_version": self.config.get("pipeline_version", "0.4.0-uac-explainx"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "indicator_definition": {
                "name": "reliability_indicator",
                "scale": "0 to 100",
                "is_probability_of_correctness": False,
                "weights": dict(self.weights),
                "bands": {"HIGH": ">=80", "MODERATE": "60-79.99", "ELEVATED_CAUTION": "40-59.99", "LOW": "<40"},
            },
            "empirical_validation": {
                "n_target_horizon_pairs": len(records),
                "spearman_corr_vs_locked_2025_norm_mae": round(float(spearman_res.statistic), 4),
                "spearman_p_value": round(float(spearman_res.pvalue), 6),
                "pearson_corr_vs_locked_2025_norm_mae": round(float(pearson_res.statistic), 4),
                "pearson_p_value": round(float(pearson_res.pvalue), 6),
                "interpretation": (
                    "Negative correlation indicates higher reliability_indicator pairs tend to have lower "
                    "locked 2025 normalized forecast error."
                ),
            },
            "interval_comparison_summary": {
                "total_champions": len(records),
                "small_sample_evaluation_threshold": self.small_sample_threshold,
                "champions_with_small_sample_warning": sum(
                    1 for r in records if r.small_sample_calibration_warning
                ),
                "adaptive_80_improves_winkler_count": adaptive_80_wins,
                "adaptive_95_improves_winkler_count": adaptive_95_wins,
                "signed_target_non_negative_excluded": SIGNED_PROXY_TARGET,
            },
            "targets": target_summary,
            "interval_audits": interval_audits,
        }
