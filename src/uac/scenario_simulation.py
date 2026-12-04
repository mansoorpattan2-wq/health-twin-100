"""
UAC Transparent What-If Scenario Simulation & Comparison Engine (Phase 0.5).

Provides deterministic, auditable arithmetic exploration over persisted Phase 0.3
forecasts and Phase 0.4 uncertainty metadata without retraining models, altering
champions, silently clamping user inputs, or making causal/capacity claims.
"""

from __future__ import annotations

import hashlib
import json
import math
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.uac.decision_intelligence import NON_CAUSAL_BOUNDARY, UACDecisionIntelligenceEngine
from src.uac.domain import UAC_TARGET_NAMES
from src.uac.reliability import NON_NEGATIVE_COUNT_TARGETS, SIGNED_PROXY_TARGET
from src.uac.serving import UACForecastServer

VALID_SCENARIO_TYPES = (
    "transfer_increase",
    "transfer_decrease",
    "discharge_increase",
    "discharge_decrease",
    "combined_transfer_discharge",
    "custom_percentage",
    "custom_absolute",
)

SCENARIO_LIMITATIONS_BASE = [
    "Hypothetical scenario output computed via deterministic arithmetic on a persisted baseline forecast; NOT an independently retrained or re-validated predictive model.",
    "CBP transfers do NOT represent total HHS care admissions and do NOT directly/causally determine HHS care population.",
    "No facility shelter bed capacity, staffing availability, or budget constraints are recorded in the HHS UAC dataset.",
    NON_CAUSAL_BOUNDARY,
]


