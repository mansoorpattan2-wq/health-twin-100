"""
Hyperparameter Optimization (Module 6).

Design rationale
-----------------
Each tree-based model family (Random Forest, XGBoost, LightGBM, CatBoost)
is tuned against a single held-out validation split (the last
`validation_days` observations) rather than a full walk-forward loop
inside every trial — walk-forward-per-trial would multiply Optuna's
already-expensive search by the fold count, which is not a reasonable
runtime tradeoff for a benchmarking suite meant to run repeatedly. The
resulting best hyperparameters are then handed to the Validation Engine
(Module 5) for the real, leakage-free walk-forward evaluation that
produces the numbers used for champion selection — optimization and
final evaluation are deliberately different processes using the same
train/validation boundary discipline (no future leakage in either).

Optuna's `TPESampler` (its default) is used as-is rather than swapped for
a different sampler, since the trial budgets here (tens of trials, not
thousands) are exactly TPE's designed regime.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np
import optuna
import pandas as pd
from catboost import CatBoostRegressor
from lightgbm import LGBMRegressor
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor

from src.benchmarking.configuration.benchmark_config import OptunaSettings
from src.utils.exceptions import OptimizationError
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)

optuna.logging.set_verbosity(optuna.logging.WARNING)  # keep Optuna's own trial-by-trial spam out of our structured logs


@dataclass
class OptimizationResult:
    model_name: str
    best_params: dict
    best_score_mae: float
    n_trials: int
    runtime_seconds: float
    optimization_history: list[float]  # best-so-far MAE after each trial

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "best_params": self.best_params,
            "best_score_mae": round(self.best_score_mae, 4),
            "n_trials": self.n_trials,
            "runtime_seconds": round(self.runtime_seconds, 3),
            "optimization_history": [round(v, 4) for v in self.optimization_history],
        }


class OptunaOptimizer:
    """Runs Optuna hyperparameter search for each supported tree-based model family."""

    def __init__(self, settings: OptunaSettings, validation_days: int = 30):
        self.settings = settings
        self.validation_days = validation_days

    def _split(self, y: pd.Series, X: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, pd.Series]:
        cutoff = len(y) - self.validation_days
        if cutoff < 30:
            raise OptimizationError(f"Insufficient data for optimization holdout: {len(y)} rows, need >= {30 + self.validation_days}")
        X_aligned = X.loc[y.index].fillna(X.median(numeric_only=True))
        return X_aligned.iloc[:cutoff], y.iloc[:cutoff], X_aligned.iloc[cutoff:], y.iloc[cutoff:]

    def _run_study(self, model_name: str, objective) -> OptimizationResult:
        with StageTimer(logger, f"optuna_optimization_{model_name}") as timer:
            start = time.perf_counter()
            study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=self.settings.random_state))
            history = []

            def tracked_objective(trial):
                score = objective(trial)
                history.append(min(history[-1], score) if history else score)
                return score

            study.optimize(tracked_objective, n_trials=self.settings.n_trials, timeout=self.settings.timeout_seconds)
            runtime = time.perf_counter() - start
            timer.rows_processed = self.settings.n_trials
            return OptimizationResult(
                model_name=model_name, best_params=study.best_params, best_score_mae=study.best_value,
                n_trials=len(study.trials), runtime_seconds=runtime, optimization_history=history,
            )

    def optimize_random_forest(self, y: pd.Series, X: pd.DataFrame) -> OptimizationResult:
        X_train, y_train, X_val, y_val = self._split(y, X)

        def objective(trial):
            params = {
                "n_estimators": trial.suggest_int("n_estimators", 50, 200),
                "max_depth": trial.suggest_int("max_depth", 3, 15),
                "min_samples_leaf": trial.suggest_int("min_samples_leaf", 1, 10),
            }
            model = RandomForestRegressor(random_state=self.settings.random_state, n_jobs=-1, **params)
            model.fit(X_train.values, y_train.values)
            preds = model.predict(X_val.values)
            return float(np.mean(np.abs(y_val.values - preds)))

        return self._run_study("random_forest", objective)

    def optimize_xgboost(self, y: pd.Series, X: pd.DataFrame) -> OptimizationResult:
        X_train, y_train, X_val, y_val = self._split(y, X)

        def objective(trial):
            params = {
                "n_estimators": trial.suggest_int("n_estimators", 50, 200),
                "max_depth": trial.suggest_int("max_depth", 3, 10),
                "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
                "subsample": trial.suggest_float("subsample", 0.6, 1.0),
            }
            model = XGBRegressor(random_state=self.settings.random_state, verbosity=0, n_jobs=-1, **params)
            model.fit(X_train.values, y_train.values)
            preds = model.predict(X_val.values)
            return float(np.mean(np.abs(y_val.values - preds)))

        return self._run_study("xgboost", objective)

    def optimize_lightgbm(self, y: pd.Series, X: pd.DataFrame) -> OptimizationResult:
        X_train, y_train, X_val, y_val = self._split(y, X)

        def objective(trial):
            params = {
                "n_estimators": trial.suggest_int("n_estimators", 50, 200),
                "num_leaves": trial.suggest_int("num_leaves", 7, 63),
                "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
            }
            model = LGBMRegressor(random_state=self.settings.random_state, verbosity=-1, n_jobs=-1, **params)
            model.fit(X_train.values, y_train.values)
            preds = model.predict(X_val.values)
            return float(np.mean(np.abs(y_val.values - preds)))

        return self._run_study("lightgbm", objective)

    def optimize_catboost(self, y: pd.Series, X: pd.DataFrame) -> OptimizationResult:
        X_train, y_train, X_val, y_val = self._split(y, X)

        def objective(trial):
            params = {
                "iterations": trial.suggest_int("iterations", 50, 200),
                "depth": trial.suggest_int("depth", 3, 10),
                "learning_rate": trial.suggest_float("learning_rate", 0.01, 0.3, log=True),
            }
            model = CatBoostRegressor(random_state=self.settings.random_state, verbose=False, **params)
            model.fit(X_train.values, y_train.values)
            preds = model.predict(X_val.values)
            return float(np.mean(np.abs(y_val.values - preds)))

        return self._run_study("catboost", objective)
