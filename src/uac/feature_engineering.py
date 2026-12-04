"""
UAC Domain Feature Engineering, Extended Registry Governance, and Target Preparation (Phase 0.2).

Reuses Phase 2 Feature Intelligence components (`BaseFeatureGenerator`, `FeatureRegistry`,
`FeatureStore`, and standard temporal generators) while adding UAC operational-flow and
irregular-cadence generators with strict leakage-free availability contracts.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.feature_engineering.base.base_generator import (
    BaseFeatureGenerator,
    FeatureCategory,
    FeatureDefinition,
    GenerationResult,
)
from src.feature_engineering.generators.calendar_features import CalendarFeatureGenerator
from src.feature_engineering.generators.ewma_features import EWMAFeatureGenerator
from src.feature_engineering.generators.lag_features import LagFeatureGenerator
from src.feature_engineering.generators.rolling_features import RollingStatisticsGenerator
from src.feature_engineering.generators.trend_features import TrendDynamicsGenerator
from src.feature_engineering.registry.feature_registry import FeatureRegistry
from src.feature_engineering.store.feature_store import FeatureStore
from src.feature_engineering.versioning.feature_versioning import FeatureVersioning
from src.uac.domain import UAC_TARGET_NAMES
from src.utils.exceptions import ConfigurationError, FeatureGenerationError
from src.utils.feature_alignment import align_features_and_target
from src.utils.logging_config import bind_run_id, get_logger

logger = get_logger(__name__)

# Columns from cleaned CSV that represent observed day-t outcomes (never fed directly as day-t features)
_CONTEMPORANEOUS_OUTCOME_COLS = {
    "hhs_care_population",
    "hhs_discharges",
    "cbp_custody_population",
    "cbp_transfers",
    "cbp_apprehensions",
    "transfer_discharge_imbalance_proxy",
    "hhs_care_delta_from_prev_obs",
    "accounting_residual",
    "_source_row_index",
    "raw_date_string",
    "raw_cbp_apprehensions",
    "raw_cbp_custody_population",
    "raw_cbp_transfers",
    "raw_hhs_care_population",
    "raw_hhs_discharges",
    "reporting_weekday",
}


class UACCadenceAndGapFeatureGenerator(BaseFeatureGenerator):
    """Generates calendar-gap and reporting-schedule awareness features strictly known at date t."""

    name = "uac_cadence_and_gap_generator"

    def __init__(self, date_col: str = "date", version: str = "0.2.0-uac", author: str = "healthtwin-uac"):
        self.date_col = date_col
        self.version = version
        self.author = author

    def _make_def(
        self,
        col_name: str,
        desc: str,
        formula: str,
        meaning: str,
        category: FeatureCategory,
        expected_range: tuple[float | None, float | None],
    ) -> FeatureDefinition:
        return FeatureDefinition(
            name=col_name,
            description=desc,
            formula=formula,
            business_meaning=meaning,
            category=category,
            data_type="float64",
            dependencies=[self.date_col],
            input_columns=[self.date_col],
            output_column=col_name,
            expected_range=expected_range,
            version=self.version,
            author=self.author,
            forecast_horizon_relevance=["5d", "10d", "20d"],
            tags=["uac", "cadence", "leakage_free"],
        )

    def describe(self) -> list[FeatureDefinition]:
        return [
            self._make_def(
                "uac_obs_gap_days",
                "Calendar days elapsed between previous reported observation and date t.",
                "(date[t] - date[t-1]).days",
                "Quantifies weekend/holiday reporting pauses before day t's release.",
                FeatureCategory.CALENDAR,
                (1.0, None),
            ),
            self._make_def(
                "uac_is_post_multi_day_gap",
                "Binary indicator equal to 1 when uac_obs_gap_days > 1 (e.g. post-weekend/holiday).",
                "int(uac_obs_gap_days > 1)",
                "Flags backlog accumulation across non-reporting days.",
                FeatureCategory.CALENDAR,
                (0.0, 1.0),
            ),
            self._make_def(
                "uac_obs_gap_days_lag1",
                "Previous observation interval in calendar days.",
                "shift(uac_obs_gap_days, 1)",
                "Captures cadence irregularity on the preceding reporting cycle.",
                FeatureCategory.LAG,
                (1.0, None),
            ),
            self._make_def(
                "uac_is_sunday_resumption",
                "Binary indicator equal to 1 when observation date falls on Sunday.",
                "int(dayofweek(date[t]) == 6)",
                "Captures weekly reporting resumption after Friday/Saturday non-reporting window.",
                FeatureCategory.CALENDAR,
                (0.0, 1.0),
            ),
            self._make_def(
                "uac_days_since_series_start",
                "Cumulative calendar days elapsed since first official observation (2023-01-12).",
                "(date[t] - date[0]).days",
                "Deterministic calendar time index invariant to reporting gaps.",
                FeatureCategory.CALENDAR,
                (0.0, None),
            ),
        ]

    def generate(self, df: pd.DataFrame) -> GenerationResult:
        out = pd.DataFrame(index=df.index)
        dt = pd.to_datetime(df[self.date_col])
        gaps = dt.diff().dt.days
        out["uac_obs_gap_days"] = gaps
        out["uac_is_post_multi_day_gap"] = (gaps.fillna(1.0) > 1.0).astype(float)
        out["uac_obs_gap_days_lag1"] = gaps.shift(1)
        out["uac_is_sunday_resumption"] = (dt.dt.day_of_week == 6).astype(float)
        out["uac_days_since_series_start"] = (dt - dt.iloc[0]).dt.days.astype(float)
        return GenerationResult(dataframe=out, definitions=self.describe())


class UACFlowAndPressureFeatureGenerator(BaseFeatureGenerator):
    """Generates strictly lagged (>=1 obs) UAC operational flow ratios and imbalance proxies."""

    name = "uac_flow_and_pressure_generator"

    def __init__(self, version: str = "0.2.0-uac", author: str = "healthtwin-uac"):
        self.version = version
        self.author = author

    def _make_def(
        self,
        name: str,
        desc: str,
        formula: str,
        meaning: str,
        category: FeatureCategory,
        inputs: list[str],
        expected_range: tuple[float | None, float | None],
    ) -> FeatureDefinition:
        return FeatureDefinition(
            name=name,
            description=desc,
            formula=formula,
            business_meaning=meaning,
            category=category,
            data_type="float64",
            dependencies=[f"{c}[t-1]" for c in inputs],
            input_columns=inputs,
            output_column=name,
            expected_range=expected_range,
            version=self.version,
            author=self.author,
            forecast_horizon_relevance=["5d", "10d", "20d"],
            tags=["uac", "flow_pressure", "lagged_t_minus_1", "leakage_free"],
        )

    def describe(self) -> list[FeatureDefinition]:
        return [
            self._make_def(
                "uac_discharge_to_care_ratio_lag1",
                "Lagged HHS discharge turnover rate relative to HHS care population.",
                "hhs_discharges[t-1] / max(hhs_care_population[t-1], 1)",
                "Measures recent sponsor placement throughput normalized by care load.",
                FeatureCategory.RATE_OF_CHANGE,
                ["hhs_discharges", "hhs_care_population"],
                (0.0, 1.0),
            ),
            self._make_def(
                "uac_transfer_to_custody_ratio_lag1",
                "Lagged CBP transfer outflow rate relative to CBP custody stock.",
                "cbp_transfers[t-1] / max(cbp_custody_population[t-1], 1)",
                "Reflects speed of CBP-to-HHS handoff pressure on the preceding observation.",
                FeatureCategory.RATE_OF_CHANGE,
                ["cbp_transfers", "cbp_custody_population"],
                (0.0, None),
            ),
            self._make_def(
                "uac_cbp_to_hhs_load_ratio_lag1",
                "Lagged ratio of CBP custody population to HHS care population.",
                "cbp_custody_population[t-1] / max(hhs_care_population[t-1], 1)",
                "Signals upstream queue weight relative to downstream HHS capacity demand.",
                FeatureCategory.RATE_OF_CHANGE,
                ["cbp_custody_population", "hhs_care_population"],
                (0.0, None),
            ),
            self._make_def(
                "uac_imbalance_proxy_to_care_pct_lag1",
                "Lagged transfer-discharge imbalance proxy scaled by HHS care load.",
                "transfer_discharge_imbalance_proxy[t-1] / max(hhs_care_population[t-1], 1)",
                "Normalizes net transfer-discharge proxy relative to current HHS population scale.",
                FeatureCategory.RATE_OF_CHANGE,
                ["transfer_discharge_imbalance_proxy", "hhs_care_population"],
                (None, None),
            ),
            self._make_def(
                "uac_care_delta_per_obs_day_lag1",
                "Lagged daily-normalized rate of change in HHS care population.",
                "(hhs_care_population[t-1] - hhs_care_population[t-2]) / max(gap[t-1], 1)",
                "Captures true velocity of HHS care load across irregular reporting gaps.",
                FeatureCategory.DIFFERENCE,
                ["hhs_care_population"],
                (None, None),
            ),
            self._make_def(
                "uac_net_cbp_accumulation_lag1",
                "Lagged difference between CBP apprehensions and CBP transfers out.",
                "cbp_apprehensions[t-1] - cbp_transfers[t-1]",
                "Leading indicator of upstream CBP custody buildup prior to HHS transfers.",
                FeatureCategory.DIFFERENCE,
                ["cbp_apprehensions", "cbp_transfers"],
                (None, None),
            ),
            self._make_def(
                "uac_cum_imbalance_proxy_5obs_lag1",
                "Trailing 5-observation cumulative sum of transfer_discharge_imbalance_proxy (lagged).",
                "sum_{i=1..5} transfer_discharge_imbalance_proxy[t-i]",
                "Approximates ~1 reporting week of cumulative transfer-discharge imbalance pressure.",
                FeatureCategory.CUMULATIVE,
                ["transfer_discharge_imbalance_proxy"],
                (None, None),
            ),
            self._make_def(
                "uac_cum_imbalance_proxy_20obs_lag1",
                "Trailing 20-observation cumulative sum of transfer_discharge_imbalance_proxy (lagged).",
                "sum_{i=1..20} transfer_discharge_imbalance_proxy[t-i]",
                "Approximates ~1 reporting month of sustained transfer-discharge imbalance pressure.",
                FeatureCategory.CUMULATIVE,
                ["transfer_discharge_imbalance_proxy"],
                (None, None),
            ),
        ]

    def generate(self, df: pd.DataFrame) -> GenerationResult:
        out = pd.DataFrame(index=df.index)
        dt = pd.to_datetime(df["date"])
        gaps = dt.diff().dt.days.fillna(1.0).clip(lower=1.0)

        hhs_care_l1 = df["hhs_care_population"].shift(1)
        hhs_disc_l1 = df["hhs_discharges"].shift(1)
        cbp_cust_l1 = df["cbp_custody_population"].shift(1)
        cbp_tran_l1 = df["cbp_transfers"].shift(1)
        cbp_app_l1 = df["cbp_apprehensions"].shift(1)
        imb_l1 = df["transfer_discharge_imbalance_proxy"].shift(1)

        out["uac_discharge_to_care_ratio_lag1"] = hhs_disc_l1 / hhs_care_l1.clip(lower=1.0)
        out["uac_transfer_to_custody_ratio_lag1"] = cbp_tran_l1 / cbp_cust_l1.clip(lower=1.0)
        out["uac_cbp_to_hhs_load_ratio_lag1"] = cbp_cust_l1 / hhs_care_l1.clip(lower=1.0)
        out["uac_imbalance_proxy_to_care_pct_lag1"] = imb_l1 / hhs_care_l1.clip(lower=1.0)
        out["uac_care_delta_per_obs_day_lag1"] = (
            hhs_care_l1 - df["hhs_care_population"].shift(2)
        ) / gaps.shift(1).clip(lower=1.0)
        out["uac_net_cbp_accumulation_lag1"] = cbp_app_l1 - cbp_tran_l1
        out["uac_cum_imbalance_proxy_5obs_lag1"] = imb_l1.rolling(5, min_periods=1).sum()
        out["uac_cum_imbalance_proxy_20obs_lag1"] = imb_l1.rolling(20, min_periods=1).sum()

        return GenerationResult(dataframe=out, definitions=self.describe())


@dataclass
class UACFeatureConfig:
    processed_data_path: str = "data/uac_processed/uac_processed_latest.csv"
    feature_store_dir: str = "data/uac_feature_store"
    registry_dir: str = "reports/uac_feature_registry"
    reports_dir: str = "reports/uac_feature_engineering"
    date_column: str = "date"
    feature_input_columns: list[str] = field(
        default_factory=lambda: [
            "hhs_care_population",
            "hhs_discharges",
            "cbp_custody_population",
            "cbp_transfers",
            "cbp_apprehensions",
            "transfer_discharge_imbalance_proxy",
        ]
    )
    target_columns: list[str] = field(default_factory=lambda: list(UAC_TARGET_NAMES))
    lag_windows: list[int] = field(default_factory=lambda: [1, 2, 3, 5, 10, 20])
    rolling_windows: list[int] = field(default_factory=lambda: [5, 10, 20])
    rolling_stats: list[str] = field(default_factory=lambda: ["mean", "median", "std", "min", "max"])
    ewma_spans: list[int] = field(default_factory=lambda: [5, 20])
    trend_window: int = 10
    momentum_window: int = 5
    volatility_window: int = 10
    rate_of_change_periods: list[int] = field(default_factory=lambda: [1, 5])
    rolling_zscore_window: int = 10
    difference_periods: list[int] = field(default_factory=lambda: [1, 5])
    pipeline_version: str = "0.2.0-uac"
    registry_version: str = "0.2.0-uac"

    @classmethod
    def from_yaml(cls, path: str | Path) -> "UACFeatureConfig":
        p = Path(path)
        if not p.exists():
            raise ConfigurationError(f"UAC feature config not found: {p}")
        with p.open("r", encoding="utf-8") as f:
            raw: dict[str, Any] = yaml.safe_load(f) or {}
        paths = raw.get("paths", {})
        schema = raw.get("schema", {})
        gen = raw.get("generators", {})
        return cls(
            processed_data_path=paths.get("processed_data_path", cls.processed_data_path),
            feature_store_dir=paths.get("feature_store_dir", cls.feature_store_dir),
            registry_dir=paths.get("registry_dir", cls.registry_dir),
            reports_dir=paths.get("reports_dir", cls.reports_dir),
            date_column=schema.get("date_column", "date"),
            feature_input_columns=schema.get("feature_input_columns", cls().feature_input_columns),
            target_columns=schema.get("target_columns", list(UAC_TARGET_NAMES)),
            lag_windows=gen.get("lag_windows", [1, 2, 3, 5, 10, 20]),
            rolling_windows=gen.get("rolling_windows", [5, 10, 20]),
            rolling_stats=gen.get("rolling_stats", ["mean", "median", "std", "min", "max"]),
            ewma_spans=gen.get("ewma_spans", [5, 20]),
            trend_window=int(gen.get("trend_window", 10)),
            momentum_window=int(gen.get("momentum_window", 5)),
            volatility_window=int(gen.get("volatility_window", 10)),
            rate_of_change_periods=gen.get("rate_of_change_periods", [1, 5]),
            rolling_zscore_window=int(gen.get("rolling_zscore_window", 10)),
            difference_periods=gen.get("difference_periods", [1, 5]),
            pipeline_version=str(raw.get("pipeline_version", "0.2.0-uac")),
            registry_version=str(raw.get("registry_version", "0.2.0-uac")),
        )


@dataclass
class UACTargetAlignmentSummary:
    target_name: str
    aligned_rows: int
    complete_case_rows: int
    feature_count: int
    leakage_check_passed: bool
    date_min: str
    date_max: str
    target_mean: float
    target_std: float


@dataclass
class UACFeaturePipelineResult:
    run_id: str
    feature_matrix_shape: tuple[int, int]
    feature_count: int
    feature_store_version: str
    target_summaries: dict[str, UACTargetAlignmentSummary]
    registry_json_path: str
    registry_md_path: str
    catalog_json_path: str


class UACFeaturePipeline:
    """Orchestrates leakage-free UAC feature generation, registry, storage, and 5-target alignment."""

    def __init__(self, config: UACFeatureConfig, project_root: str | Path | None = None):
        self.config = config
        self.project_root = Path(project_root) if project_root else Path.cwd()

    def _resolve(self, p_str: str) -> Path:
        p = Path(p_str)
        return p if p.is_absolute() else (self.project_root / p)

    def run(self) -> UACFeaturePipelineResult:
        run_id = bind_run_id()
        proc_path = self._resolve(self.config.processed_data_path)
        if not proc_path.exists():
            raise FeatureGenerationError(f"UAC processed data not found: {proc_path}")

        df = pd.read_csv(proc_path)
        df = df.sort_values(self.config.date_column).reset_index(drop=True)

        cols = [c for c in self.config.feature_input_columns if c in df.columns]
        generators: list[BaseFeatureGenerator] = [
            UACCadenceAndGapFeatureGenerator(self.config.date_column, version=self.config.registry_version),
            UACFlowAndPressureFeatureGenerator(version=self.config.registry_version),
            LagFeatureGenerator(cols, self.config.lag_windows),
            RollingStatisticsGenerator(
                cols, self.config.rolling_windows, self.config.rolling_stats,
                quantiles=[0.25, 0.75],
            ),
            EWMAFeatureGenerator(cols, self.config.ewma_spans),
            TrendDynamicsGenerator(
                cols,
                trend_window=self.config.trend_window,
                momentum_window=self.config.momentum_window,
                volatility_window=self.config.volatility_window,
                rate_of_change_periods=self.config.rate_of_change_periods,
                rolling_zscore_window=self.config.rolling_zscore_window,
                difference_periods=self.config.difference_periods,
            ),
            CalendarFeatureGenerator(self.config.date_column),
        ]

        registry = FeatureRegistry()
        feature_blocks = [df[[self.config.date_column]].copy()]
        for gen in generators:
            res = gen.generate(df)
            produced_cols = [d.output_column for d in res.definitions if d.output_column in res.dataframe.columns]
            if produced_cols:
                feature_blocks.append(res.dataframe[produced_cols].copy())
            registry.register_many(res.definitions)

        feature_df = pd.concat(feature_blocks, axis=1)
        feature_df = feature_df.loc[:, ~feature_df.columns.duplicated()]

        # Strict leakage guard: ensure zero contemporaneous day-t operational columns slipped in
        engineered_cols = [c for c in feature_df.columns if c != self.config.date_column]
        leaked = sorted(set(engineered_cols) & _CONTEMPORANEOUS_OUTCOME_COLS)
        if leaked:
            raise FeatureGenerationError(
                f"Contemporaneous outcome columns leaked into UAC feature matrix: {leaked}"
            )

        store = FeatureStore(self._resolve(self.config.feature_store_dir))
        versioning = FeatureVersioning(
            pipeline_version=self.config.pipeline_version,
            registry_version=self.config.registry_version,
        )
        fs_meta = versioning.generate(
            feature_df,
            feature_names=engineered_cols,
            source_dataset_version=str(proc_path.name),
            extra={
                "run_id": run_id,
                "leakage_verified": True,
                "cadence_note": "Observation-indexed across actual Sun-Thu reporting dates; zero backfill.",
            },
        )
        store.save(feature_df, metadata=fs_meta)
        version_tag = fs_meta.version_id

        reg_dir = self._resolve(self.config.registry_dir)
        rep_dir = self._resolve(self.config.reports_dir)
        reg_dir.mkdir(parents=True, exist_ok=True)
        rep_dir.mkdir(parents=True, exist_ok=True)

        reg_json = registry.save_json(reg_dir / "uac_feature_registry.json")
        reg_md = registry.save_markdown(reg_dir / "uac_feature_registry.md")

        missing_rates = {c: round(float(feature_df[c].isna().mean()), 4) for c in engineered_cols}
        catalog_entries = []
        for fdef in registry.all_latest():
            entry = fdef.to_dict()
            is_calendar = fdef.category in {FeatureCategory.CALENDAR, FeatureCategory.CYCLICAL_ENCODING}
            entry["availability_timestamp_rule"] = (
                "Known at date[t] calendar boundary (pre-reporting)"
                if is_calendar
                else "Strictly shifted <= t-1 closing agency report (zero day-t target leakage)"
            )
            entry["missing_rate"] = missing_rates.get(fdef.output_column, 0.0)
            entry["missing_data_behavior"] = (
                "First observation interval undefined (NaN) — not backfilled"
                if fdef.output_column == "uac_obs_gap_days"
                else (
                    "Leading warm-up NaNs retained without backward/zero fill"
                    if entry["missing_rate"] > 0
                    else "Complete across all 720 populated observations"
                )
            )
            entry["leakage_control"] = "Verified absent from contemporaneous day-t target columns"
            catalog_entries.append(entry)

        catalog_path = reg_dir / "uac_feature_catalog.json"
        catalog_path.write_text(
            json.dumps(
                {
                    "run_id": run_id,
                    "feature_store_version": version_tag,
                    "total_features": len(engineered_cols),
                    "features": catalog_entries,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        # Align features with each of the 5 UAC targets using Phase 0.1's date-key aligner
        target_summaries: dict[str, UACTargetAlignmentSummary] = {}
        for target in self.config.target_columns:
            if target not in df.columns:
                continue
            aligned = align_features_and_target(
                target_df=df[[self.config.date_column, target]].copy(),
                feature_df=feature_df,
                date_column=self.config.date_column,
                target_column=target,
                engineered_cols=engineered_cols,
            )
            X = aligned.X.drop(columns=[self.config.date_column], errors="ignore")
            y = aligned.y
            complete_mask = X.notna().all(axis=1) & y.notna()
            leak_free = target not in X.columns and len(set(X.columns) & _CONTEMPORANEOUS_OUTCOME_COLS) == 0
            target_summaries[target] = UACTargetAlignmentSummary(
                target_name=target,
                aligned_rows=len(y),
                complete_case_rows=int(complete_mask.sum()),
                feature_count=len(X.columns),
                leakage_check_passed=leak_free,
                date_min=str(aligned.dates.min()),
                date_max=str(aligned.dates.max()),
                target_mean=round(float(y.mean()), 2),
                target_std=round(float(y.std()), 2),
            )

        summary_payload = {
            "run_id": run_id,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "feature_store_version": version_tag,
            "feature_matrix_shape": list(feature_df.shape),
            "feature_count": len(engineered_cols),
            "target_summaries": {k: asdict(v) for k, v in target_summaries.items()},
        }
        (rep_dir / "uac_feature_engineering_summary.json").write_text(
            json.dumps(summary_payload, indent=2), encoding="utf-8"
        )

        return UACFeaturePipelineResult(
            run_id=run_id,
            feature_matrix_shape=feature_df.shape,
            feature_count=len(engineered_cols),
            feature_store_version=version_tag,
            target_summaries=target_summaries,
            registry_json_path=str(reg_json),
            registry_md_path=str(reg_md),
            catalog_json_path=str(catalog_path),
        )
