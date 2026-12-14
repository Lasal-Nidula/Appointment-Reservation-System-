"""Configuration convention tests."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.config import DEFAULT_JWT_SECRET, Settings


def make_settings(**overrides: object) -> Settings:
    return Settings(_env_file=None, **overrides)  # type: ignore[arg-type]


def test_defaults_are_development_safe() -> None:
    settings = make_settings()

    assert settings.api_v1_prefix == "/api/v1"
    assert settings.environment == "local"
    assert settings.debug is False
    assert settings.jwt_secret_key == DEFAULT_JWT_SECRET


def test_cors_accepts_comma_separated_origins() -> None:
    settings = make_settings(cors_origins="http://localhost:5173, https://booksync.example ,")

    assert settings.cors_origins == [
        "http://localhost:5173",
        "https://booksync.example",
    ]


def test_cors_accepts_json_list() -> None:
    settings = make_settings(cors_origins='["https://a.example", "https://b.example"]')

    assert settings.cors_origins == ["https://a.example", "https://b.example"]


def test_short_jwt_secret_is_rejected() -> None:
    with pytest.raises(ValidationError):
        make_settings(jwt_secret_key="too-short")


def test_production_rejects_default_secret() -> None:
    with pytest.raises(ValidationError):
        make_settings(environment="production")


def test_production_rejects_debug() -> None:
    with pytest.raises(ValidationError):
        make_settings(
            environment="production",
            debug=True,
            jwt_secret_key="a" * 64,
        )
