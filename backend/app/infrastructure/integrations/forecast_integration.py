from __future__ import annotations
import pandas as pd
from app.infrastructure.integrations.diagnostics_loader import load_benchmark_diagnostics, project_root
from src.benchmarking.model_registry.benchmark_registry import BenchmarkModelRegistry
from src.decision_engine.forecast_generator import ForecastGenerator


def get_champion_metadata() -> dict:
    diag = load_benchmark_diagnostics()
    champion = diag["champion_selection"]["champion"]
    return {"model_name": champion["model_name"], "composite_score": champion["composite_score"],
            "reference_mae": champion["reference_mae"], "reason": champion["reason"]}


def generate_forecast(metric: str, horizon: int) -> dict:
    diag = load_benchmark_diagnostics()
    champion_name = diag["champion_selection"]["champion"]["model_name"]

    df = pd.read_csv(project_root() / "data/processed/processed_latest.csv")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", metric]).sort_values("date").reset_index(drop=True)

    result = diag.get("validation_results", {}).get(champion_name, {})
    horizons = result.get("horizon_results", {})
    residual_std = None
    if horizons:
        first_h = sorted(horizons.keys(), key=lambda h: int(h))[0]
        residual_std = horizons[first_h]["metrics"].get("rmse")

    registry = BenchmarkModelRegistry(project_root() / "data/model_registry")
    record = registry.find_latest_record(champion_name, target_column=metric)
    model_params = record.get("params") if record else None
    bundle = registry.load_latest_model(champion_name, target_column=metric)
    fitted_model = bundle["model"] if bundle else None

    generator = ForecastGenerator(seasonal_period=7, confidence_level=0.80)
    forecast = generator.generate(
        metric,
        df[metric],
        df["date"],
        horizon,
        champion_name,
        residual_std,
        model_params=model_params,
        fitted_model=fitted_model,
    )
    return forecast.to_dict()


def get_prediction_history(metric: str, limit: int = 30) -> dict:
    df = pd.read_csv(project_root() / "data/processed/processed_latest.csv")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date", metric]).sort_values("date").tail(limit)
    return {"metric": metric, "dates": df["date"].dt.strftime("%Y-%m-%d").tolist(), "values": df[metric].tolist()}


def generate_uac_forecast(target: str, horizon_type: str = "obs", horizon_value: int = 1) -> dict:
    """Bridge Phase 0.3 UAC persisted champion forecasts into backend integration layer."""
    from src.uac.serving import UACForecastServer

    served = UACForecastServer(project_root()).forecast(
        target=target, horizon_type=horizon_type, horizon_value=horizon_value
    )
    return served.to_public_dict()


def get_uac_champion_metadata() -> list[dict]:
    """Return available UAC target/horizon champions persisted in data/uac_model_registry."""
    from src.uac.serving import UACForecastServer

    return UACForecastServer(project_root()).list_available_champions()
