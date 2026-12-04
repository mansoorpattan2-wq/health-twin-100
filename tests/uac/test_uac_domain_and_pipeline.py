"""Comprehensive tests for UAC domain adaptation, data engineering, features, leakage, and research."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.uac.data_engineering import (
    UACDataIngestionPipeline,
    UACDataPipeline,
    UACDataPreprocessor,
    UACDataValidator,
    UACPipelineConfig,
)
from src.uac.domain import (
    EXPLICIT_NON_CLAIMS,
    UAC_METRICS,
    UAC_TARGET_NAMES,
    get_metric_spec,
)
from src.uac.feature_engineering import (
    UACCadenceAndGapFeatureGenerator,
    UACFeatureConfig,
    UACFeaturePipeline,
    UACFlowAndPressureFeatureGenerator,
)
from src.utils.exceptions import (
    DataValidationError,
    PreprocessingError,
    SchemaValidationError,
)


def _write_synthetic_uac_csv(path: Path, rows: list[dict[str, str]], add_blank_rows: int = 5) -> Path:
    cols = [
        "Date",
        "Children apprehended and placed in CBP custody*",
        "Children in CBP custody",
        "Children transferred out of CBP custody",
        "Children in HHS Care",
        "Children discharged from HHS Care",
    ]
    df = pd.DataFrame(rows, columns=cols)
    if add_blank_rows > 0:
        blanks = pd.DataFrame([{c: "" for c in cols} for _ in range(add_blank_rows)])
        df = pd.concat([df, blanks], ignore_index=True)
    df.to_csv(path, index=False)
    return path


def _sample_uac_rows(n_obs: int = 40) -> list[dict[str, str]]:
    """Build Sun-Thu chronological dates (skipping Fri/Sat) stored newest-first with comma numbers."""
    dates = pd.date_range("2025-01-05", periods=n_obs * 2, freq="D")
    sun_thu = [d for d in dates if d.day_of_week in {0, 1, 2, 3, 6}][:n_obs]
    rows = []
    for i, dt in enumerate(reversed(sun_thu)):
        hhs_care = 2400 + (len(sun_thu) - i) * 5
        rows.append(
            {
                "Date": dt.strftime("%B %d, %Y"),
                "Children apprehended and placed in CBP custody*": str(25 + (i % 7)),
                "Children in CBP custody": str(100 + (i % 15)),
                "Children transferred out of CBP custody": str(20 + (i % 5)),
                "Children in HHS Care": f"{hhs_care:,}",
                "Children discharged from HHS Care": str(15 + (i % 6)),
            }
        )
    return rows


def test_uac_domain_specs_and_non_claims():
    assert len(UAC_TARGET_NAMES) == 5
    assert "transfer_discharge_imbalance_proxy" in UAC_TARGET_NAMES
    assert "hhs_care_population" in UAC_METRICS
    assert get_metric_spec("transfer_discharge_imbalance_proxy").is_derived is True
    assert len(EXPLICIT_NON_CLAIMS) >= 5


def test_blank_rows_removed_with_audit_and_comma_parsing(tmp_path):
    csv_path = _write_synthetic_uac_csv(tmp_path / "uac.csv", _sample_uac_rows(25), add_blank_rows=8)
    cfg = UACPipelineConfig(
        raw_data_path=str(csv_path),
        processed_output_dir=str(tmp_path / "proc"),
        reports_output_dir=str(tmp_path / "rep"),
    )
    res = UACDataPipeline(cfg, project_root=tmp_path).run()

    assert res.quality_report.structural_summary["raw_row_count"] == 33
    assert res.quality_report.preprocessing_audit["blank_rows_removed"] == 8
    assert len(res.clean_df) == 25
    # Verify ascending chronological sort despite descending CSV input
    dates = pd.to_datetime(res.clean_df["date"])
    assert dates.is_monotonic_increasing
    # Verify comma string was parsed cleanly AND raw preserved
    assert res.clean_df["hhs_care_population"].dtype.kind in {"i", "u"}
    assert res.clean_df["raw_hhs_care_population"].str.contains(",").all()


def test_missing_calendar_days_not_zero_filled_or_interpolated(tmp_path):
    csv_path = _write_synthetic_uac_csv(tmp_path / "uac.csv", _sample_uac_rows(20), add_blank_rows=0)
    cfg = UACPipelineConfig(
        raw_data_path=str(csv_path),
        processed_output_dir=str(tmp_path / "proc"),
        reports_output_dir=str(tmp_path / "rep"),
    )
    res = UACDataPipeline(cfg, project_root=tmp_path).run()
    # 20 Sun-Thu observations cover ~4 weeks (~26-28 calendar days) -> >0 multi-day gaps!
    assert (res.clean_df["observation_gap_days"].dropna() > 1).any()
    assert len(res.clean_df) == 20
    assert res.quality_report.preprocessing_audit["zero_filled_missing_dates"] is False
    assert res.quality_report.preprocessing_audit["interpolated_missing_dates"] is False
    assert res.quality_report.preprocessing_audit["forward_fill_variables" if False else "forward_filled_variables"] is False


def test_cadence_policy_blocks_unsafe_imputation(tmp_path):
    cfg = UACPipelineConfig(raw_data_path=str(tmp_path / "x.csv"), zero_fill_missing_dates=True)
    with pytest.raises(PreprocessingError):
        UACDataPreprocessor(cfg)

    cfg2 = UACPipelineConfig(raw_data_path=str(tmp_path / "x.csv"), blind_interpolation=True)
    with pytest.raises(PreprocessingError):
        UACDataPreprocessor(cfg2)


def test_invalid_date_rejected_never_coerced(tmp_path):
    rows = _sample_uac_rows(10)
    rows[3]["Date"] = "NOT_A_DATE"
    csv_path = _write_synthetic_uac_csv(tmp_path / "bad_date.csv", rows, add_blank_rows=0)
    ing = UACDataIngestionPipeline().ingest(csv_path)
    val = UACDataValidator().validate(ing.populated_raw_df)
    assert val.passed is False
    assert val.invalid_date_count == 1
    cfg = UACPipelineConfig(raw_data_path=str(csv_path))
    with pytest.raises(DataValidationError):
        UACDataPreprocessor(cfg).preprocess(ing, val)


def test_negative_count_rejected_never_replaced(tmp_path):
    rows = _sample_uac_rows(10)
    rows[2]["Children discharged from HHS Care"] = "-5"
    csv_path = _write_synthetic_uac_csv(tmp_path / "neg.csv", rows, add_blank_rows=0)
    ing = UACDataIngestionPipeline().ingest(csv_path)
    val = UACDataValidator(allow_negative_counts=False).validate(ing.populated_raw_df)
    assert val.passed is False
    assert val.negative_value_counts["hhs_discharges"] == 1
    with pytest.raises(DataValidationError):
        UACDataPreprocessor(UACPipelineConfig(raw_data_path=str(csv_path))).preprocess(ing, val)


def test_duplicate_dates_respect_duplicate_check_columns(tmp_path):
    rows = _sample_uac_rows(10)
    rows.append(dict(rows[0]))  # exact duplicate date
    csv_path = _write_synthetic_uac_csv(tmp_path / "dup.csv", rows, add_blank_rows=0)
    cfg = UACPipelineConfig(
        raw_data_path=str(csv_path),
        processed_output_dir=str(tmp_path / "proc"),
        reports_output_dir=str(tmp_path / "rep"),
        duplicate_check_columns=["date"],
    )
    res = UACDataPipeline(cfg, project_root=tmp_path).run()
    assert res.quality_report.validation_summary["duplicate_date_count"] == 1
    assert res.quality_report.preprocessing_audit["duplicate_rows_removed"] == 1
    assert len(res.clean_df) == 10


def test_missing_required_column_raises_schema_error(tmp_path):
    bad = pd.DataFrame([{"Date": "January 12, 2023", "Wrong": "10"}])
    p = tmp_path / "bad_schema.csv"
    bad.to_csv(p, index=False)
    with pytest.raises(SchemaValidationError):
        UACDataIngestionPipeline().ingest(p)


def test_imbalance_proxy_and_accounting_residual(tmp_path):
    rows = _sample_uac_rows(15)
    csv_path = _write_synthetic_uac_csv(tmp_path / "uac.csv", rows, add_blank_rows=0)
    cfg = UACPipelineConfig(
        raw_data_path=str(csv_path),
        processed_output_dir=str(tmp_path / "proc"),
        reports_output_dir=str(tmp_path / "rep"),
    )
    res = UACDataPipeline(cfg, project_root=tmp_path).run()
    df = res.clean_df
    assert (
        df["transfer_discharge_imbalance_proxy"] == df["cbp_transfers"] - df["hhs_discharges"]
    ).all()
    acct = res.quality_report.validation_summary["accounting_summary"]
    assert acct["one_day_step_count"] > 0
    assert "proxy" in acct["interpretation"].lower()


def test_uac_feature_engineering_leakage_free_and_five_targets(tmp_path):
    rows = _sample_uac_rows(45)
    csv_path = _write_synthetic_uac_csv(tmp_path / "uac.csv", rows, add_blank_rows=2)
    de_cfg = UACPipelineConfig(
        raw_data_path=str(csv_path),
        processed_output_dir=str(tmp_path / "proc"),
        reports_output_dir=str(tmp_path / "rep"),
    )
    de_res = UACDataPipeline(de_cfg, project_root=tmp_path).run()

    fe_cfg = UACFeatureConfig(
        processed_data_path=de_res.processed_path,
        feature_store_dir=str(tmp_path / "fs"),
        registry_dir=str(tmp_path / "reg"),
        reports_dir=str(tmp_path / "frep"),
    )
    fe_res = UACFeaturePipeline(fe_cfg, project_root=tmp_path).run()

    assert set(fe_res.target_summaries.keys()) == set(UAC_TARGET_NAMES)
    for t_name, summary in fe_res.target_summaries.items():
        assert summary.aligned_rows == 45
        assert summary.leakage_check_passed is True, f"Leakage detected for {t_name}"
        assert summary.complete_case_rows > 0

    catalog = json.loads(Path(fe_res.catalog_json_path).read_text(encoding="utf-8"))
    assert catalog["total_features"] == fe_res.feature_count
    sample_entry = catalog["features"][0]
    assert "availability_timestamp_rule" in sample_entry
    assert "missing_data_behavior" in sample_entry
    assert "leakage_control" in sample_entry


def test_flow_generator_strict_shift_prevents_day_t_leakage(tmp_path):
    rows = _sample_uac_rows(15)
    csv_path = _write_synthetic_uac_csv(tmp_path / "uac.csv", rows, add_blank_rows=0)
    de_cfg = UACPipelineConfig(
        raw_data_path=str(csv_path),
        processed_output_dir=str(tmp_path / "proc"),
        reports_output_dir=str(tmp_path / "rep"),
    )
    df = UACDataPipeline(de_cfg, project_root=tmp_path).run().clean_df
    df_perturbed = df.copy()
    # Mutate ONLY the last row's day-t counts; row[-1] features in strictly shifted generators must NOT change!
    df_perturbed.loc[df_perturbed.index[-1], "hhs_care_population"] = 999999
    df_perturbed.loc[df_perturbed.index[-1], "cbp_transfers"] = 88888
    df_perturbed.loc[df_perturbed.index[-1], "hhs_discharges"] = 77777
    df_perturbed.loc[df_perturbed.index[-1], "transfer_discharge_imbalance_proxy"] = 11111

    gen1 = UACFlowAndPressureFeatureGenerator().generate(df).dataframe
    gen2 = UACFlowAndPressureFeatureGenerator().generate(df_perturbed).dataframe
    pd.testing.assert_series_equal(gen1.iloc[-1], gen2.iloc[-1])

    # Cadence generator only inspects date column -> unaffected by count mutation
    cad1 = UACCadenceAndGapFeatureGenerator().generate(df).dataframe
    cad2 = UACCadenceAndGapFeatureGenerator().generate(df_perturbed).dataframe
    pd.testing.assert_frame_equal(cad1, cad2)
