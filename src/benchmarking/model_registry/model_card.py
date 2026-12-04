"""
Model Governance — Model Cards (Module 10).

Design rationale
-----------------
Model Cards are generated directly from each model's `ModelValidationResult`
(Module 5) and `get_params()` output — never hand-written separately — so
a card can never claim an evaluation result the Validation Engine didn't
actually produce. This mirrors the "documentation generated from ground
truth, not maintained by hand" principle already used for Phase 2's
Feature Registry/Documentation and Phase 3's Research Report.

Every card explicitly states the training data and evaluation scope
(which dataset/feature version, which horizons) so a reader downstream —
an auditor, a new team member, a deployment reviewer — knows exactly what
evidence backs the model without re-deriving it from raw benchmark JSON.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from src.benchmarking.validation.walk_forward import ModelValidationResult
from src.utils.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class ModelCard:
    model_name: str
    category: str
    purpose: str
    architecture_summary: str
    training_data_summary: str
    evaluation_summary: str
    strengths: list[str]
    limitations: list[str]
    deployment_recommendation: str

    def to_markdown(self) -> str:
        return "\n".join([
            f"# Model Card — {self.model_name}",
            "",
            f"**Category:** {self.category}",
            "",
            "## Purpose", "", self.purpose, "",
            "## Architecture", "", self.architecture_summary, "",
            "## Training Data", "", self.training_data_summary, "",
            "## Evaluation Metrics", "", self.evaluation_summary, "",
            "## Strengths", "",
            *[f"- {s}" for s in self.strengths], "",
            "## Limitations", "",
            *[f"- {l}" for l in self.limitations], "",
            "## Deployment Recommendation", "", self.deployment_recommendation, "",
        ])

    def to_dict(self) -> dict:
        return self.__dict__.copy()


class ModelCardGenerator:
    """Generates a Model Card from a model's validation result, params, and provenance metadata."""

    _ARCHITECTURE_SUMMARIES = {
        "last_value": "Persists the most recent observed value forward for every forecast step.",
        "seasonal_naive": "Repeats the value observed exactly one seasonal period earlier.",
        "moving_average": "Forecasts the mean of the trailing window of observations.",
        "drift": "Linearly extrapolates the average historical rate of change.",
        "arima": "Autoregressive Integrated Moving Average — linear model on the (differenced) series' own lags and past errors.",
        "sarima": "ARIMA extended with a seasonal autoregressive/moving-average component at the detected period.",
        "ets": "Holt-Winters exponential smoothing — recency-weighted level/trend/seasonal decomposition.",
        "linear_regression": "Ridge-regularized linear regression on Phase 2's engineered feature set.",
        "random_forest": "Bagged ensemble of decision trees over Phase 2's engineered feature set.",
        "xgboost": "Gradient-boosted decision tree ensemble (XGBoost) over Phase 2's engineered feature set.",
        "lightgbm": "Gradient-boosted decision tree ensemble (LightGBM, leaf-wise growth) over Phase 2's engineered feature set.",
        "catboost": "Gradient-boosted decision tree ensemble (CatBoost, ordered boosting) over Phase 2's engineered feature set.",
    }

    def generate(
        self,
        result: ModelValidationResult,
        params: dict,
        dataset_version: str,
        feature_version: str,
        is_champion: bool,
    ) -> ModelCard:
        best_horizon = min(result.horizon_results.keys()) if result.horizon_results else None
        eval_lines = []
        for h, hr in sorted(result.horizon_results.items()):
            m = hr.metrics
            mape_str = f"{m.mape:.1f}%" if m.mape is not None else f"N/A ({m.mape_unreliable_reason})"
            eval_lines.append(
                f"- **{h}-day horizon:** MAE={m.mae:.3f}, RMSE={m.rmse:.3f}, sMAPE={m.smape:.1f}%, "
                f"MAPE={mape_str}, stability(CV)={hr.prediction_stability:.3f}, folds={hr.n_folds}"
            )

        strengths, limitations = self._strengths_and_limitations(result)
        deployment_rec = self._deployment_recommendation(result, is_champion)

        return ModelCard(
            model_name=result.model_name,
            category=result.category,
            purpose=f"Forecast operational demand metrics at {', '.join(str(h) for h in result.horizon_results)}-day horizon(s) as part of the HealthTwin AI Forecast Benchmark Suite.",
            architecture_summary=self._ARCHITECTURE_SUMMARIES.get(result.model_name, "See source implementation.") + f"\n\nHyperparameters: `{params}`",
            training_data_summary=(
                f"Trained via walk-forward validation ({result.n_folds_succeeded}/{result.n_folds_attempted} folds succeeded) "
                f"on Phase 1 processed dataset version `{dataset_version}`" +
                (f" and Phase 2 feature set version `{feature_version}`" if result.category == "machine_learning" else "") + "."
            ),
            evaluation_summary="\n".join(eval_lines) if eval_lines else "No successful evaluation folds.",
            strengths=strengths,
            limitations=limitations,
            deployment_recommendation=deployment_rec,
        )

    def _strengths_and_limitations(self, result: ModelValidationResult) -> tuple[list[str], list[str]]:
        strengths, limitations = [], []
        if result.category == "baseline":
            strengths.append("Zero training cost and fully interpretable — useful as the accuracy floor every other model must beat.")
            limitations.append("Cannot adapt to trend, structural change, or exogenous effects (holidays, etc.).")
        elif result.category == "classical":
            strengths.append("Interpretable parameters with well-understood confidence intervals.")
            limitations.append("Assumes a fairly stable trend/seasonal structure; sensitive to outliers.")
        elif result.category == "machine_learning":
            strengths.append("Captures nonlinear relationships and interactions across Phase 2's engineered feature set.")
            limitations.append("Relies entirely on engineered features for temporal structure; cannot extrapolate beyond the observed target range.")
        if result.n_folds_succeeded < result.n_folds_attempted:
            limitations.append(f"{result.n_folds_attempted - result.n_folds_succeeded} walk-forward fold(s) failed — see failure_reasons in the benchmark JSON.")
        return strengths, limitations

    def _deployment_recommendation(self, result: ModelValidationResult, is_champion: bool) -> str:
        if is_champion:
            return "Selected as the current CHAMPION model by the Champion Selection Engine — recommended for production use pending ongoing monitoring."
        if not result.horizon_results:
            return "Not recommended for deployment — no successful evaluation folds were produced."
        return "Retained as a CHALLENGER for future comparison; not currently recommended over the selected champion."
