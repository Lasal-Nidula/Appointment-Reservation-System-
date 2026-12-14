"""Shared time and timezone helpers.

Project-wide rule: persist every instant as a timezone-aware UTC datetime.
Business/customer timezones are display and scheduling inputs, never storage
formats.
"""

from __future__ import annotations

from datetime import UTC, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def utc_now() -> datetime:
    return datetime.now(UTC)


def ensure_aware_utc(value: datetime) -> datetime:
    """Reject naive datetimes and normalize aware ones to UTC."""

    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("datetime must include timezone information")
    return value.astimezone(UTC)


def is_valid_timezone(name: str) -> bool:
    try:
        ZoneInfo(name)
        return True
    except (ZoneInfoNotFoundError, ValueError):
        return False


def validate_timezone(name: str) -> str:
    if not is_valid_timezone(name):
        raise ValueError(f"Unknown IANA timezone: {name!r}")
    return name
