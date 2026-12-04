"""
Forecast Strategy Engine (Module 11).

Design rationale
-----------------
This is a rules-based recommender, not a model itself — it maps the
diagnostics already produced by every other lab onto a curated set of
model-family candidates, each with an explicit evidence trail (which
diagnostic triggered the recommendation), so a modeler can trace every
suggestion back to a number rather than trusting a black-box
recommendation. This mirrors the Master Prompt 1/2 principle already
established for this project: deep learning is recommended only when
diagnostics (historical depth, series count) actually support it, never
by default — avoiding exactly the "recommending complex models the data
can't support" failure mode the brief calls out.

The candidate list itself is intentionally small and named explicitly
(not auto-generated) since the tradeoffs for each family are stable,
well-documented facts about the family — what changes per dataset is only
*whether* the evidence supports recommending it, not what its tradeoffs
are.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ModelRecommendation:
    model_family: str
    recommended: bool
    evidence: list[str]
    advantages: list[str]
    limitations: list[str]
    computational_cost: str
    interpretability: str
    data_requirements: str

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    def to_markdown(self) -> str:
        status = "✅ RECOMMENDED" if self.recommended else "⛔ NOT RECOMMENDED YET"
        return "\n".join([
            f"### {self.model_family} — {status}",
            "",
            f"- **Evidence:** {'; '.join(self.evidence)}",
            f"- **Advantages:** {'; '.join(self.advantages)}",
            f"- **Limitations:** {'; '.join(self.limitations)}",
            f"- **Computational cost:** {self.computational_cost}",
            f"- **Interpretability:** {self.interpretability}",
            f"- **Data requirements:** {self.data_requirements}",
            "",
        ])


class ForecastStrategyEngine:
    """Recommends which model families to benchmark in Phase 4, evidence-linked to prior labs' diagnostics."""

    def recommend(
        self,
        historical_coverage_days: int,
        avg_seasonality_strength: float,
        avg_trend_strength: float,
        avg_stationary_fraction: float,
        feature_count: int,
        anomaly_rate: float,
    ) -> list[ModelRecommendation]:
        with StageTimer(logger, "forecast_strategy_engine"):
            recommendations = [
                self._seasonal_naive(historical_coverage_days, avg_seasonality_strength),
                self._sarima(historical_coverage_days, avg_seasonality_strength, avg_stationary_fraction),
                self._gradient_boosting(historical_coverage_days, feature_count),
                self._linear_regression(avg_stationary_fraction, feature_count),
                self._deep_learning(historical_coverage_days, feature_count),
            ]
            return recommendations

    def _seasonal_naive(self, coverage_days: int, seasonality_strength: float) -> ModelRecommendation:
        recommended = True  # always recommended as the mandatory baseline, per the Master Prompt 2 benchmarking protocol
        return ModelRecommendation(
            model_family="Seasonal Naive / Moving Average (baseline)",
            recommended=recommended,
            evidence=[f"Always included as the mandatory accuracy floor (seasonality strength observed: {seasonality_strength:.2f})"],
            advantages=["Zero training cost", "Fully interpretable", "Surprisingly hard to beat on strongly seasonal data"],
            limitations=["Cannot adapt to trend or structural change", "No uncertainty quantification beyond historical spread"],
            computational_cost="negligible",
            interpretability="complete",
            data_requirements=f"minimal — works with as little as {max(14, 21)} days of history",
        )

    def _sarima(self, coverage_days: int, seasonality_strength: float, stationary_fraction: float) -> ModelRecommendation:
        recommended = coverage_days >= 90 and seasonality_strength > 0.3
        evidence = [f"{coverage_days} days of history", f"seasonality strength {seasonality_strength:.2f}", f"stationary fraction {stationary_fraction:.2f}"]
        return ModelRecommendation(
            model_family="SARIMA / Exponential Smoothing (ETS)",
            recommended=recommended,
            evidence=evidence,
            advantages=["Interpretable parameters", "Well-understood confidence intervals", "Strong on regular seasonal patterns with limited data"],
            limitations=["Assumes fairly stable seasonal structure", "Struggles with irregular events unless modeled as exogenous regressors"],
            computational_cost="low",
            interpretability="high",
            data_requirements="at least ~3 full seasonal cycles (>=90 days for weekly seasonality) for stable parameter estimation",
        )

    def _gradient_boosting(self, coverage_days: int, feature_count: int) -> ModelRecommendation:
        recommended = coverage_days >= 60 and feature_count >= 20
        evidence = [f"{coverage_days} days of history", f"{feature_count} engineered features available from Phase 2"]
        return ModelRecommendation(
            model_family="Gradient Boosting (XGBoost / LightGBM)",
            recommended=recommended,
            evidence=evidence,
            advantages=["Captures nonlinearities and interactions automatically", "Handles many exogenous features naturally", "Strong general tabular performance"],
            limitations=["No native sense of time — relies entirely on engineered features", "Cannot extrapolate beyond the observed target range"],
            computational_cost="low-to-moderate",
            interpretability="moderate (via SHAP)",
            data_requirements="benefits from a rich feature set (>=~20 features) and moderate history (>=60 days)",
        )

    def _linear_regression(self, stationary_fraction: float, feature_count: int) -> ModelRecommendation:
        recommended = stationary_fraction > 0.5
        evidence = [f"stationary fraction across target series: {stationary_fraction:.2f}", f"{feature_count} features available"]
        return ModelRecommendation(
            model_family="Regularized Linear Regression (Ridge/Lasso) on engineered features",
            recommended=recommended,
            evidence=evidence,
            advantages=["Fast, fully interpretable coefficients", "Good sanity-check baseline above seasonal naive"],
            limitations=["Sensitive to multicollinearity — check the Correlation Lab's VIF flags first", "Assumes linear relationships"],
            computational_cost="negligible",
            interpretability="complete",
            data_requirements="stationary or well-transformed input series recommended (see Stationarity Lab)",
        )

    def _deep_learning(self, coverage_days: int, feature_count: int) -> ModelRecommendation:
        # Deliberately conservative: this is the family most likely to be over-recommended without evidence.
        recommended = coverage_days >= 730 and feature_count >= 50
        evidence = [f"{coverage_days} days of history (recommend >=730 for LSTM/TFT)", f"{feature_count} features"]
        return ModelRecommendation(
            model_family="Deep Learning (LSTM / Temporal Fusion Transformer)",
            recommended=recommended,
            evidence=evidence,
            advantages=["Can model complex nonlinear temporal dependencies", "TFT offers native interpretability via attention/variable-selection weights"],
            limitations=["Data-hungry — high overfitting risk on a single facility's daily series", "Harder to explain to non-technical stakeholders than SHAP-on-tabular", "Heavier infra/maintenance cost"],
            computational_cost="high",
            interpretability="low (LSTM) to moderate (TFT)",
            data_requirements="multi-year and/or multi-facility pooled history strongly recommended before considering this family",
        )
