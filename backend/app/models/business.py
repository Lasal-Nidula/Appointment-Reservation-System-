"""Business (tenant root) documents.

OWNER: Student 2 - feature/auth-business
Every tenant-owned document references `Business.id` through `business_id`.
"""

from __future__ import annotations

from beanie import Indexed, PydanticObjectId
from pydantic import BaseModel, EmailStr, Field, field_validator

from app.models.base import BaseDocument
from app.utils.time import validate_timezone


class BusinessSettings(BaseModel):
    """Embedded tenant preferences (cheap, one-to-one reads)."""

    currency: str = Field(default="USD", min_length=3, max_length=3)
    booking_lead_time_minutes: int = Field(default=0, ge=0, le=43_200)
    cancellation_policy_hours: int = Field(default=24, ge=0, le=8_760)
    reminder_lead_time_minutes: int = Field(default=1_440, ge=0, le=20_160)

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, value: str) -> str:
        return value.upper()


class Business(BaseDocument):
    name: str = Field(min_length=1, max_length=160)
    slug: Indexed(str, unique=True)
    owner_id: PydanticObjectId
    email: EmailStr
    phone: str | None = Field(default=None, max_length=32)
    timezone: str = "UTC"
    currency: str = Field(default="USD", min_length=3, max_length=3)
    address: str | None = Field(default=None, max_length=300)
    logo_url: str | None = Field(default=None, max_length=500)
    is_active: bool = True
    settings: BusinessSettings = Field(default_factory=BusinessSettings)

    @field_validator("timezone")
    @classmethod
    def validate_business_timezone(cls, value: str) -> str:
        return validate_timezone(value)

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, value: str) -> str:
        normalized = value.strip().lower()
        if not normalized or any(
            not (character.isalnum() or character == "-") for character in normalized
        ):
            raise ValueError("slug may only contain lowercase letters, numbers and hyphens")
        return normalized

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, value: str) -> str:
        return value.upper()

    class Settings:
        name = "businesses"
        indexes = ["owner_id"]
