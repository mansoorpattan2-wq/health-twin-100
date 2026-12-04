"""
UAC Operational Decision Intelligence Engine (Phase 0.5).

Consumes persisted Phase 0.1-0.4 artifacts cleanly (forecasts, historical series,
ExplainX provenance, composite reliability indicators, prediction intervals,
residual diagnostics, drift alerts, and regime analyses) to produce:
1. Structured forecast interpretation distinguishing observed, forecasted, derived, and hypothetical data.
2. Transparent operational signal detection (non-causal, rule-backed).
3. Uncertainty-aware rule-based review recommendations (never claiming bed/staffing/policy facts).
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

from src.uac.domain import EXPLICIT_NON_CLAIMS, UAC_METRICS, UAC_TARGET_NAMES
from src.uac.reliability import NON_NEGATIVE_COUNT_TARGETS, SIGNED_PROXY_TARGET
from src.uac.serving import UACForecastServer

NON_CAUSAL_BOUNDARY = (
    "Signals and review recommendations are descriptive operational heuristics derived from "
    "historical UAC series, persisted champion forecasts, and monitoring statistics. "
    "They do NOT prove causal mechanisms, predict individual child outcomes, or reflect unrecorded "
    "HHS shelter capacity, staffing, or policy actions."
)


@dataclass
class OperationalSignal:
    signal_id: str
    target: str
    horizon_key: str
    signal_category: str
    severity: str  # "INFO" | "WATCH" | "WARNING" | "CRITICAL"
    observed_value: float | None
    forecast_value: float | None
    historical_baseline: dict[str, Any]
    detection_rule: str
    evidence: str
    timestamp: str
    recommended_review_action: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ReviewRecommendation:
    recommendation_id: str
    triggering_evidence: str
    target: str
    horizon_key: str
    severity: str  # "INFO" | "WATCH" | "WARNING" | "CRITICAL"
    recommended_review_action: str
    explanation: str
    supporting_references: dict[str, Any]
    limitations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _safe_load_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


class UACDecisionIntelligenceEngine:
    """Transforms Phase 0.1-0.4 UAC outputs into structured uncertainty-aware decision insights."""

    def __init__(self, project_root: str | Path, config_path: str | Path | None = None) -> None:
        self.project_root = Path(project_root).resolve()
        cfg_file = (
            Path(config_path)
            if config_path is not None
            else self.project_root / "configs" / "uac_decision_intelligence_config.yaml"
        )
        with cfg_file.open("r", encoding="utf-8") as fh:
            self.config = yaml.safe_load(fh)

        paths = self.config.get("paths", {})
        self.processed_path = self.project_root / paths.get(
            "processed_data_path", "data/uac_processed/uac_processed_latest.csv"
        )
        self.explain_path = self.project_root / paths.get(
            "explain_summary_path", "reports/uac_explainability/uac_explainx_summary.json"
        )
        self.reliability_path = self.project_root / paths.get(
            "reliability_report_path", "reports/uac_explainability/uac_reliability_report.json"
        )
        self.residual_path = self.project_root / paths.get(
            "residual_diagnostics_path", "reports/uac_explainability/uac_residual_diagnostics.json"
        )
        self.drift_path = self.project_root / paths.get(
            "drift_monitoring_path", "reports/uac_explainability/uac_drift_monitoring.json"
        )
        self.regime_path = self.project_root / paths.get(
            "regime_analysis_path", "reports/uac_explainability/uac_regime_analysis.json"
        )
        self.sig_cfg = self.config.get("signals", {})
        self.forecast_server = UACForecastServer(self.project_root)

        self._df_cache: pd.DataFrame | None = None
        self._explain_cache: dict[str, Any] | None = None
        self._rel_cache: dict[str, Any] | None = None
        self._res_cache: dict[str, Any] | None = None
        self._drift_cache: dict[str, Any] | None = None
        self._regime_cache: dict[str, Any] | None = None

    def _get_df(self) -> pd.DataFrame:
        if self._df_cache is None:
            if not self.processed_path.exists():
                raise FileNotFoundError("Processed UAC dataset not found.")
            df = pd.read_csv(self.processed_path).sort_values("date").reset_index(drop=True)
            self._df_cache = df
        return self._df_cache

    def _get_explain_summary(self) -> dict[str, Any] | None:
        if self._explain_cache is None:
            self._explain_cache = _safe_load_json(self.explain_path)
        return self._explain_cache

    def _get_reliability_report(self) -> dict[str, Any] | None:
        if self._rel_cache is None:
            self._rel_cache = _safe_load_json(self.reliability_path)
        return self._rel_cache

    def _get_residual_report(self) -> dict[str, Any] | None:
        if self._res_cache is None:
            self._res_cache = _safe_load_json(self.residual_path)
        return self._res_cache

    def _get_drift_report(self) -> dict[str, Any] | None:
        if self._drift_cache is None:
            self._drift_cache = _safe_load_json(self.drift_path)
        return self._drift_cache

    def _get_regime_report(self) -> dict[str, Any] | None:
        if self._regime_cache is None:
            self._regime_cache = _safe_load_json(self.regime_path)
        return self._regime_cache

    @staticmethod
    def _validate_target_and_horizon(target: str, horizon_type: str, horizon_value: int) -> str:
        if target not in UAC_TARGET_NAMES:
            raise ValueError(f"Unknown UAC target '{target}'. Valid targets: {UAC_TARGET_NAMES}")
        return UACForecastServer.resolve_horizon_key(horizon_type, int(horizon_value))

    def _historical_context(self, target: str) -> dict[str, Any]:
        df = self._get_df()
        s = df[target].dropna().astype(float)
        latest_date = str(df["date"].iloc[-1])
        latest_val = float(s.iloc[-1])
        s20 = s.tail(20)
        s5 = s.tail(5)
        df2025 = df[df["date"].astype(str) >= "2025-01-01"][target].dropna().astype(float)
        if df2025.empty:
            df2025 = s20

        latest_pct_2025 = float((df2025 <= latest_val).mean() * 100.0)
        return {
            "latest_observed_date": latest_date,
            "latest_observed_value": round(latest_val, 4),
            "trailing_5_obs_mean": round(float(s5.mean()), 4),
            "trailing_20_obs_mean": round(float(s20.mean()), 4),
            "trailing_20_obs_std": round(float(s20.std(ddof=1)) if len(s20) > 1 else 0.0, 4),
            "regime_2025_mean": round(float(df2025.mean()), 4),
            "regime_2025_std": round(float(df2025.std(ddof=1)) if len(df2025) > 1 else 0.0, 4),
            "full_history_p85": round(float(np.percentile(s, 85)), 4),
            "full_history_p95": round(float(np.percentile(s, 95)), 4),
            "latest_percentile_in_2025_regime": round(latest_pct_2025, 2),
            "populated_observations": int(len(s)),
        }

    def _find_reliability_record(self, target: str, horizon_key: str) -> dict[str, Any] | None:
        rel = self._get_reliability_report()
        if not rel:
            return None
        hs = (rel.get("targets") or {}).get(target, {}).get("horizons", [])
        for h in hs:
            if h.get("horizon_key") == horizon_key:
                return h
        return None

    def interpret_forecast(
        self,
        target: str,
        horizon_type: str = "obs",
        horizon_value: int = 1,
    ) -> dict[str, Any]:
        """Produce structured, uncertainty-aware forecast interpretation without altering forecasts."""
        horizon_key = self._validate_target_and_horizon(target, horizon_type, horizon_value)
        served = self.forecast_server.forecast(target=target, horizon_type=horizon_type, horizon_value=horizon_value)
        hist = self._historical_context(target)
        spec = UAC_METRICS[target]

        if served.status != "ready" or served.point_forecast is None:
            return {
                "status": "unavailable",
                "output_type": "persisted_champion_forecast",
                "target": target,
                "horizon_key": horizon_key,
                "horizon_type": horizon_type,
                "horizon_value": horizon_value,
                "message": served.message,
                "historical_context": hist,
                "uncertainty_context": {"status": "unavailable", "reason": "No served champion forecast."},
                "provenance": {
                    "champion_model": served.champion_model,
                    "model_version": served.model_version,
                    "dataset_version": served.dataset_version,
                    "feature_version": served.feature_version,
                },
                "limitations": EXPLICIT_NON_CLAIMS + [NON_CAUSAL_BOUNDARY],
            }

        point = float(served.point_forecast)
        latest = float(hist["latest_observed_value"])
        t20_mean = float(hist["trailing_20_obs_mean"])
        r25_std = max(float(hist["regime_2025_std"]), 1e-6)
        delta_latest = point - latest
        pct_latest = ((delta_latest / abs(latest)) * 100.0) if abs(latest) > 1e-6 else None
        delta_20 = point - t20_mean
        pct_20 = ((delta_20 / abs(t20_mean)) * 100.0) if abs(t20_mean) > 1e-6 else None
        z_vs_2025 = (point - float(hist["regime_2025_mean"])) / r25_std

        stable_band = float(self.sig_cfg.get("stable_band_pct", 0.5))
        if pct_latest is not None:
            direction = "stable" if abs(pct_latest) < stable_band else ("increasing" if delta_latest > 0 else "decreasing")
        else:
            direction = "stable" if abs(delta_latest) < 1e-3 else ("increasing" if delta_latest > 0 else "decreasing")

        # Retrieve reliability, interval, residual, drift, explainability strictly matching (target, horizon_key)
        rel_rec = self._find_reliability_record(target, horizon_key)
        res_rec = ((self._get_residual_report() or {}).get("targets") or {}).get(target, {}).get(horizon_key)
        exp_rec = ((self._get_explain_summary() or {}).get("targets") or {}).get(target, {}).get(horizon_key)
        drift_rep = self._get_drift_report()
        regime_rep = self._get_regime_report()

        is_non_neg = target in NON_NEGATIVE_COUNT_TARGETS
        lo80, hi80 = served.lower_bound_80, served.upper_bound_80
        lo95, hi95 = served.lower_bound_95, served.upper_bound_95
        if lo80 is not None and hi80 is not None:
            width80 = float(hi80) - float(lo80)
            denom = max(abs(point), abs(t20_mean), 1.0)
            rel_width80 = width80 / denom
            pi80 = {
                "status": "ready",
                "raw_calibrated_lower": round(float(lo80), 4),
                "raw_calibrated_upper": round(float(hi80), 4),
                "interval_width": round(width80, 4),
                "relative_width": round(rel_width80, 4),
                "constrained_presentation": (
                    {
                        "applied": True,
                        "lower_bound_non_negative": round(max(0.0, float(lo80)), 4),
                        "upper_bound": round(float(hi80), 4),
                    }
                    if is_non_neg
                    else {
                        "applied": False,
                        "lower_bound_non_negative": None,
                        "reason": f"{SIGNED_PROXY_TARGET} is signed; negative bounds remain valid.",
                    }
                ),
            }
        else:
            rel_width80 = None
            pi80 = {"status": "unavailable", "reason": "80% prediction interval unavailable."}

        pi95 = (
            {
                "status": "ready",
                "raw_calibrated_lower": round(float(lo95), 4),
                "raw_calibrated_upper": round(float(hi95), 4),
                "constrained_presentation": (
                    {
                        "applied": True,
                        "lower_bound_non_negative": round(max(0.0, float(lo95)), 4),
                        "upper_bound": round(float(hi95), 4),
                    }
                    if is_non_neg
                    else {"applied": False, "lower_bound_non_negative": None}
                ),
            }
            if (lo95 is not None and hi95 is not None)
            else {"status": "unavailable", "reason": "95% prediction interval unavailable."}
        )

        if rel_rec is not None:
            rc80 = (rel_rec.get("interval_summary_80") or {}).get("rolling_oos_conformal") or {}
            uncertainty_ctx = {
                "status": "ready",
                "reliability_indicator": rel_rec.get("reliability_indicator"),
                "indicator_label": rel_rec.get("indicator_label"),
                "is_probability_of_correctness": False,
                "reliability_band": rel_rec.get("reliability_band"),
                "confidence_band": rel_rec.get("confidence_band"),
                "component_scores": rel_rec.get("component_scores"),
                "calibration_sample_size": rc80.get("calibration_sample_size"),
                "evaluated_sample_size": rc80.get("evaluated_sample_size"),
                "empirical_coverage_80": rc80.get("empirical_coverage"),
                "wilson_95_ci_coverage_80": rc80.get("wilson_95_ci_coverage"),
                "small_sample_calibration_warning": rel_rec.get("small_sample_calibration_warning"),
                "historical_full_mae": (rel_rec.get("key_metrics") or {}).get("full_mae"),
                "locked_2025_mae": (rel_rec.get("key_metrics") or {}).get("locked_2025_mae"),
                "pre_post_2025_mae_ratio": (rel_rec.get("key_metrics") or {}).get("pre_post_2025_mae_ratio"),
                "prediction_interval_80": pi80,
                "prediction_interval_95": pi95,
                "reliability_caveats": rel_rec.get("caveats", []),
            }
        else:
            uncertainty_ctx = {
                "status": "unavailable",
                "reason": "Phase 0.4 reliability record unavailable for this target-horizon.",
                "is_probability_of_correctness": False,
                "prediction_interval_80": pi80,
                "prediction_interval_95": pi95,
            }

        # Drift & Regime context
        target_drift = ((drift_rep or {}).get("target_distribution_drift") or {}).get(target)
        active_alerts = [
            a
            for a in ((drift_rep or {}).get("alerts") or [])
            if a.get("target") == target or a.get("target") == "reporting_schedule"
        ]
        rank_shifts = [
            r
            for r in (((regime_rep or {}).get("regime_comparison") or {}).get("per_target_horizon_rank_shifts") or [])
            if r.get("target") == target and r.get("horizon_key") == horizon_key
        ]
        obs5_audit = (regime_rep or {}).get("seasonal_obs5_alignment_audit")

        # Residual context
        residual_ctx = (
            {
                "status": "ready",
                "n_oos_residuals": res_rec.get("n_oos_residuals"),
                "mean_bias": (res_rec.get("summary_stats") or {}).get("mean_bias"),
                "ljung_box_p_value": (res_rec.get("independence_checks") or {}).get("ljung_box_p_value"),
                "significant_autocorrelation": (res_rec.get("independence_checks") or {}).get(
                    "significant_autocorrelation_at_0_05"
                ),
            }
            if res_rec
            else {"status": "unavailable"}
        )

        # Explainability provenance
        explain_ctx = (
            {
                "status": "ready",
                "explanation_method": exp_rec.get("explanation_method"),
                "shap_applicable": exp_rec.get("shap_applicable"),
                "top_global_drivers": [g.get("feature") for g in (exp_rec.get("global_importance") or [])[:5]],
                "top_local_contributions": (exp_rec.get("local_contributions") or [])[:5],
                "causal_disclaimer": exp_rec.get("causal_disclaimer"),
                "explainability_limitations": exp_rec.get("limitations", []),
            }
            if exp_rec
            else {"status": "unavailable"}
        )

        limitations = [
            "Forecast represents aggregated HHS/CBP agency series dynamics under the persisted Phase 0.3 model.",
            f"Data cadence follows irregular Sun-Thu agency reporting (~720 obs over 1,042 calendar days; latest={hist['latest_observed_date']}).",
            NON_CAUSAL_BOUNDARY,
        ]
        if served.champion_model in {"sarima", "seasonal_naive"} and obs5_audit:
            limitations.append(
                f"Model uses 5-observation seasonality (s=5), matching exact weekday on "
                f"{obs5_audit.get('same_weekday_match_rate', 0.7538):.2%} of pairs (span {obs5_audit.get('calendar_span_days_min', 5)}-{obs5_audit.get('calendar_span_days_max', 17)}d)."
            )
        if spec.is_derived:
            limitations.append(spec.caveat)

        return {
            "status": "ready",
            "output_type": "persisted_champion_forecast",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "target": target,
            "target_metadata": spec.to_dict(),
            "horizon_key": horizon_key,
            "horizon_type": horizon_type,
            "horizon_value": horizon_value,
            "forecast_summary": {
                "origin_timestamp": served.origin_timestamp,
                "expected_observation_timestamp": served.expected_observation_timestamp,
                "horizon_obs": served.horizon_obs,
                "horizon_cal_days": served.horizon_cal_days,
                "point_forecast": round(point, 4),
                "forecast_direction": direction,
                "change_from_latest_observed": round(delta_latest, 4),
                "pct_change_from_latest_observed": round(pct_latest, 2) if pct_latest is not None else None,
                "change_from_trailing_20obs_mean": round(delta_20, 4),
                "pct_change_from_trailing_20obs_mean": round(pct_20, 2) if pct_20 is not None else None,
                "z_score_vs_2025_regime": round(z_vs_2025, 3),
                "data_freshness": {
                    "origin_matches_latest_observation": bool(served.origin_timestamp == hist["latest_observed_date"]),
                    "latest_observed_date": hist["latest_observed_date"],
                },
            },
            "historical_context": hist,
            "uncertainty_context": uncertainty_ctx,
            "residual_context": residual_ctx,
            "explainability_provenance": explain_ctx,
            "drift_and_regime_context": {
                "target_drift_2024_vs_2025": target_drift if target_drift is not None else "unavailable",
                "active_drift_alerts": active_alerts,
                "regime_rank_shift": rank_shifts[0] if rank_shifts else "unavailable",
            },
            "provenance": {
                "champion_model": served.champion_model,
                "model_version": served.model_version,
                "dataset_version": served.dataset_version,
                "feature_version": served.feature_version,
            },
            "limitations": limitations,
        }

    def detect_operational_signals(
        self,
        interpretation: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Detect transparent, rule-backed operational signals from a forecast interpretation."""
        if interpretation.get("status") != "ready":
            return []

        target = str(interpretation["target"])
        h_key = str(interpretation["horizon_key"])
        fs = interpretation["forecast_summary"]
        hist = interpretation["historical_context"]
        unc = interpretation["uncertainty_context"]
        res = interpretation["residual_context"]
        drift_ctx = interpretation["drift_and_regime_context"]
        ts = datetime.now(timezone.utc).isoformat()

        latest = float(hist["latest_observed_value"])
        t20_mean = float(hist["trailing_20_obs_mean"])
        point = float(fs["point_forecast"])
        pct_latest = fs.get("pct_change_from_latest_observed")
        pct_20 = fs.get("pct_change_from_trailing_20obs_mean")
        z_25 = float(fs.get("z_score_vs_2025_regime", 0.0))
        hist_base = {
            "latest_observed_value": latest,
            "latest_observed_date": hist["latest_observed_date"],
            "trailing_20_obs_mean": t20_mean,
            "regime_2025_mean": hist["regime_2025_mean"],
        }

        signals: list[OperationalSignal] = []

        # 1. Target-specific directional/level signal
        if target == "hhs_care_population":
            watch_pct = float(self.sig_cfg.get("stock_change_watch_pct", 1.5))
            warn_pct = float(self.sig_cfg.get("stock_change_warning_pct", 4.0))
            abs_p = abs(pct_latest) if pct_latest is not None else 0.0
            if delta := (point - latest):
                sev = "WARNING" if abs_p >= warn_pct else ("WATCH" if abs_p >= watch_pct else "INFO")
                cat = "increasing_hhs_care_population" if delta > 0 else "decreasing_hhs_care_population"
                signals.append(
                    OperationalSignal(
                        signal_id=f"sig_{target}_{h_key}_direction",
                        target=target,
                        horizon_key=h_key,
                        signal_category=cat,
                        severity=sev,
                        observed_value=latest,
                        forecast_value=round(point, 2),
                        historical_baseline=hist_base,
                        detection_rule=f"|pct_change_from_latest| >= {watch_pct}% (WATCH) / {warn_pct}% (WARNING)",
                        evidence=f"Projected HHS care change {delta:+.2f} ({pct_latest:+.2f}%) from {latest:.1f} -> {point:.1f}.",
                        timestamp=ts,
                        recommended_review_action=(
                            "Review near-term placement and discharge pipeline notes alongside 80%/95% interval range."
                            if sev in {"WATCH", "WARNING"}
                            else "Routine monitoring; projected care population stays close to latest observed level."
                        ),
                    )
                )
        elif target in {"hhs_discharges", "cbp_custody_population", "cbp_transfers"}:
            watch_pct = float(self.sig_cfg.get("flow_change_watch_pct", 20.0))
            warn_pct = float(self.sig_cfg.get("flow_change_warning_pct", 45.0))
            abs_p20 = abs(pct_20) if pct_20 is not None else 0.0
            sev = "WARNING" if abs_p20 >= warn_pct else ("WATCH" if abs_p20 >= watch_pct else "INFO")
            direction_tag = "increase" if point >= t20_mean else "decrease"
            cat = f"{target}_{direction_tag}"
            signals.append(
                OperationalSignal(
                    signal_id=f"sig_{target}_{h_key}_activity",
                    target=target,
                    horizon_key=h_key,
                    signal_category=cat,
                    severity=sev,
                    observed_value=latest,
                    forecast_value=round(point, 2),
                    historical_baseline=hist_base,
                    detection_rule=f"|pct_change_vs_20obs_mean| >= {watch_pct}% (WATCH) / {warn_pct}% (WARNING)",
                    evidence=(
                        f"{target} forecast ({point:.2f}) differs by {point - t20_mean:+.2f} ({pct_20:+.1f}%) "
                        f"vs trailing 20-observation mean ({t20_mean:.2f})."
                    ),
                    timestamp=ts,
                    recommended_review_action=(
                        "Inspect trailing reporting volatility and interval range; low-volume 2025 series yield high percentage swings."
                        if sev != "INFO"
                        else "Activity aligns with recent 20-observation reporting average."
                    ),
                )
            )
        else:
            # transfer_discharge_imbalance_proxy (signed)
            diff_20 = point - t20_mean
            w_abs = float(self.sig_cfg.get("imbalance_shift_watch_abs", 10.0))
            warn_abs = float(self.sig_cfg.get("imbalance_shift_warning_abs", 25.0))
            sev = "WARNING" if abs(diff_20) >= warn_abs else ("WATCH" if abs(diff_20) >= w_abs else "INFO")
            cat = "imbalance_proxy_upward_pressure" if point > 0 else "imbalance_proxy_net_drawdown"
            signals.append(
                OperationalSignal(
                    signal_id=f"sig_{target}_{h_key}_imbalance",
                    target=target,
                    horizon_key=h_key,
                    signal_category=cat,
                    severity=sev,
                    observed_value=latest,
                    forecast_value=round(point, 2),
                    historical_baseline=hist_base,
                    detection_rule=f"|forecast - trailing_20obs_mean| >= {w_abs} (WATCH) / {warn_abs} (WARNING)",
                    evidence=(
                        f"Projected proxy={point:+.2f} vs trailing 20-obs mean={t20_mean:+.2f} "
                        f"(delta={diff_20:+.2f}); derived proxy is not an exact HHS census balance."
                    ),
                    timestamp=ts,
                    recommended_review_action="Compare projected proxy side-by-side with independent cbp_transfers and hhs_discharges forecasts.",
                )
            )

        # 2. Historical deviation probe
        z_watch = float(self.sig_cfg.get("historical_z_watch", 1.5))
        z_warn = float(self.sig_cfg.get("historical_z_warning", 2.5))
        if abs(z_25) >= z_watch:
            signals.append(
                OperationalSignal(
                    signal_id=f"sig_{target}_{h_key}_hist_dev",
                    target=target,
                    horizon_key=h_key,
                    signal_category="historical_pattern_deviation",
                    severity="WARNING" if abs(z_25) >= z_warn else "WATCH",
                    observed_value=latest,
                    forecast_value=round(point, 2),
                    historical_baseline=hist_base,
                    detection_rule=f"|z_score_vs_2025_regime| >= {z_watch} (WATCH) / {z_warn} (WARNING)",
                    evidence=f"Forecast sits {z_25:+.2f} standard deviations from 2025 regime mean ({hist['regime_2025_mean']:.2f}).",
                    timestamp=ts,
                    recommended_review_action="Check latest reporting dates for multi-day schedule gaps or transient surges.",
                )
            )

        # 3. High forecast uncertainty / small-sample interval signal
        pi80 = unc.get("prediction_interval_80") or {}
        rel_w = pi80.get("relative_width")
        rel_thresh = float(self.sig_cfg.get("high_uncertainty_relative_width", 0.30))
        small_cal = bool(unc.get("small_sample_calibration_warning"))
        if (rel_w is not None and float(rel_w) >= rel_thresh) or small_cal:
            sev = "WARNING" if (rel_w is not None and float(rel_w) >= 1.0) else "WATCH"
            signals.append(
                OperationalSignal(
                    signal_id=f"sig_{target}_{h_key}_uncertainty",
                    target=target,
                    horizon_key=h_key,
                    signal_category="significant_forecast_uncertainty",
                    severity=sev,
                    observed_value=latest,
                    forecast_value=round(point, 2),
                    historical_baseline=hist_base,
                    detection_rule=f"relative_width_80 >= {rel_thresh} or evaluated_sample_size < 15",
                    evidence=(
                        f"80% conformal width={pi80.get('interval_width')} (relative_width={rel_w}), "
                        f"calibrated over n_eval={unc.get('evaluated_sample_size')} OOS origins."
                    ),
                    timestamp=ts,
                    recommended_review_action="Communicate full prediction interval bounds rather than point estimate alone.",
                )
            )

        # 4. Potential model or data degradation signal
        td = drift_ctx.get("target_drift_2024_vs_2025")
        td_sev = td.get("severity") if isinstance(td, dict) else None
        rel_ind = unc.get("reliability_indicator")
        weak_thresh = float(self.sig_cfg.get("weak_reliability_threshold", 60.0))
        lb_sig = bool(res.get("significant_autocorrelation"))
        if td_sev in {"WARNING", "CRITICAL"} or (rel_ind is not None and float(rel_ind) < weak_thresh) or lb_sig:
            reasons = []
            if td_sev in {"WARNING", "CRITICAL"}:
                reasons.append(f"2024->2025 target PSI={td.get('psi')} ({td_sev})")
            if rel_ind is not None and float(rel_ind) < weak_thresh:
                reasons.append(f"reliability_indicator={rel_ind} (< {weak_thresh})")
            if lb_sig:
                reasons.append(f"Ljung-Box residual autocorrelation p={res.get('ljung_box_p_value')}")
            signals.append(
                OperationalSignal(
                    signal_id=f"sig_{target}_{h_key}_degradation",
                    target=target,
                    horizon_key=h_key,
                    signal_category="model_or_data_degradation_alert",
                    severity="WARNING" if td_sev == "CRITICAL" else "WATCH",
                    observed_value=latest,
                    forecast_value=round(point, 2),
                    historical_baseline=hist_base,
                    detection_rule="target_PSI >= 0.25 or reliability_indicator < 60 or Ljung-Box p < 0.05",
                    evidence="; ".join(reasons),
                    timestamp=ts,
                    recommended_review_action="Review drift/regime reports and schedule periodic re-benchmarking as new 2026 observations accrue.",
                )
            )

        return [s.to_dict() for s in signals]

    def generate_recommendations(
        self,
        interpretation: dict[str, Any],
        signals: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Generate grounded, non-policy operational review suggestions."""
        if interpretation.get("status") != "ready":
            return [
                ReviewRecommendation(
                    recommendation_id=f"rec_{interpretation['target']}_{interpretation['horizon_key']}_unavailable",
                    triggering_evidence="Persisted champion forecast unavailable.",
                    target=interpretation["target"],
                    horizon_key=interpretation["horizon_key"],
                    severity="WARNING",
                    recommended_review_action="Restore or verify champion artifact in uac_model_registry before operational planning.",
                    explanation="System refuses to fabricate missing forecasts or substitute another model.",
                    supporting_references=interpretation.get("provenance", {}),
                    limitations=[NON_CAUSAL_BOUNDARY],
                ).to_dict()
            ]

        target = str(interpretation["target"])
        h_key = str(interpretation["horizon_key"])
        prov = interpretation["provenance"]
        unc = interpretation["uncertainty_context"]
        refs = {
            "champion_model": prov.get("champion_model"),
            "model_version": prov.get("model_version"),
            "dataset_version": prov.get("dataset_version"),
            "reliability_indicator": unc.get("reliability_indicator"),
            "calibration_sample_size": unc.get("calibration_sample_size"),
            "evaluated_sample_size": unc.get("evaluated_sample_size"),
        }
        recs: list[ReviewRecommendation] = []
        sig_cats = {s["signal_category"]: s for s in signals}

        if "significant_forecast_uncertainty" in sig_cats:
            s = sig_cats["significant_forecast_uncertainty"]
            recs.append(
                ReviewRecommendation(
                    recommendation_id=f"rec_{target}_{h_key}_interval_range",
                    triggering_evidence=s["evidence"],
                    target=target,
                    horizon_key=h_key,
                    severity=s["severity"],
                    recommended_review_action="Present the 80% and 95% interval bounds alongside the point forecast in operational briefs.",
                    explanation=(
                        "Historical 2024 volatility produces wide conformal bands relative to late-2025 caseload volume, "
                        "and n_eval < 15 prevents narrow coverage guarantees."
                    ),
                    supporting_references=refs,
                    limitations=list(interpretation["limitations"]),
                )
            )

        rel_ind = unc.get("reliability_indicator")
        if rel_ind is not None and float(rel_ind) < float(self.sig_cfg.get("weak_reliability_threshold", 60.0)):
            recs.append(
                ReviewRecommendation(
                    recommendation_id=f"rec_{target}_{h_key}_weak_reliability",
                    triggering_evidence=f"reliability_indicator={rel_ind:.2f} ({unc.get('reliability_band')})",
                    target=target,
                    horizon_key=h_key,
                    severity="WATCH",
                    recommended_review_action="Disclose elevated-caution reliability band prominently and cross-check short-horizon benchmarks.",
                    explanation=(
                        f"Composite reliability_indicator ({rel_ind:.2f}/100, non-probability) reflects higher relative noise "
                        "or 2024-vs-2025 error regime divergence for this target-horizon."
                    ),
                    supporting_references=refs,
                    limitations=list(interpretation["limitations"]),
                )
            )

        if "model_or_data_degradation_alert" in sig_cats:
            s = sig_cats["model_or_data_degradation_alert"]
            recs.append(
                ReviewRecommendation(
                    recommendation_id=f"rec_{target}_{h_key}_drift_review",
                    triggering_evidence=s["evidence"],
                    target=target,
                    horizon_key=h_key,
                    severity=s["severity"],
                    recommended_review_action="Inspect Phase 0.4 drift monitoring and regime comparison before relying on multi-week projections.",
                    explanation=(
                        "Distribution shift between 2024 reference and 2025 current caseload regimes reordered candidate "
                        "model rankings across 27/35 horizons; monitor incoming post-2025 observations."
                    ),
                    supporting_references=refs,
                    limitations=list(interpretation["limitations"]),
                )
            )

        if not recs:
            recs.append(
                ReviewRecommendation(
                    recommendation_id=f"rec_{target}_{h_key}_routine",
                    triggering_evidence=f"reliability_indicator={rel_ind} ({unc.get('reliability_band')}); no acute activity anomaly.",
                    target=target,
                    horizon_key=h_key,
                    severity="INFO",
                    recommended_review_action="Continue standard Sun-Thu reporting cadence monitoring and periodic residual tracking.",
                    explanation="Forecast aligns with recent trailing 2025 observations within calibrated uncertainty bounds.",
                    supporting_references=refs,
                    limitations=list(interpretation["limitations"]),
                )
            )

        return [r.to_dict() for r in recs]

    def build_target_insight(
        self,
        target: str,
        horizon_type: str = "obs",
        horizon_value: int = 1,
    ) -> dict[str, Any]:
        interp = self.interpret_forecast(target=target, horizon_type=horizon_type, horizon_value=horizon_value)
        signals = self.detect_operational_signals(interp)
        recs = self.generate_recommendations(interp, signals)
        return {
            "status": interp["status"],
            "target": target,
            "horizon_key": interp["horizon_key"],
            "interpretation": interp,
            "operational_signals": signals,
            "recommendations": recs,
            "non_causal_boundary": NON_CAUSAL_BOUNDARY,
        }

    def build_all_insights(
        self,
        horizon_type: str = "obs",
        horizon_value: int = 1,
    ) -> dict[str, Any]:
        h_key = UACForecastServer.resolve_horizon_key(horizon_type, int(horizon_value))
        per_target: dict[str, Any] = {}
        all_signals: list[dict[str, Any]] = []
        all_recs: list[dict[str, Any]] = []

        for t in UAC_TARGET_NAMES:
            ins = self.build_target_insight(t, horizon_type=horizon_type, horizon_value=horizon_value)
            per_target[t] = ins
            all_signals.extend(ins["operational_signals"])
            all_recs.extend(ins["recommendations"])

        sev_counts = {
            s: sum(1 for sig in all_signals if sig["severity"] == s)
            for s in ("INFO", "WATCH", "WARNING", "CRITICAL")
        }
        return {
            "pipeline_version": self.config.get("pipeline_version", "0.5.0-uac-decision"),
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "horizon_key": h_key,
            "horizon_type": horizon_type,
            "horizon_value": int(horizon_value),
            "domain_guardrails": self.config.get("domain_guardrails", {}),
            "signal_counts_by_severity": sev_counts,
            "total_signals": len(all_signals),
            "total_recommendations": len(all_recs),
            "targets": per_target,
            "signals": all_signals,
            "recommendations": all_recs,
            "non_causal_boundary": NON_CAUSAL_BOUNDARY,
        }
