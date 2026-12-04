"""
Policy Engine (Module 9).

Design rationale
-----------------
Policies are the most explicitly "configuration-editable" module in this
phase by design: each `Policy` is a name, a human-readable condition
description, and a predicate function evaluated against a plain
`PolicyContext` dict of already-computed values (capacity status,
confidence score, drift severity, staffing shortfall) — no policy reaches
into any engine's internals, so policies stay simple `if <threshold>`
checks a non-engineer could read and, with a YAML-driven threshold
override (`PolicyThresholds`), tune without touching this file at all.

This mirrors the Scenario Rule Engine's design almost exactly
(Module 7) but serves a different purpose: Scenario Rules describe *what
operational situation is happening* (surge, shortage, holiday); Policies
describe *what governance action the organization has pre-committed to*
when a condition is met (e.g., "if confidence drops below X, require
human sign-off before acting on recommendations"). Keeping them as
separate modules, even though structurally similar, preserves that
distinction for whoever reads the eventual decision report.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class PolicyThresholds:
    capacity_stress_threshold: float = 0.85
    min_confidence_for_autonomy: float = 70.0
    drift_requires_review: bool = True
    staffing_shortage_threshold: float = 0.15


@dataclass
class PolicyContext:
    capacity_utilization: float
    decision_confidence_score: float
    prediction_drift_severity: str
    staffing_shortfall_ratio: float


@dataclass
class PolicyEvaluation:
    policy_name: str
    triggered: bool
    condition_description: str
    action_required: str
    evidence: dict

    def to_dict(self) -> dict:
        return {
            "policy_name": self.policy_name, "triggered": self.triggered,
            "condition_description": self.condition_description, "action_required": self.action_required,
            "evidence": self.evidence,
        }

    def to_markdown(self) -> str:
        status = "🔴 TRIGGERED" if self.triggered else "🟢 not triggered"
        return f"- **{self.policy_name}** [{status}]: {self.condition_description} → {self.action_required if self.triggered else 'no action required'}"


@dataclass
class Policy:
    name: str
    condition_description: str
    action_required: str
    predicate: Callable[[PolicyContext, PolicyThresholds], tuple[bool, dict]]


class PolicyEngine:
    """Evaluates configurable operational governance policies against the current decision context."""

    def __init__(self, thresholds: PolicyThresholds, policies: list[Policy] | None = None):
        self.thresholds = thresholds
        self.policies = policies if policies is not None else self._default_policies()

    def evaluate(self, context: PolicyContext) -> list[PolicyEvaluation]:
        results = []
        for policy in self.policies:
            triggered, evidence = policy.predicate(context, self.thresholds)
            results.append(
                PolicyEvaluation(
                    policy_name=policy.name, triggered=triggered, condition_description=policy.condition_description,
                    action_required=policy.action_required, evidence=evidence,
                )
            )
        return results

    def _default_policies(self) -> list[Policy]:
        def capacity_exceeds_threshold(ctx: PolicyContext, t: PolicyThresholds) -> tuple[bool, dict]:
            return ctx.capacity_utilization >= t.capacity_stress_threshold, {"capacity_utilization": round(ctx.capacity_utilization, 4), "threshold": t.capacity_stress_threshold}

        def confidence_drops(ctx: PolicyContext, t: PolicyThresholds) -> tuple[bool, dict]:
            return ctx.decision_confidence_score < t.min_confidence_for_autonomy, {"decision_confidence_score": round(ctx.decision_confidence_score, 2), "threshold": t.min_confidence_for_autonomy}

        def drift_detected(ctx: PolicyContext, t: PolicyThresholds) -> tuple[bool, dict]:
            return t.drift_requires_review and ctx.prediction_drift_severity == "significant", {"prediction_drift_severity": ctx.prediction_drift_severity}

        def staffing_shortage_predicted(ctx: PolicyContext, t: PolicyThresholds) -> tuple[bool, dict]:
            return ctx.staffing_shortfall_ratio >= t.staffing_shortage_threshold, {"staffing_shortfall_ratio": round(ctx.staffing_shortfall_ratio, 4), "threshold": t.staffing_shortage_threshold}

        return [
            Policy(
                "capacity_threshold_policy", "If capacity utilization exceeds the configured stress threshold",
                "Escalate to facility director and activate capacity contingency plan.", capacity_exceeds_threshold,
            ),
            Policy(
                "confidence_floor_policy", "If Decision Confidence Score drops below the autonomy floor",
                "Require human sign-off before acting on any recommendation this cycle.", confidence_drops,
            ),
            Policy(
                "drift_review_policy", "If significant prediction drift is detected",
                "Suspend automated recommendation delivery pending model review.", drift_detected,
            ),
            Policy(
                "staffing_shortage_policy", "If a staffing shortage is predicted above the configured threshold",
                "Notify staffing coordinator and initiate the shortage response plan.", staffing_shortage_predicted,
            ),
        ]
