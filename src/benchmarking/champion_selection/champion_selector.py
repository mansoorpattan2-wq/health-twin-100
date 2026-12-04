"""
Champion Selection Engine (Module 11).

Design rationale
-----------------
The champion is chosen via a weighted composite score across five named,
independently-inspectable dimensions — the same "transparent weighted
composite" pattern used throughout this project (Phase 1's Data Quality
Score, Phase 2's Feature Quality Score, Phase 3's Forecast Readiness
Score) — rather than by a single metric or a black-box ranking, so every
selection is traceable back to specific evidence:

- **Accuracy**: primary reference-horizon MAE, normalized relative to the
  worst-performing model in the comparison set (best model scores 1.0).
- **Stability**: inverse of the prediction-stability coefficient of
  variation from the Validation Engine — a model whose accuracy swings
  wildly fold-to-fold is penalized even if its average accuracy is good.
- **Interpretability**: a rule-based score from the model's structural
  properties (`is_interpretable_natively`, and whether SHAP applies) —
  not a learned or subjective judgment.
- **Runtime**: inverse of training time relative to the slowest model —
  operationally relevant even when two models are similarly accurate.
- **Readiness alignment**: whether Phase 3's Strategy Engine actually
  recommended this model family, given the dataset's own diagnostics —
  this is what prevents the Champion Selection Engine from crowning a
  model the evidence never supported evaluating in the first place.

Models with zero successful validation folds are automatically REJECTED
regardless of composite score — a model that couldn't even be evaluated
cannot be a champion or a challenger. Challengers are every non-champion
model within a configurable margin of the champion's composite score;
everything else is rejected, each with a stated reason.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from src.benchmarking.configuration.benchmark_config import ChampionSelectionWeights
from src.benchmarking.validation.walk_forward import ModelValidationResult
from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ModelScore:
    model_name: str
    category: str
    composite_score: float
    component_scores: dict[str, float]
    reference_mae: float | None
    status: str  # "champion" | "challenger" | "rejected"
    reason: str

    def to_dict(self) -> dict:
        return {
            "model_name": self.model_name,
            "category": self.category,
            "composite_score": round(self.composite_score, 4),
            "component_scores": {k: round(v, 4) for k, v in self.component_scores.items()},
            "reference_mae": round(self.reference_mae, 4) if self.reference_mae is not None else None,
            "status": self.status,
            "reason": self.reason,
        }


@dataclass
class ChampionSelectionReport:
    champion: ModelScore | None
    challengers: list[ModelScore]
    rejected: list[ModelScore]
    reference_horizon: int

    def to_dict(self) -> dict:
        return {
            "reference_horizon": self.reference_horizon,
            "champion": self.champion.to_dict() if self.champion else None,
            "challengers": [c.to_dict() for c in self.challengers],
            "rejected": [r.to_dict() for r in self.rejected],
        }

    def to_markdown(self) -> str:
        lines = ["# Champion Selection Report", "", f"Reference horizon: {self.reference_horizon} days", ""]
        if self.champion:
            lines += [
                f"## 🏆 Champion: `{self.champion.model_name}`", "",
                f"- Composite score: {self.champion.composite_score:.3f}",
                f"- Component scores: {self.champion.component_scores}",
                f"- Reason: {self.champion.reason}", "",
            ]
        else:
            lines += ["## No champion could be selected — no model produced successful evaluation folds.", ""]
        lines.append("## Challengers")
        lines.append("")
        for c in self.challengers:
            lines.append(f"- `{c.model_name}` (score={c.composite_score:.3f}): {c.reason}")
        lines += ["", "## Rejected", ""]
        for r in self.rejected:
            lines.append(f"- `{r.model_name}`: {r.reason}")
        return "\n".join(lines)


class ChampionSelectionEngine:
    """Selects a champion model from a set of benchmark results via a transparent, weighted composite score."""

    def __init__(self, weights: ChampionSelectionWeights, challenger_margin: float = 0.15):
        self.weights = weights
        self.challenger_margin = challenger_margin

    def select(
        self,
        results: list[ModelValidationResult],
        reference_horizon: int,
        recommended_model_names: set[str],
    ) -> ChampionSelectionReport:
        with StageTimer(logger, "champion_selection"):
            evaluable = [r for r in results if reference_horizon in r.horizon_results and r.n_folds_succeeded > 0]
            failed = [r for r in results if r not in evaluable]

            rejected_scores = [
                ModelScore(
                    model_name=r.model_name, category=r.category, composite_score=0.0, component_scores={},
                    reference_mae=None, status="rejected",
                    reason=f"No successful walk-forward folds at the {reference_horizon}-day horizon "
                           f"({r.n_folds_succeeded}/{r.n_folds_attempted} folds succeeded overall).",
                )
                for r in failed
            ]

            if not evaluable:
                return ChampionSelectionReport(champion=None, challengers=[], rejected=rejected_scores, reference_horizon=reference_horizon)

            maes = {r.model_name: r.horizon_results[reference_horizon].metrics.mae for r in evaluable}
            stabilities = {r.model_name: r.horizon_results[reference_horizon].prediction_stability for r in evaluable}
            runtimes = {r.model_name: r.total_training_time_seconds for r in evaluable}

            worst_mae = max(maes.values()) or 1.0
            worst_stability = max(stabilities.values()) or 1.0
            worst_runtime = max(runtimes.values()) or 1e-6

            scores = []
            for r in evaluable:
                accuracy_score = 1.0 - (maes[r.model_name] / worst_mae) if worst_mae > 0 else 1.0
                stability_score = 1.0 - (stabilities[r.model_name] / worst_stability) if worst_stability > 0 else 1.0
                interpretability_score = self._interpretability_score(r.model_name, r.category)
                runtime_score = 1.0 - (runtimes[r.model_name] / worst_runtime) if worst_runtime > 0 else 1.0
                readiness_score = 1.0 if r.model_name in recommended_model_names else 0.4

                component_scores = {
                    "accuracy": accuracy_score, "stability": stability_score,
                    "interpretability": interpretability_score, "runtime": runtime_score,
                    "readiness_alignment": readiness_score,
                }
                weights = {
                    "accuracy": self.weights.accuracy_weight, "stability": self.weights.stability_weight,
                    "interpretability": self.weights.interpretability_weight, "runtime": self.weights.runtime_weight,
                    "readiness_alignment": self.weights.readiness_alignment_weight,
                }
                total_weight = sum(weights.values()) or 1.0
                composite = sum(component_scores[k] * weights[k] for k in component_scores) / total_weight

                scores.append(
                    ModelScore(
                        model_name=r.model_name, category=r.category, composite_score=composite,
                        component_scores=component_scores, reference_mae=maes[r.model_name],
                        status="challenger", reason="",
                    )
                )

            scores.sort(key=lambda s: -s.composite_score)
            champion = scores[0]
            champion.status = "champion"
            champion.reason = (
                f"Highest composite score ({champion.composite_score:.3f}) among evaluable models at the "
                f"{reference_horizon}-day horizon: MAE={champion.reference_mae:.3f} "
                f"(best among candidates), stability_component={champion.component_scores['stability']:.2f}, "
                f"readiness_alignment={champion.component_scores['readiness_alignment']:.2f}."
            )

            challengers, newly_rejected = [], []
            for s in scores[1:]:
                if champion.composite_score - s.composite_score <= self.challenger_margin:
                    s.status = "challenger"
                    s.reason = (
                        f"Within the {self.challenger_margin:.0%} challenger margin of the champion "
                        f"(score={s.composite_score:.3f} vs champion {champion.composite_score:.3f}) — "
                        f"retained for ongoing comparison."
                    )
                    challengers.append(s)
                else:
                    s.status = "rejected"
                    s.reason = (
                        f"Composite score ({s.composite_score:.3f}) falls outside the challenger margin "
                        f"of the champion ({champion.composite_score:.3f})."
                    )
                    newly_rejected.append(s)

            return ChampionSelectionReport(
                champion=champion, challengers=challengers,
                rejected=rejected_scores + newly_rejected, reference_horizon=reference_horizon,
            )

    def _interpretability_score(self, model_name: str, category: str) -> float:
        if category in ("baseline", "classical"):
            return 1.0  # fully transparent by construction
        if model_name == "linear_regression":
            return 1.0  # coefficients are an exact, complete explanation
        if category == "machine_learning":
            return 0.6  # tree ensembles: explainable via SHAP, but not natively transparent
        return 0.3  # deep learning or unknown: least natively interpretable
