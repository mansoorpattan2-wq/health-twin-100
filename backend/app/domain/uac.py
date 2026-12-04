"""Backend domain model for the U.S. HHS UAC operational forecasting domain."""

from __future__ import annotations

from dataclasses import asdict, dataclass

from src.uac.domain import (
    EXPLICIT_NON_CLAIMS,
    OFFICIAL_PROJECT_TITLE,
    PROJECT_DOMAIN,
    UAC_METRICS,
    UAC_TARGET_NAMES,
)


VALID_UAC_METRICS: set[str] = set(UAC_METRICS.keys())
VALID_UAC_TARGETS: set[str] = set(UAC_TARGET_NAMES)


@dataclass(frozen=True)
class UACDomainMetadata:
    project_name: str
    official_title: str
    application_domain: str
    targets: list[str]
    all_metrics: dict[str, dict]
    explicit_non_claims: list[str]
    official_capacity_known: bool
    official_staffing_known: bool

    def to_dict(self) -> dict:
        return asdict(self)


def build_uac_domain_metadata() -> UACDomainMetadata:
    return UACDomainMetadata(
        project_name="HealthTwin AI",
        official_title=OFFICIAL_PROJECT_TITLE,
        application_domain=PROJECT_DOMAIN,
        targets=list(UAC_TARGET_NAMES),
        all_metrics={k: v.to_dict() for k, v in UAC_METRICS.items()},
        explicit_non_claims=list(EXPLICIT_NON_CLAIMS),
        official_capacity_known=False,
        official_staffing_known=False,
    )
