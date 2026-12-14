"""Appointment documents.

OWNER: Student 4 - feature/appointments
The foundation stores UTC instants and a customer-facing timezone. Double
booking prevention, rescheduling transactions and the slot-lock strategy are
implemented by the owner (see docs/database/database-design.md).
"""

from __future__ import annotations

from datetime import datetime
from typing import ClassVar

from beanie import PydanticObjectId
from pydantic import Field, field_validator, model_validator
from pymongo import ASCENDING, IndexModel

from app.models.base import TenantDocument, utc_now
from app.models.enums import AppointmentSource, AppointmentStatus
from app.utils.time import ensure_aware_utc, validate_timezone


class Appointment(TenantDocument):
    employee_id: PydanticObjectId
    service_id: PydanticObjectId
    customer_id: PydanticObjectId

    start_at: datetime
    end_at: datetime
    timezone: str = "UTC"  # display timezone captured at booking time

    status: AppointmentStatus = AppointmentStatus.CONFIRMED
    source: AppointmentSource = AppointmentSource.DASHBOARD

    duration_minutes: int = Field(gt=0, le=1_440)
    price_cents: int = Field(default=0, ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)

    notes: str | None = Field(default=None, max_length=2_000)
    internal_notes: str | None = Field(default=None, max_length=2_000)
    created_by: PydanticObjectId | None = None

    cancelled_at: datetime | None = None
    cancellation_reason: str | None = Field(default=None, max_length=500)

    @field_validator("start_at", "end_at")
    @classmethod
    def normalize_datetimes(cls, value: datetime) -> datetime:
        return ensure_aware_utc(value)

    @field_validator("timezone")
    @classmethod
    def validate_appointment_timezone(cls, value: str) -> str:
        return validate_timezone(value)

    @model_validator(mode="after")
    def validate_schedule(self) -> Appointment:
        if self.end_at <= self.start_at:
            raise ValueError("end_at must be after start_at")
        if self.status == AppointmentStatus.CANCELLED and self.cancelled_at is None:
            self.cancelled_at = utc_now()
        return self

    class Settings:  # type: ignore[misc]
        name = "appointments"
        indexes: ClassVar[list] = [
            IndexModel(
                [("business_id", ASCENDING), ("start_at", ASCENDING)],
                name="appointments_tenant_start",
            ),
            IndexModel(
                [("employee_id", ASCENDING), ("start_at", ASCENDING)],
                name="appointments_employee_start",
            ),
            IndexModel(
                [("customer_id", ASCENDING), ("start_at", ASCENDING)],
                name="appointments_customer_start",
            ),
            IndexModel(
                [("business_id", ASCENDING), ("status", ASCENDING), ("start_at", ASCENDING)],
                name="appointments_tenant_status_start",
            ),
            # Partial unique guard for concurrent bookings that begin at the
            # exact same slot. Full overlap protection is implemented in the
            # appointment service using a transaction + slot lock.
            IndexModel(
                [("employee_id", ASCENDING), ("start_at", ASCENDING)],
                unique=True,
                partialFilterExpression={
                    "status": {"$in": ["pending", "confirmed"]},
                },
                name="uniq_employee_active_start",
            ),
        ]
