"""User account documents.

OWNER: Student 2 - feature/auth-business
The user account is platform-wide; business membership is represented by the
optional `business_id` plus `role`. Authentication endpoints are implemented by
the owner, not by the foundation.
"""

from __future__ import annotations

from datetime import datetime

from beanie import Indexed, PydanticObjectId
from pydantic import EmailStr, Field

from app.models.base import BaseDocument
from app.models.enums import UserRole


class User(BaseDocument):
    email: Indexed(EmailStr, unique=True)
    hashed_password: str
    full_name: str = Field(min_length=1, max_length=120)
    role: UserRole = UserRole.OWNER
    business_id: PydanticObjectId | None = None
    is_active: bool = True
    is_email_verified: bool = False
    last_login_at: datetime | None = None

    class Settings:
        name = "users"
        indexes = ["business_id", "role"]
