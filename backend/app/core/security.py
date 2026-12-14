"""JWT and password hashing helpers.

This is the *shared security foundation* only. Login, registration, refresh,
password reset and RBAC endpoints are implemented by Student 2 in
`app/api/v1/auth/`.

Never log raw passwords or tokens.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any, Literal

import jwt
from passlib.context import CryptContext
from pydantic import BaseModel, ConfigDict

from app.core.config import get_settings

TokenType = Literal["access", "refresh"]

_password_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=get_settings().password_hash_rounds,
)

ACCESS_TOKEN_TYPE: TokenType = "access"
REFRESH_TOKEN_TYPE: TokenType = "refresh"


class TokenError(Exception):
    """Raised when a JWT is missing, malformed, expired or of the wrong type."""


class TokenPayload(BaseModel):
    """Validated JWT claims shared by auth and protected modules."""

    model_config = ConfigDict(extra="ignore")

    sub: str
    type: TokenType = ACCESS_TOKEN_TYPE
    exp: int
    iat: int | None = None
    jti: str | None = None


def hash_password(password: str) -> str:
    """Hash a plaintext password with bcrypt."""

    if not password:
        raise ValueError("Password must not be empty")
    return _password_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Constant-time password verification; never raises on a bad hash."""

    try:
        return _password_context.verify(plain_password, hashed_password)
    except (ValueError, TypeError):
        return False


def _create_token(
    subject: str,
    token_type: TokenType,
    expires_delta: timedelta,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
        "jti": __import__("uuid").uuid4().hex,
    }
    if extra_claims:
        reserved = {"sub", "type", "iat", "exp", "jti"}
        payload.update({k: v for k, v in extra_claims.items() if k not in reserved})
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def create_access_token(
    subject: str,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Create a short-lived access token for a user id (as `sub`)."""

    settings = get_settings()
    return _create_token(
        subject,
        ACCESS_TOKEN_TYPE,
        timedelta(minutes=settings.access_token_expire_minutes),
        extra_claims,
    )


def create_refresh_token(
    subject: str,
    extra_claims: dict[str, Any] | None = None,
) -> str:
    """Create a long-lived refresh token for a user id (as `sub`)."""

    settings = get_settings()
    return _create_token(
        subject,
        REFRESH_TOKEN_TYPE,
        timedelta(days=settings.refresh_token_expire_days),
        extra_claims,
    )


def decode_token(token: str, expected_type: TokenType | None = ACCESS_TOKEN_TYPE) -> TokenPayload:
    """Decode and validate a JWT, including its token type."""

    settings = get_settings()
    try:
        raw = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["exp", "sub"]},
        )
        payload = TokenPayload.model_validate(raw)
    except (jwt.PyJWTError, ValueError) as exc:
        raise TokenError("Invalid or expired token") from exc

    if expected_type is not None and payload.type != expected_type:
        raise TokenError(f"Expected a {expected_type} token")
    return payload
