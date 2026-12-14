"""Customer (end-client) documents.

OWNER: Student 4 - feature/appointments
Customers are tenant-owned. Optional email/phone use partial unique indexes so
customers without that contact method do not collide on MongoDB `null`.
"""

from __future__ import annotations

from typing import ClassVar

from pydantic import EmailStr, Field, model_validator
from pymongo import ASCENDING, IndexModel

from app.models.base import TenantDocument
from app.utils.time import validate_timezone


class Customer(TenantDocument):
    full_name: str = Field(min_length=1, max_length=160)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=32)
    timezone: str = "UTC"
    notes: str | None = Field(default=None, max_length=2_000)
    tags: list[str] = Field(default_factory=list)
    marketing_opt_in: bool = False
    is_active: bool = True

    @model_validator(mode="after")
    def require_contact_method(self) -> Customer:
        if not self.email and not self.phone:
            raise ValueError("a customer requires at least an email or a phone number")
        return self

    class Settings:  # type: ignore[misc]
        name = "customers"
        indexes: ClassVar[list] = [
            IndexModel(
                [("business_id", ASCENDING), ("email", ASCENDING)],
                unique=True,
                partialFilterExpression={"email": {"$type": "string"}},
                name="uniq_customer_email_per_business",
            ),
            IndexModel(
                [("business_id", ASCENDING), ("phone", ASCENDING)],
                name="customers_phone_per_business",
            ),
            IndexModel(
                [("business_id", ASCENDING), ("full_name", ASCENDING)],
                name="customers_name_per_business",
            ),
        ]

    @model_validator(mode="after")
    def validate_customer_timezone(self) -> Customer:
        validate_timezone(self.timezone)
        return self
