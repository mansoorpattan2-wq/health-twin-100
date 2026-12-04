"""
Official UAC Domain Definitions, Schema Mapping, and Operational Boundaries.

This module establishes HealthTwin AI's adapted operational domain:
U.S. Department of Health and Human Services — Unaccompanied Alien Children
(UAC) Program aggregated care-load and placement-demand planning.

Design rules:
- Aggregated program-level counts only; strictly non-clinical and non-individual.
- Explicit separation between observed agency measures and derived proxies.
- No fabricated facility capacity, bed counts, or staffing ratios.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict


PROJECT_NAME = "HealthTwin AI"
OFFICIAL_PROJECT_TITLE = "Predictive Forecasting of Care Load & Placement Demand"
PROJECT_DOMAIN = (
    "U.S. Department of Health and Human Services — "
    "Unaccompanied Alien Children (UAC) Program"
)

EXPLICIT_NON_CLAIMS: list[str] = [
    "Must NOT diagnose children or infer clinical/medical conditions.",
    "Must NOT predict individual children's behavior, length of stay, or risk.",
    "Must NOT create individual child profiles or track personally identifiable data.",
    "Must NOT infer sensitive personal or demographic characteristics.",
    "Must NOT claim clinical outcomes or real HHS shelter bed/staffing shortages.",
]

# Exact raw CSV header -> canonical internal column name
UAC_COLUMN_MAP: dict[str, str] = {
    "Date": "date",
    "Children apprehended and placed in CBP custody*": "cbp_apprehensions",
    "Children in CBP custody": "cbp_custody_population",
    "Children transferred out of CBP custody": "cbp_transfers",
    "Children in HHS Care": "hhs_care_population",
    "Children discharged from HHS Care": "hhs_discharges",
}

CANONICAL_TO_RAW_COLUMN: dict[str, str] = {v: k for k, v in UAC_COLUMN_MAP.items()}

RAW_REQUIRED_COLUMNS: list[str] = list(UAC_COLUMN_MAP.keys())
CANONICAL_NUMERIC_COLUMNS: list[str] = [
    "cbp_apprehensions",
    "cbp_custody_population",
    "cbp_transfers",
    "hhs_care_population",
    "hhs_discharges",
]

# Official Phase 0.2 forecasting target set (all 5 modeled separately)
UAC_TARGET_NAMES: list[str] = [
    "hhs_care_population",
    "hhs_discharges",
    "cbp_custody_population",
    "cbp_transfers",
    "transfer_discharge_imbalance_proxy",
]


@dataclass(frozen=True)
class UACMetricSpec:
    """Metadata specification for an official UAC operational series or derived target."""

    canonical_name: str
    source_column: str
    display_name: str
    agency: str
    measure_type: str  # stock | flow | derived_proxy
    target_role: str  # primary_target | secondary_target | upstream_driver | derived_proxy
    unit: str
    is_derived: bool
    caveat: str

    def to_dict(self) -> dict:
        return asdict(self)


UAC_METRICS: dict[str, UACMetricSpec] = {
    "hhs_care_population": UACMetricSpec(
        canonical_name="hhs_care_population",
        source_column="Children in HHS Care",
        display_name="Children in HHS Care",
        agency="HHS",
        measure_type="stock",
        target_role="primary_target",
        unit="children",
        is_derived=False,
        caveat="Point-in-time aggregate HHS care load; source CSV uses comma-formatted integers.",
    ),
    "hhs_discharges": UACMetricSpec(
        canonical_name="hhs_discharges",
        source_column="Children discharged from HHS Care",
        display_name="Children Discharged from HHS Care",
        agency="HHS",
        measure_type="flow",
        target_role="primary_target",
        unit="children_per_reporting_day",
        is_derived=False,
        caveat="Aggregated sponsor placement/discharge demand per reported observation date.",
    ),
    "cbp_custody_population": UACMetricSpec(
        canonical_name="cbp_custody_population",
        source_column="Children in CBP custody",
        display_name="Children in CBP Custody",
        agency="CBP",
        measure_type="stock",
        target_role="secondary_target",
        unit="children",
        is_derived=False,
        caveat="Upstream CBP custody population prior to transfer or release.",
    ),
    "cbp_transfers": UACMetricSpec(
        canonical_name="cbp_transfers",
        source_column="Children transferred out of CBP custody",
        display_name="Children Transferred Out of CBP Custody",
        agency="CBP",
        measure_type="flow",
        target_role="secondary_target",
        unit="children_per_reporting_day",
        is_derived=False,
        caveat=(
            "Upstream CBP outflow activity; NOT identically equal to HHS inflows on a 1:1 daily "
            "accounting basis without reconciliation."
        ),
    ),
    "cbp_apprehensions": UACMetricSpec(
        canonical_name="cbp_apprehensions",
        source_column="Children apprehended and placed in CBP custody*",
        display_name="Children Apprehended & Placed in CBP Custody",
        agency="CBP",
        measure_type="flow",
        target_role="upstream_driver",
        unit="children_per_reporting_day",
        is_derived=False,
        caveat="Source header retains footnote asterisk (*); serves as earliest upstream intake driver.",
    ),
    "transfer_discharge_imbalance_proxy": UACMetricSpec(
        canonical_name="transfer_discharge_imbalance_proxy",
        source_column="Children transferred out of CBP custody - Children discharged from HHS Care",
        display_name="Transfer-Discharge Imbalance Proxy",
        agency="CBP/HHS",
        measure_type="derived_proxy",
        target_role="derived_proxy",
        unit="children_net_proxy_per_reporting_day",
        is_derived=True,
        caveat=(
            "Proxy defined as (cbp_transfers - hhs_discharges). Empirically on the 558 consecutive "
            "1-day observation steps, exact HHS population accounting delta(hhs_care_population) == "
            "proxy holds on only 18 rows (mean residual +67.71, corr=0.217). Do NOT treat as exact "
            "mass-balance identity."
        ),
    ),
}


def get_metric_spec(metric: str) -> UACMetricSpec:
    """Return UACMetricSpec for a canonical UAC metric name or raise KeyError."""
    if metric not in UAC_METRICS:
        raise KeyError(
            f"Unknown UAC metric '{metric}'. Valid UAC metrics: {sorted(UAC_METRICS.keys())}"
        )
    return UAC_METRICS[metric]
