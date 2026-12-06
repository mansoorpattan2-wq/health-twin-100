from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="HEALTHTWIN_", env_file=".env", extra="ignore")

    app_name: str = "HealthTwin AI Backend"
    api_version: str = "v1"
    environment: str = "development"

    secret_key: str = "CHANGE_ME_IN_PRODUCTION_ENV_VAR"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    jwt_algorithm: str = "HS256"

    firebase_enabled: bool = False
    firebase_project_id: str | None = None
    firebase_api_key: str | None = None
    firebase_auth_domain: str | None = None
    firebase_storage_bucket: str | None = None
    firebase_messaging_sender_id: str | None = None
    firebase_app_id: str | None = None
    firebase_measurement_id: str | None = None
    firebase_credentials_path: str | None = None
    firebase_check_revoked: bool = True

    demo_login_enabled: bool = False
    public_demo_roles_enabled: bool = False
    auth_rate_limit_requests_per_minute: int = 20
    auth_max_failed_attempts: int = 5
    auth_lockout_seconds: int = 300

    database_url: str = "sqlite:///./backend/data/healthtwin_backend.db"

    cors_allowed_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    rate_limit_requests_per_minute: int = 60
    max_request_body_bytes: int = 2_000_000

    project_root: str = "."
    decision_engine_config_path: str = "configs/decision_engine_config.yaml"
    digital_twin_config_path: str = "configs/digital_twin_config.yaml"
    benchmark_diagnostics_path: str = "reports/benchmark_suite/benchmark_suite_diagnostics.json"
    explainability_diagnostics_path: str = "reports/explainability/explainability_diagnostics.json"
    research_diagnostics_path: str = "reports/forecast_lab/forecast_lab_diagnostics.json"
    decision_diagnostics_path: str = "reports/decision_engine/decision_engine_diagnostics.json"
    digital_twin_diagnostics_path: str = "reports/digital_twin/digital_twin_diagnostics.json"
    feature_store_dir: str = "data/feature_store"


DEFAULT_INSECURE_SECRET_KEY = "CHANGE_ME_IN_PRODUCTION_ENV_VAR"
MIN_PRODUCTION_SECRET_LENGTH = 32


def validate_security_configuration(cfg: Settings | None = None) -> None:
    """Fail-closed validation preventing unsafe startup configuration in production."""
    target = cfg or settings
    if str(target.environment or "").strip().lower() != "production":
        return
    raw_secret = str(target.secret_key or "").strip()
    if not raw_secret or raw_secret == DEFAULT_INSECURE_SECRET_KEY or len(raw_secret) < MIN_PRODUCTION_SECRET_LENGTH:
        raise RuntimeError(
            "Invalid production security configuration: HEALTHTWIN_SECRET_KEY must be set to a strong "
            "non-default secret of at least 32 characters."
        )
    if target.demo_login_enabled:
        raise RuntimeError(
            "Invalid production security configuration: HEALTHTWIN_DEMO_LOGIN_ENABLED must be disabled in production."
        )


settings = Settings()