@dataclass
class ScenarioRequestSpec:
    scenario_type: str
    name: str
    baseline_target: str = "hhs_care_population"
    horizon_type: str = "obs"
    horizon_value: int = 1
    adjustment_percentage: float | None = None
    absolute_adjustment: float | None = None
    # Combined transfer + discharge scenario fields
    transfer_adjustment_percentage: float | None = None
    transfer_absolute_adjustment: float | None = None
    discharge_adjustment_percentage: float | None = None
    discharge_absolute_adjustment: float | None = None
    duration_obs: int = 1
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class UACScenarioSimulator:
    """Validates and executes hypothetical UAC operational scenarios over Phase 0.3/0.4 artifacts."""

    def __init__(self, project_root: str | Path, config_path: str | Path | None = None) -> None:
        self.project_root = Path(project_root).resolve()
        self.decision_engine = UACDecisionIntelligenceEngine(self.project_root, config_path=config_path)
        self.val_cfg = self.decision_engine.config.get("scenario_validation", {})
        self.min_pct = float(self.val_cfg.get("min_pct_adjustment", -95.0))
        self.max_pct = float(self.val_cfg.get("max_pct_adjustment", 500.0))
        self.max_abs_stock = float(self.val_cfg.get("max_abs_adjustment_stock", 10000.0))
        self.max_abs_flow = float(self.val_cfg.get("max_abs_adjustment_flow", 5000.0))
        self.min_duration = int(self.val_cfg.get("min_duration_obs", 1))
        self.max_duration = int(self.val_cfg.get("max_duration_obs", 30))
        self.max_compare = int(self.val_cfg.get("max_scenarios_compare", 10))

    @staticmethod
    def _ensure_finite(val: float | None, label: str) -> float | None:
        if val is None:
            return None
        f = float(val)
        if not math.isfinite(f):
            raise ValueError(f"Scenario parameter '{label}' must be a finite number; got {val!r}.")
        return f

    def _validate_pct(self, pct: float, label: str = "adjustment_percentage") -> float:
        pct = float(self._ensure_finite(pct, label))
        if pct < self.min_pct or pct > self.max_pct:
            raise ValueError(
                f"Scenario '{label}' ({pct}%) violates configured validation limits [{self.min_pct}%, {self.max_pct}%]. "
                "Refusing silent clamping."
            )
        return pct

    def _validate_abs(self, delta: float, target: str, label: str = "absolute_adjustment") -> float:
        delta = float(self._ensure_finite(delta, label))
        limit = self.max_abs_stock if target in {"hhs_care_population", "cbp_custody_population"} else self.max_abs_flow
        if abs(delta) > limit:
            raise ValueError(
                f"Scenario '{label}' ({delta:+.2f}) exceeds absolute bound +/-{limit:.0f} for '{target}'. "
                "Refusing silent clamping."
            )
        return delta

    def _validate_single_transform(
        self,
        baseline_val: float,
        target: str,
        pct: float | None,
        abs_delta: float | None,
        label_prefix: str = "",
    ) -> tuple[float, float, float | None, str]:
        p_name = f"{label_prefix}adjustment_percentage"
        a_name = f"{label_prefix}absolute_adjustment"
        pct = self._ensure_finite(pct, p_name)
        abs_delta = self._ensure_finite(abs_delta, a_name)

        if (pct is None and abs_delta is None) or (pct is not None and abs_delta is not None):
            raise ValueError(
                f"Provide exactly ONE of '{p_name}' or '{a_name}', not both or neither."
            )

        if pct is not None:
            pct = self._validate_pct(pct, p_name)
            scen_val = baseline_val * (1.0 + pct / 100.0)
            abs_diff = scen_val - baseline_val
            formula = f"scenario_value = {baseline_val:.4f} * (1 + {pct:+.4f} / 100) = {scen_val:.4f}"
            pct_diff: float | None = pct
        else:
            assert abs_delta is not None
            abs_delta = self._validate_abs(abs_delta, target, a_name)
            scen_val = baseline_val + abs_delta
            abs_diff = abs_delta
            formula = f"scenario_value = {baseline_val:.4f} + ({abs_delta:+.4f}) = {scen_val:.4f}"
            pct_diff = ((abs_diff / abs(baseline_val)) * 100.0) if abs(baseline_val) > 1e-6 else None

        if target in NON_NEGATIVE_COUNT_TARGETS and scen_val < 0.0:
            raise ValueError(
                f"Invalid negative hypothetical output ({scen_val:.4f}) for non-negative count target '{target}'. "
                "Reduce the downward adjustment instead of clamping."
            )

        return round(scen_val, 4), round(abs_diff, 4), (round(pct_diff, 4) if pct_diff is not None else None), formula

    def validate_request(self, spec: ScenarioRequestSpec) -> None:
        if spec.scenario_type not in VALID_SCENARIO_TYPES:
            raise ValueError(
                f"Unsupported scenario_type '{spec.scenario_type}'. Valid: {VALID_SCENARIO_TYPES}"
            )
        if not spec.name or not str(spec.name).strip():
            raise ValueError("Scenario 'name' must be a non-empty string.")
        if spec.duration_obs < self.min_duration or spec.duration_obs > self.max_duration:
            raise ValueError(
                f"duration_obs ({spec.duration_obs}) must lie within [{self.min_duration}, {self.max_duration}]."
            )

        UACForecastServer.resolve_horizon_key(spec.horizon_type, int(spec.horizon_value))

        if spec.scenario_type == "combined_transfer_discharge":
            if spec.baseline_target not in {"transfer_discharge_imbalance_proxy", "cbp_transfers", "hhs_discharges"}:
                raise ValueError(
                    "For 'combined_transfer_discharge', baseline_target must be one of "
                    "['transfer_discharge_imbalance_proxy', 'cbp_transfers', 'hhs_discharges']."
                )
            return

        if spec.baseline_target not in UAC_TARGET_NAMES:
            raise ValueError(f"Unknown baseline_target '{spec.baseline_target}'.")

        # Directional and target enforcement for named transfer/discharge templates
        pct = self._ensure_finite(spec.adjustment_percentage, "adjustment_percentage")
        abs_d = self._ensure_finite(spec.absolute_adjustment, "absolute_adjustment")

        if spec.scenario_type in {"transfer_increase", "transfer_decrease"} and spec.baseline_target != "cbp_transfers":
            raise ValueError(f"Scenario '{spec.scenario_type}' requires baseline_target='cbp_transfers'.")
        if spec.scenario_type in {"discharge_increase", "discharge_decrease"} and spec.baseline_target != "hhs_discharges":
            raise ValueError(f"Scenario '{spec.scenario_type}' requires baseline_target='hhs_discharges'.")

        if spec.scenario_type == "custom_percentage" and (pct is None or abs_d is not None):
            raise ValueError("Scenario 'custom_percentage' requires 'adjustment_percentage' only.")
        if spec.scenario_type == "custom_absolute" and (abs_d is None or pct is not None):
            raise ValueError("Scenario 'custom_absolute' requires 'absolute_adjustment' only.")

        val_signed = pct if pct is not None else abs_d
        if spec.scenario_type in {"transfer_increase", "discharge_increase"} and (val_signed is None or val_signed <= 0):
            raise ValueError(f"Scenario '{spec.scenario_type}' requires a strictly positive (> 0) adjustment.")
        if spec.scenario_type in {"transfer_decrease", "discharge_decrease"} and (val_signed is None or val_signed >= 0):
            raise ValueError(f"Scenario '{spec.scenario_type}' requires a strictly negative (< 0) adjustment.")

    def run_scenario(
        self,
        spec: ScenarioRequestSpec,
        created_by: str | None = None,
    ) -> dict[str, Any]:
        """Run one validated hypothetical scenario without retraining or altering baseline models."""
        self.validate_request(spec)
        h_key = UACForecastServer.resolve_horizon_key(spec.horizon_type, int(spec.horizon_value))
        created_at = datetime.now(timezone.utc).isoformat()

        if spec.scenario_type == "combined_transfer_discharge":
            res = self._run_combined_scenario(spec, h_key, created_at, created_by)
        else:
            res = self._run_single_scenario(spec, h_key, created_at, created_by)

        # Deterministic assumption signature for reproducibility checks
        sig_payload = json.dumps(
            {
                "spec": spec.to_dict(),
                "baseline": res["baseline_forecast"],
                "provenance": res["provenance"],
            },
            sort_keys=True,
            default=str,
        )
        res["reproducibility_hash"] = hashlib.sha256(sig_payload.encode("utf-8")).hexdigest()[:16]
        return res

    def _run_single_scenario(
        self,
        spec: ScenarioRequestSpec,
        h_key: str,
        created_at: str,
        created_by: str | None,
    ) -> dict[str, Any]:
        interp = self.decision_engine.interpret_forecast(
            target=spec.baseline_target,
            horizon_type=spec.horizon_type,
            horizon_value=spec.horizon_value,
        )
        if interp.get("status") != "ready":
            raise RuntimeError(
                f"Cannot simulate scenario for ({spec.baseline_target}, {h_key}): baseline forecast unavailable."
            )

        fs = interp["forecast_summary"]
        unc = interp["uncertainty_context"]
        prov = interp["provenance"]
        base_val = float(fs["point_forecast"])

        scen_val, abs_diff, pct_diff, formula = self._validate_single_transform(
            baseline_val=base_val,
            target=spec.baseline_target,
            pct=spec.adjustment_percentage,
            abs_delta=spec.absolute_adjustment,
        )

        # Shift interval bounds arithmetically with clear warning that shifted intervals are hypothetical
        pi80 = unc.get("prediction_interval_80") or {}
        if pi80.get("status") == "ready":
            raw_lo = float(pi80["raw_calibrated_lower"])
            raw_hi = float(pi80["raw_calibrated_upper"])
            shift_ratio = (scen_val / base_val) if (spec.adjustment_percentage is not None and abs(base_val) > 1e-6) else None
            hyp_lo = (raw_lo * shift_ratio) if shift_ratio is not None else (raw_lo + abs_diff)
            hyp_hi = (raw_hi * shift_ratio) if shift_ratio is not None else (raw_hi + abs_diff)
            hyp_interval = {
                "raw_calibrated_baseline_80": [raw_lo, raw_hi],
                "hypothetical_shifted_80": [round(hyp_lo, 4), round(hyp_hi, 4)],
                "note": "Shifted bounds preserve baseline conformal error geometry for visual reference only.",
            }
        else:
            hyp_interval = {"status": "unavailable", "reason": "Baseline prediction interval unavailable."}

        warnings_list = []
        if unc.get("status") != "ready":
            warnings_list.append("Phase 0.4 reliability record unavailable for this target-horizon.")
        else:
            if unc.get("small_sample_calibration_warning"):
                warnings_list.append(
                    f"Baseline conformal interval calibrated over small sample (n_eval={unc.get('evaluated_sample_size')})."
                )
            if unc.get("reliability_indicator") is not None and float(unc["reliability_indicator"]) < 60.0:
                warnings_list.append(
                    f"Baseline reliability_indicator is {unc['reliability_indicator']} ({unc.get('reliability_band')})."
                )

        scenario_id = f"scn_{uuid.uuid4().hex[:12]}"
        return {
            "scenario_id": scenario_id,
            "scenario_name": spec.name,
            "scenario_type": spec.scenario_type,
            "output_type": "hypothetical_scenario_arithmetic",
            "is_actual_forecast": False,
            "description": spec.description,
            "target": spec.baseline_target,
            "horizon_key": h_key,
            "horizon_type": spec.horizon_type,
            "horizon_value": int(spec.horizon_value),
            "duration_obs": int(spec.duration_obs),
            "assumptions": {
                "baseline_target": spec.baseline_target,
                "adjustment_percentage": spec.adjustment_percentage,
                "absolute_adjustment": spec.absolute_adjustment,
            },
            "baseline_forecast": {
                "point_forecast": round(base_val, 4),
                "origin_timestamp": fs["origin_timestamp"],
                "expected_observation_timestamp": fs["expected_observation_timestamp"],
                "prediction_interval_80": unc.get("prediction_interval_80"),
                "prediction_interval_95": unc.get("prediction_interval_95"),
            },
            "hypothetical_output": {
                "adjusted_indicator": scen_val,
                "absolute_difference": abs_diff,
                "percentage_difference": pct_diff,
                "signed_negative_allowed": spec.baseline_target == SIGNED_PROXY_TARGET,
                "hypothetical_interval_reference": hyp_interval,
            },
            "calculation_explanation": formula,
            "uncertainty_and_reliability": {
                "status": unc.get("status"),
                "reliability_indicator": unc.get("reliability_indicator"),
                "is_probability_of_correctness": False,
                "reliability_band": unc.get("reliability_band"),
                "calibration_sample_size": unc.get("calibration_sample_size"),
                "evaluated_sample_size": unc.get("evaluated_sample_size"),
                "historical_full_mae": unc.get("historical_full_mae"),
                "reliability_warnings": warnings_list,
            },
            "provenance": prov,
            "limitations": SCENARIO_LIMITATIONS_BASE,
            "created_by": created_by,
            "created_at": created_at,
        }

    def _run_combined_scenario(
        self,
        spec: ScenarioRequestSpec,
        h_key: str,
        created_at: str,
        created_by: str | None,
    ) -> dict[str, Any]:
        tr_interp = self.decision_engine.interpret_forecast("cbp_transfers", spec.horizon_type, spec.horizon_value)
        dis_interp = self.decision_engine.interpret_forecast("hhs_discharges", spec.horizon_type, spec.horizon_value)
        proxy_interp = self.decision_engine.interpret_forecast(
            "transfer_discharge_imbalance_proxy", spec.horizon_type, spec.horizon_value
        )
        if tr_interp.get("status") != "ready" or dis_interp.get("status") != "ready":
            raise RuntimeError(
                f"Cannot compute combined transfer-discharge scenario at {h_key}: component forecasts unavailable."
            )

        base_tr = float(tr_interp["forecast_summary"]["point_forecast"])
        base_dis = float(dis_interp["forecast_summary"]["point_forecast"])
        base_comp_proxy = base_tr - base_dis
        indep_proxy = (
            float(proxy_interp["forecast_summary"]["point_forecast"])
            if proxy_interp.get("status") == "ready"
            else None
        )

        # Allow 0% on one leg if only the other is moved, but require at least one parameter on each leg
        tr_pct = spec.transfer_adjustment_percentage
        tr_abs = spec.transfer_absolute_adjustment
        dis_pct = spec.discharge_adjustment_percentage
        dis_abs = spec.discharge_absolute_adjustment
        if tr_pct is None and tr_abs is None:
            tr_pct = 0.0
        if dis_pct is None and dis_abs is None:
            dis_pct = 0.0

        scen_tr, tr_diff, tr_pct_diff, tr_formula = self._validate_single_transform(
            base_tr, "cbp_transfers", tr_pct, tr_abs, label_prefix="transfer_"
        )
        scen_dis, dis_diff, dis_pct_diff, dis_formula = self._validate_single_transform(
            base_dis, "hhs_discharges", dis_pct, dis_abs, label_prefix="discharge_"
        )

        # Signed proxy output: negative values mathematically valid!
        scen_proxy = round(scen_tr - scen_dis, 4)
        proxy_diff_vs_comp = round(scen_proxy - base_comp_proxy, 4)
        proxy_pct_vs_comp = (
            round((proxy_diff_vs_comp / abs(base_comp_proxy)) * 100.0, 4)
            if abs(base_comp_proxy) > 1e-6
            else None
        )

        unc_proxy = proxy_interp.get("uncertainty_context", {})
        unc_tr = tr_interp.get("uncertainty_context", {})
        unc_dis = dis_interp.get("uncertainty_context", {})
        warnings_list = [
            "Combined proxy is arithmetic difference (hypothetical_cbp_transfers - hypothetical_hhs_discharges); NOT an exact HHS care census identity.",
            "Does NOT modify or forecast hhs_care_population directly.",
        ]
        if unc_tr.get("small_sample_calibration_warning") or unc_dis.get("small_sample_calibration_warning"):
            warnings_list.append("Component forecast conformal bounds are calibrated on small OOS windows (n < 15).")

        scenario_id = f"scn_{uuid.uuid4().hex[:12]}"
        return {
            "scenario_id": scenario_id,
            "scenario_name": spec.name,
            "scenario_type": spec.scenario_type,
            "output_type": "hypothetical_scenario_arithmetic",
            "is_actual_forecast": False,
            "description": spec.description,
            "target": "transfer_discharge_imbalance_proxy",
            "horizon_key": h_key,
            "horizon_type": spec.horizon_type,
            "horizon_value": int(spec.horizon_value),
            "duration_obs": int(spec.duration_obs),
            "assumptions": {
                "transfer_adjustment_percentage": tr_pct,
                "transfer_absolute_adjustment": tr_abs,
                "discharge_adjustment_percentage": dis_pct,
                "discharge_absolute_adjustment": dis_abs,
            },
            "baseline_forecast": {
                "cbp_transfers_forecast": round(base_tr, 4),
                "hhs_discharges_forecast": round(base_dis, 4),
                "component_derived_imbalance_proxy": round(base_comp_proxy, 4),
                "independent_proxy_champion_forecast": round(indep_proxy, 4) if indep_proxy is not None else None,
                "point_forecast": round(base_comp_proxy, 4),
                "origin_timestamp": tr_interp["forecast_summary"]["origin_timestamp"],
                "expected_observation_timestamp": tr_interp["forecast_summary"]["expected_observation_timestamp"],
                "prediction_interval_80": unc_proxy.get("prediction_interval_80"),
                "prediction_interval_95": unc_proxy.get("prediction_interval_95"),
            },
            "hypothetical_output": {
                "adjusted_cbp_transfers": scen_tr,
                "adjusted_hhs_discharges": scen_dis,
                "adjusted_indicator": scen_proxy,
                "absolute_difference": proxy_diff_vs_comp,
                "percentage_difference": proxy_pct_vs_comp,
                "signed_negative_allowed": True,
                "component_deltas": {
                    "cbp_transfers_diff": tr_diff,
                    "cbp_transfers_pct": tr_pct_diff,
                    "hhs_discharges_diff": dis_diff,
                    "hhs_discharges_pct": dis_pct_diff,
                },
            },
            "calculation_explanation": (
                f"Transfers: {tr_formula} | Discharges: {dis_formula} | "
                f"Hypothetical Imbalance Proxy = {scen_tr:.4f} - {scen_dis:.4f} = {scen_proxy:.4f}"
            ),
            "uncertainty_and_reliability": {
                "status": unc_proxy.get("status"),
                "reliability_indicator": unc_proxy.get("reliability_indicator"),
                "is_probability_of_correctness": False,
                "component_reliability": {
                    "cbp_transfers": unc_tr.get("reliability_indicator"),
                    "hhs_discharges": unc_dis.get("reliability_indicator"),
                    "transfer_discharge_imbalance_proxy": unc_proxy.get("reliability_indicator"),
                },
                "reliability_warnings": warnings_list,
            },
            "provenance": {
                "cbp_transfers": tr_interp["provenance"],
                "hhs_discharges": dis_interp["provenance"],
                "transfer_discharge_imbalance_proxy": proxy_interp.get("provenance"),
            },
            "limitations": SCENARIO_LIMITATIONS_BASE,
            "created_by": created_by,
            "created_at": created_at,
        }

    def compare_scenarios(
        self,
        scenarios: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Compare 1..N simulated scenarios against baseline and against each other without objective ranking."""
        if not scenarios:
            raise ValueError("At least one scenario is required for comparison.")
        if len(scenarios) > self.max_compare:
            raise ValueError(f"Cannot compare more than {self.max_compare} scenarios at once.")

        baseline_vs_scenario = []
        assumption_summaries = []
        all_caveats: list[str] = []

        for s in scenarios:
            b_val = float(s["baseline_forecast"]["point_forecast"])
            h_val = float(s["hypothetical_output"]["adjusted_indicator"])
            baseline_vs_scenario.append(
                {
                    "scenario_id": s["scenario_id"],
                    "scenario_name": s["scenario_name"],
                    "scenario_type": s["scenario_type"],
                    "target": s["target"],
                    "horizon_key": s["horizon_key"],
                    "baseline_value": round(b_val, 4),
                    "hypothetical_value": round(h_val, 4),
                    "absolute_change_vs_baseline": s["hypothetical_output"]["absolute_difference"],
                    "percentage_change_vs_baseline": s["hypothetical_output"]["percentage_difference"],
                    "reliability_indicator": s["uncertainty_and_reliability"].get("reliability_indicator"),
                }
            )
            assumption_summaries.append(
                {
                    "scenario_id": s["scenario_id"],
                    "scenario_name": s["scenario_name"],
                    "assumptions": s["assumptions"],
                    "calculation": s["calculation_explanation"],
                }
            )
            for w in s["uncertainty_and_reliability"].get("reliability_warnings", []):
                if w not in all_caveats:
                    all_caveats.append(w)

        pairwise_matrix = []
        for i in range(len(scenarios)):
            for j in range(i + 1, len(scenarios)):
                sa, sb = scenarios[i], scenarios[j]
                if sa["target"] != sb["target"] or sa["horizon_key"] != sb["horizon_key"]:
                    comparable = False
                    diff_b_minus_a = None
                    pct_b_vs_a = None
                else:
                    comparable = True
                    va = float(sa["hypothetical_output"]["adjusted_indicator"])
                    vb = float(sb["hypothetical_output"]["adjusted_indicator"])
                    diff_b_minus_a = round(vb - va, 4)
                    pct_b_vs_a = round(((vb - va) / abs(va)) * 100.0, 4) if abs(va) > 1e-6 else None
                pairwise_matrix.append(
                    {
                        "scenario_a_id": sa["scenario_id"],
                        "scenario_a_name": sa["scenario_name"],
                        "scenario_b_id": sb["scenario_id"],
                        "scenario_b_name": sb["scenario_name"],
                        "same_target_and_horizon": comparable,
                        "difference_b_minus_a": diff_b_minus_a,
                        "pct_difference_b_vs_a": pct_b_vs_a,
                    }
                )

        return {
            "comparison_id": f"cmp_{uuid.uuid4().hex[:12]}",
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "output_type": "hypothetical_scenario_comparison",
            "scenario_count": len(scenarios),
            "objective_ranking_omitted": True,
            "ranking_policy": (
                "Scenarios are NOT ranked as objectively best because no external agency objective function "
                "(cost, shelter capacity, or policy preference) exists in the dataset."
            ),
            "baseline_vs_scenario": baseline_vs_scenario,
            "scenario_to_scenario_comparison": pairwise_matrix,
            "assumption_summaries": assumption_summaries,
            "reliability_caveats": all_caveats + SCENARIO_LIMITATIONS_BASE,
        }
