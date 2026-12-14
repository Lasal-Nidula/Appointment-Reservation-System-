"""Application settings.

Environment variables are read from (in order) the current working directory
`.env` and the repository-root `.env`. Real secrets must never be committed.
"""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_JWT_SECRET = "dev-only-change-me-before-deploying"
MIN_JWT_SECRET_LENGTH = 32

Environment = Literal["local", "development", "staging", "production", "test"]


class Settings(BaseSettings):
    """Typed, cached application configuration."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        # CORS_ORIGINS accepts a comma-separated string, not only JSON.
        enable_decoding=False,
    )

    # -- Application --------------------------------------------------------
    app_name: str = "BookSync API"
    app_version: str = "0.1.0"
    environment: Environment = "local"
    debug: bool = False
    log_level: str = "INFO"
    api_v1_prefix: str = "/api/v1"
    default_timezone: str = "UTC"

    # -- MongoDB ------------------------------------------------------------
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db: str = "booksync"
    mongodb_connect_retries: int = Field(default=10, ge=1, le=120)
    mongodb_connect_retry_delay: float = Field(default=2.0, ge=0, le=30)

    # -- Redis / Celery -----------------------------------------------------
    redis_url: str = "redis://localhost:6379/0"

    # -- CORS ---------------------------------------------------------------
    cors_origins: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    # -- Authentication -----------------------------------------------------
    jwt_secret_key: str = DEFAULT_JWT_SECRET
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(default=30, ge=1)
    refresh_token_expire_days: int = Field(default=7, ge=1)
    password_hash_rounds: int = Field(default=12, ge=4, le=16)

    # -- Email (Celery reminders; not implemented in the foundation) --------
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from_email: str = "no-reply@booksync.local"
    smtp_starttls: bool = False

    # -- Validators ---------------------------------------------------------

    @field_validator("log_level")
    @classmethod
    def normalize_log_level(cls, value: str) -> str:
        level = value.upper()
        if level not in {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"}:
            raise ValueError("LOG_LEVEL must be one of CRITICAL, ERROR, WARNING, INFO, DEBUG")
        return level

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            raw = value.strip()
            if not raw:
                return []
            if raw.startswith("["):
                return json.loads(raw)
            return [origin.strip() for origin in raw.split(",") if origin.strip()]
        return value

    @field_validator("jwt_secret_key")
    @classmethod
    def validate_jwt_secret_length(cls, value: str) -> str:
        if len(value) < MIN_JWT_SECRET_LENGTH:
            raise ValueError(
                f"JWT_SECRET_KEY must be at least {MIN_JWT_SECRET_LENGTH} characters. "
                "Generate one with: openssl rand -hex 32"
            )
        return value

    @model_validator(mode="after")
    def validate_production_safety(self) -> Settings:
        if self.environment == "production":
            if self.jwt_secret_key == DEFAULT_JWT_SECRET:
                raise ValueError("JWT_SECRET_KEY must be changed before running in production")
            if self.debug:
                raise ValueError("DEBUG must be false in production")
        return self


@lru_cache
def get_settings() -> Settings:
    """Return the process-wide settings singleton."""

    return Settings()
