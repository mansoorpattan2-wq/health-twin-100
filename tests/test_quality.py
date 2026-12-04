"""Unit tests for the data quality scoring engine."""

from __future__ import annotations

import numpy as np

from src.quality.quality import DataQualityEngine
from src.validation.validation import DataValidator


def test_clean_data_scores_highly(schema_config, validation_config, quality_config, clean_dataframe):
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(clean_dataframe)
    engine = DataQualityEngine(schema_config, quality_config)
    quality_report = engine.score(clean_dataframe, report)
    assert quality_report.overall_score >= 0.90
    assert quality_report.subscores["completeness"] == 1.0


def test_dirty_data_scores_lower(schema_config, validation_config, quality_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[0:5, "admissions"] = np.nan  # meaningful nulls
    df.loc[0, "admissions"] = -1  # will be seen as null before this line matters; use separate row
    df.loc[6, "admissions"] = -1  # negative count (invalid)

    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    engine = DataQualityEngine(schema_config, quality_config)
    quality_report = engine.score(df, report)

    assert quality_report.overall_score < 1.0
    assert quality_report.subscores["completeness"] < 1.0


def test_quality_score_weights_sum_reasonably(schema_config, validation_config, quality_config, clean_dataframe):
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(clean_dataframe)
    engine = DataQualityEngine(schema_config, quality_config)
    quality_report = engine.score(clean_dataframe, report)
    # overall score must be a weighted average, so it must lie within [0, 1]
    assert 0.0 <= quality_report.overall_score <= 1.0


def test_recommendations_present_when_score_low(schema_config, validation_config, quality_config, clean_dataframe):
    df = clean_dataframe.copy()
    df.loc[0:10, "admissions"] = np.nan  # 11/20 = 55% nulls — very dirty
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(df)
    engine = DataQualityEngine(schema_config, quality_config)
    quality_report = engine.score(df, report)
    assert len(quality_report.recommendations) > 0
    assert len(quality_report.warnings) > 0


def test_quality_report_markdown_and_dict(schema_config, validation_config, quality_config, clean_dataframe):
    validator = DataValidator(schema_config, validation_config)
    report = validator.validate(clean_dataframe)
    engine = DataQualityEngine(schema_config, quality_config)
    quality_report = engine.score(clean_dataframe, report)
    assert "Data Quality Report" in quality_report.to_markdown()
    assert "overall_score" in quality_report.to_dict()
