"""Service catalogue documents.

OWNER: Student 3 - feature/employee-services
Money is stored as integer minor units to avoid floating-point drift.
"""

from __future__ import annotations

from typing import ClassVar

from beanie import PydanticObjectId
from pydantic import Field
from pymongo import ASCENDING, IndexModel

from app.models.base import TenantDocument


class Service(TenantDocument):
    name: str = Field(min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=1_000)
    duration_minutes: int = Field(gt=0, le=1_440)
    buffer_minutes: int = Field(default=0, ge=0, le=240)
    price_cents: int = Field(default=0, ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    is_active: bool = True
    employee_ids: list[PydanticObjectId] = Field(default_factory=list)

    class Settings:  # type: ignore[misc]
        name = "services"
        indexes: ClassVar[list] = [
            IndexModel(
                [("business_id", ASCENDING), ("name", ASCENDING)],
                unique=True,
                name="uniq_service_name_per_business",
            ),
            IndexModel(
                [("business_id", ASCENDING), ("is_active", ASCENDING)],
                name="services_active_per_business",
            ),
        ]
