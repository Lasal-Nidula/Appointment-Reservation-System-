"""Domain enums shared by models and API schemas.

String-valued enums keep MongoDB documents readable and API payloads stable.
Extend only with backward-compatible values.
"""

from enum import Enum


class UserRole(str, Enum):
    OWNER = "owner"
    MANAGER = "manager"
    STAFF = "staff"


class AppointmentStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class AppointmentSource(str, Enum):
    DASHBOARD = "dashboard"
    PUBLIC_BOOKING = "public_booking"
    PHONE = "phone"
    WALK_IN = "walk_in"
