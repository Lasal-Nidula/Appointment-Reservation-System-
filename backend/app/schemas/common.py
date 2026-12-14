"""Pydantic schemas shared across feature modules.

Owners add their request/response schemas in `app/schemas/<module>.py`. The
common primitives here define BookSync-wide API conventions.
"""

from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class MessageResponse(BaseModel):
    message: str


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: object | None = None
    request_id: str = "-"


class ErrorResponse(BaseModel):
    error: ErrorDetail


class PaginationParams(BaseModel):
    """Query parameters shared by all list endpoints (1-based pages)."""

    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    @property
    def skip(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int = Field(ge=0)
    page: int = Field(ge=1)
    page_size: int = Field(ge=1)
