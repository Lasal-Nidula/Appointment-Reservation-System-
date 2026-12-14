"""Employee documents and weekly availability.

OWNER: Student 3 - feature/employee-services
Working hours are a weekly recurring template. Concrete date overrides,
leave and time off are added by the owner in this module.
"""

from __future__ import annotations

from datetime import time
from typing import ClassVar

from beanie import PydanticObjectId
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from pymongo import ASCENDING, IndexModel

from app.models.base import TenantDocument


class WorkingHours(BaseModel):
    """One recurring availability window, Monday=0 ... Sunday=6."""

    day_of_week: int = Field(ge=0, le=6)
    start_time: time
    end_time: time
    is_active: bool = True

    @model_validator(mode="after")
    def validate_window(self) -> WorkingHours:
        if self.start_time >= self.end_time:
            raise ValueError("start_time must be earlier than end_time")
        return self


class Employee(TenantDocument):
    user_id: PydanticObjectId | None = None  # optional link to a login account
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=32)
    job_title: str = Field(default="Staff", max_length=80)
    bio: str | None = Field(default=None, max_length=1_000)
    color: str = Field(default="#6366f1", pattern=r"^#[0-9a-fA-F]{6}$")
    is_active: bool = True
    working_hours: list[WorkingHours] = Field(default_factory=list)
    service_ids: list[PydanticObjectId] = Field(default_factory=list)

    @field_validator("working_hours")
    @classmethod
    def unique_weekdays(cls, value: list[WorkingHours]) -> list[WorkingHours]:
        days = [window.day_of_week for window in value]
        if len(days) != len(set(days)):
            raise ValueError("only one working-hours window per weekday is supported")
        return value

    class Settings:  # type: ignore[misc]
        name = "employees"
        indexes: ClassVar[list] = [
            IndexModel(
                [("business_id", ASCENDING), ("email", ASCENDING)],
                unique=True,
                name="uniq_employee_email_per_business",
            ),
            IndexModel(
                [("business_id", ASCENDING), ("is_active", ASCENDING)],
                name="employees_active_per_business",
            ),
        ]
