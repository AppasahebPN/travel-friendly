"""TripWise AI — Application configuration loaded from environment."""

from __future__ import annotations

from enum import Enum
from functools import lru_cache
from typing import List

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class LLMProvider(str, Enum):
    DEMO = "demo"
    OPENAI = "openai"
    GEMINI = "gemini"


class Settings(BaseSettings):
    """Central configuration — reads from .env or environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────
    app_name: str = "TripWise AI"
    app_version: str = "1.0.0"
    app_env: Environment = Environment.DEVELOPMENT
    app_debug: bool = True
    app_secret_key: str = "change-me-to-a-random-secret"
    demo_mode: bool = False

    # ── Security & CORS ──────────────────────────────────
    cors_origins: str = "http://localhost:3000,http://localhost:8080,http://10.0.2.2:8000"
    rate_limit_requests_per_minute: int = 120
    log_level: str = "INFO"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # ── Database ─────────────────────────────────────────
    database_url: str = "sqlite+aiosqlite:///./tripwise.db"
    auto_create_tables: bool = True
    auto_seed_if_empty: bool = True

    @property
    def database_url_sync(self) -> str:
        return (
            self.database_url
            .replace("+asyncpg", "")
            .replace("+aiosqlite", "")
        )

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    # ── Redis ────────────────────────────────────────────
    redis_url: str = "redis://localhost:6379/0"

    # ── AI / LLM ────────────────────────────────────────
    llm_provider: LLMProvider = LLMProvider.DEMO
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    openai_base_url: str = "https://api.openai.com/v1"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta"
    ai_timeout_seconds: float = 15.0
    ai_max_retries: int = 2

    # ── Maps & External APIs ─────────────────────────────
    google_maps_api_key: str = ""
    weather_provider: str = "open_meteo"
    weather_timeout_seconds: float = 4.0
    weather_cache_ttl_seconds: int = 1800

    # ── JWT Auth & Google Sign-In ────────────────────────
    jwt_secret_key: str = "change-me-to-a-random-jwt-secret"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60
    jwt_refresh_token_expire_days: int = 30
    google_oauth_client_id: str = ""

    # ── Server ───────────────────────────────────────────
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    @field_validator("llm_provider", mode="before")
    @classmethod
    def normalize_llm_provider(cls, v):
        if isinstance(v, str):
            val = v.strip().lower()
            if val == "mock":
                return "demo"
            return val
        return v

    def validate_production_settings(self) -> List[str]:
        """Return list of configuration errors if running in production."""
        errors: List[str] = []
        if self.app_env == Environment.PRODUCTION:
            if not self.database_url.startswith("postgresql+asyncpg://"):
                errors.append("Production requires PostgreSQL with asyncpg.")
            if self.auto_create_tables or self.auto_seed_if_empty:
                errors.append("Set AUTO_CREATE_TABLES and AUTO_SEED_IF_EMPTY to false in production.")
            if "change-me" in self.app_secret_key or len(self.app_secret_key) < 32:
                errors.append("APP_SECRET_KEY must be at least 32 random characters in production.")
            if "change-me" in self.jwt_secret_key or len(self.jwt_secret_key) < 32:
                errors.append("JWT_SECRET_KEY must be at least 32 random characters in production.")
            if "*" in self.cors_origins_list:
                errors.append("CORS_ORIGINS must not contain '*' in production.")
            if self.app_debug:
                errors.append("APP_DEBUG must be false in production.")
        return errors


@lru_cache
def get_settings() -> Settings:
    return Settings()
