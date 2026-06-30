from __future__ import annotations

from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env",),
        env_prefix="LSE_",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Local AI Software Engineer"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/local_ai_se"
    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_expire_minutes: int = 60

    ollama_base_url: str = "http://localhost:11434"
    ollama_timeout_seconds: float = 120.0
    models_config_path: str = "apps/api/src/local_ai_se/model_router/models.yaml"

    command_default_timeout_seconds: int = 900
    command_max_timeout_seconds: int = 3600

    enable_gpu_metrics: bool = True

    @property
    def root_dir(self) -> Path:
        return Path(__file__).resolve().parents[5]


settings = Settings()
