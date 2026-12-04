"""Shared pytest fixtures for the ExplainX AI test suite."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from xgboost import XGBRegressor


@pytest.fixture
def feature_data() -> tuple[pd.DataFrame, pd.Series]:
    """A small synthetic feature matrix + target with a clear dominant feature,
    enough rows for bootstrap/permutation-based methods to run meaningfully."""
    rng = np.random.default_rng(3)
    n = 150
    X = pd.DataFrame({
        "feature_a": rng.normal(0, 1, n),
        "feature_b": rng.normal(0, 1, n),
        "feature_c": rng.normal(0, 1, n),
        "feature_d": rng.normal(0, 1, n),
    })
    y = pd.Series(3 * X["feature_a"] + 0.5 * X["feature_b"] + rng.normal(0, 0.3, n))
    return X, y


@pytest.fixture
def fitted_xgboost(feature_data):
    X, y = feature_data
    model = XGBRegressor(n_estimators=50, max_depth=3, random_state=42, verbosity=0)
    model.fit(X.values, y.values)
    return model
