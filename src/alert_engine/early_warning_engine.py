"""
Early Warning Engine (Module 4).

Design rationale
-----------------
Every alert type here is a rule with an explicit trigger condition sourced
from a concrete number already computed elsewhere (a forecast, Phase 5's
trust/drift reports, Phase 1/3's data quality scores) — the engine
performs no independent analysis, only threshold evaluation, which is
what makes every alert traceable to its evidence by construction (an
alert dataclass with no evidence field would be a design bug, not a
missing feature).

Alerts are emitted independently per condition rather than deduplicated
into one summary alert, since an operations manager scanning a list
needs to see "surge detected" and "high uncertainty" as two distinct,
independently actionable facts even if they happen to co-occur this week.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from src.decision_engine.configuration.decision_config import AlertSettings
from src.decision_engine.forecast_generator import MetricForecast
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class Alert:
    alert_type: str
    severity: AlertSeverity
    message: str
    evidence: dict
    recommended_action: str

    def to_dict(self) -> dict:
        return {
            "alert_type": self.alert_type, "severity": self.severity.value, "message": self.message,
            "evidence": self.evidence, "recommended_action": self.recommended_action,
        }

    def to_markdown(self) -> str:
        icon = {"info": "ℹ️", "warning": "⚠️", "critical": "🚨"}[self.severity.value]
        return f"{icon} **[{self.severity.value.upper()}] {self.alert_type}**: {self.message} — *Action: {self.recommended_action}*"


class EarlyWarningEngine:
    """Generates evidence-linked proactive alerts from forecast, drift, trust, and data-quality signals."""

    def __init__(self, settings: AlertSettings):
        self.settings = settings

    def generate(
        self, admissions_forecast: MetricForecast, discharges_forecast: MetricForecast,
        capacity_status: str, expected_stress_days: list[str], trust_score: float,
        prediction_drift_severity: str, feature_drift_count: int, data_quality_score: float,
    ) -> list[Alert]:
        with StageTimer(logger, "early_warning_engine") as timer:
            alerts: list[Alert] = []

            if expected_stress_days:
                alerts.append(self._capacity_stress_alert(expected_stress_days, capacity_status))

            surge_alert = self._surge_alert(admissions_forecast)
            if surge_alert:
                alerts.append(surge_alert)

            slowdown_alert = self._discharge_slowdown_alert(discharges_forecast)
            if slowdown_alert:
                alerts.append(slowdown_alert)

            uncertainty_alert = self._uncertainty_alert(admissions_forecast)
            if uncertainty_alert:
                alerts.append(uncertainty_alert)

            if data_quality_score < 0.80:
                alerts.append(self._data_quality_alert(data_quality_score))

            if feature_drift_count > 0:
                alerts.append(self._feature_drift_alert(feature_drift_count))

            if prediction_drift_severity == "significant":
                alerts.append(self._prediction_drift_alert(prediction_drift_severity))

            if trust_score < self.settings.trust_decline_threshold:
                alerts.append(self._trust_decline_alert(trust_score))

            timer.rows_processed = len(alerts)
            return alerts

    def _capacity_stress_alert(self, stress_days: list[str], status: str) -> Alert:
        severity = AlertSeverity.CRITICAL if status == "critical" else AlertSeverity.WARNING
        return Alert(
            alert_type="capacity_stress_expected", severity=severity,
            message=f"Capacity stress expected on {len(stress_days)} day(s) within the forecast horizon: {', '.join(stress_days[:3])}{'...' if len(stress_days) > 3 else ''}",
            evidence={"stress_days": stress_days, "status": status},
            recommended_action="Review staffing plan and consider activating overflow protocols ahead of the flagged date(s).",
        )

    def _surge_alert(self, forecast: MetricForecast) -> Alert | None:
        peak = max(forecast.point_forecast)
        relative_increase = (peak - forecast.historical_mean) / (forecast.historical_mean + 1e-6)
        if relative_increase < self.settings.surge_relative_threshold:
            return None
        peak_date = forecast.dates[forecast.point_forecast.index(peak)]
        return Alert(
            alert_type="admission_surge_detected", severity=AlertSeverity.WARNING,
            message=f"Admissions forecast to rise {relative_increase:.1%} above historical average, peaking at {peak:.1f} on {peak_date}.",
            evidence={"relative_increase": round(relative_increase, 4), "peak_date": peak_date, "historical_mean": round(forecast.historical_mean, 2)},
            recommended_action="Verify staffing coverage for the peak date; consider pre-positioning additional resources.",
        )

    def _discharge_slowdown_alert(self, forecast: MetricForecast) -> Alert | None:
        trough = min(forecast.point_forecast)
        relative_change = (trough - forecast.historical_mean) / (forecast.historical_mean + 1e-6)
        if relative_change > self.settings.slowdown_relative_threshold:
            return None
        trough_date = forecast.dates[forecast.point_forecast.index(trough)]
        return Alert(
            alert_type="discharge_slowdown_detected", severity=AlertSeverity.WARNING,
            message=f"Discharges forecast to fall {abs(relative_change):.1%} below historical average around {trough_date}, which will compound any admission surge.",
            evidence={"relative_change": round(relative_change, 4), "trough_date": trough_date},
            recommended_action="Review discharge planning workflows for bottlenecks around the flagged date.",
        )

    def _uncertainty_alert(self, forecast: MetricForecast) -> Alert | None:
        avg_point = sum(forecast.point_forecast) / len(forecast.point_forecast)
        avg_width = sum(u - l for u, l in zip(forecast.upper_bound, forecast.lower_bound)) / len(forecast.point_forecast)
        relative_width = avg_width / (abs(avg_point) + 1e-6)
        if relative_width < self.settings.high_uncertainty_relative_width:
            return None
        return Alert(
            alert_type="high_prediction_uncertainty", severity=AlertSeverity.INFO,
            message=f"Forecast confidence interval width is {relative_width:.1%} of the point forecast — wider than usual.",
            evidence={"relative_interval_width": round(relative_width, 4)},
            recommended_action="Treat point forecasts as directional; widen planning safety margins for this horizon.",
        )

    def _data_quality_alert(self, score: float) -> Alert:
        return Alert(
            alert_type="data_quality_degradation", severity=AlertSeverity.WARNING,
            message=f"Upstream data quality score is {score:.1%}, below the comfortable threshold.",
            evidence={"data_quality_score": round(score, 4)},
            recommended_action="Review Phase 1 validation/quality reports for the source dataset before relying heavily on this forecast.",
        )

    def _feature_drift_alert(self, n_significant: int) -> Alert:
        return Alert(
            alert_type="feature_drift_detected", severity=AlertSeverity.WARNING,
            message=f"{n_significant} feature(s) show significant distributional drift versus earlier history.",
            evidence={"n_significant_feature_drifts": n_significant},
            recommended_action="Review Phase 5's drift report; consider retraining the champion/challenger models.",
        )

    def _prediction_drift_alert(self, severity: str) -> Alert:
        return Alert(
            alert_type="prediction_drift_detected", severity=AlertSeverity.CRITICAL,
            message="Model output distribution has shifted significantly between early and late history.",
            evidence={"prediction_drift_severity": severity},
            recommended_action="Schedule a model review; do not increase reliance on this forecast until reviewed.",
        )

    def _trust_decline_alert(self, trust_score: float) -> Alert:
        return Alert(
            alert_type="trust_score_decline", severity=AlertSeverity.WARNING,
            message=f"Trust Score ({trust_score:.0f}/100) has fallen below the configured floor ({self.settings.trust_decline_threshold:.0f}).",
            evidence={"trust_score": round(trust_score, 2)},
            recommended_action="Review Phase 5's Trust Engine warnings before acting on this model's recommendations.",
        )
