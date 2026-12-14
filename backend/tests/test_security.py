"""Shared security foundation tests (not the auth feature)."""

from __future__ import annotations

import pytest

from app.core.security import (
    TokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)


def test_password_hash_round_trip() -> None:
    hashed = hash_password("correct horse battery staple")

    assert hashed != "correct horse battery staple"
    assert verify_password("correct horse battery staple", hashed) is True
    assert verify_password("wrong password", hashed) is False


def test_access_token_round_trip() -> None:
    token = create_access_token("user-123", {"role": "owner"})
    payload = decode_token(token)

    assert payload.sub == "user-123"
    assert payload.type == "access"
    assert payload.exp > 0


def test_refresh_token_cannot_be_used_as_access_token() -> None:
    token = create_refresh_token("user-123")

    with pytest.raises(TokenError):
        decode_token(token, expected_type="access")


def test_garbage_token_is_rejected() -> None:
    with pytest.raises(TokenError):
        decode_token("not-a-jwt")
