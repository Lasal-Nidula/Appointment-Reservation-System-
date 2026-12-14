"""Model convention and auto-registration tests."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from pydantic import ValidationError

from app.database.registry import discover_document_models
from app.models.appointment import Appointment
from app.models.business import Business
from app.models.customer import Customer
from app.models.employee import Employee, WorkingHours
from app.models.enums import AppointmentStatus
from app.models.service import Service
from app.models.user import User


def test_all_six_documents_are_auto_discovered() -> None:
    discovered = {model.__name__ for model in discover_document_models()}

    assert discovered == {
        "Appointment",
        "Business",
        "Customer",
        "Employee",
        "Service",
        "User",
    }


def test_collection_names_follow_plural_snake_case() -> None:
    assert User.Settings.name == "users"
    assert Business.Settings.name == "businesses"
    assert Employee.Settings.name == "employees"
    assert Service.Settings.name == "services"
    assert Appointment.Settings.name == "appointments"
    assert Customer.Settings.name == "customers"


def test_working_hours_reject_invalid_window() -> None:
    with pytest.raises(ValidationError):
        WorkingHours(day_of_week=0, start_time="17:00", end_time="09:00")


def test_appointment_rejects_naive_datetimes() -> None:
    with pytest.raises(ValidationError):
        Appointment(
            business_id="64b000000000000000000001",
            employee_id="64b000000000000000000002",
            service_id="64b000000000000000000003",
            customer_id="64b000000000000000000004",
            start_at=datetime(2026, 1, 1, 9, 0),
            end_at=datetime(2026, 1, 1, 10, 0),
            duration_minutes=60,
        )


def test_appointment_requires_end_after_start() -> None:
    start = datetime(2026, 1, 1, 9, 0, tzinfo=UTC)
    with pytest.raises(ValidationError):
        Appointment(
            business_id="64b000000000000000000001",
            employee_id="64b000000000000000000002",
            service_id="64b000000000000000000003",
            customer_id="64b000000000000000000004",
            start_at=start,
            end_at=start - timedelta(minutes=30),
            duration_minutes=30,
            status=AppointmentStatus.CONFIRMED,
        )


def test_customer_requires_a_contact_method() -> None:
    with pytest.raises(ValidationError):
        Customer(
            business_id="64b000000000000000000001",
            full_name="Alex Customer",
        )
