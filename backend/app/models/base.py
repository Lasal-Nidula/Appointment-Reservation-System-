"""Shared model conventions.

All persisted documents inherit `BaseDocument`; all tenant-owned documents
inherit `TenantDocument` and therefore carry an indexed `business_id`.

Conventions (see docs/database/database-design.md):
  * collection names are plural snake_case (`appointments`);
  * ids are MongoDB ObjectIds exposed as strings over the API;
  * instants are timezone-aware UTC datetimes;
  * money is stored as integer minor units (`price_cents`), never floats;
  * soft state changes use `is_active`/status fields, not hard deletes;
  * every tenant query MUST filter by `business_id`.
"""

from __future__ import annotations

from datetime import datetime

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field
from pymongo import ASCENDING

from app.utils.time import utc_now


class BaseDocument(Document):
    """Common audit fields and identity conventions for all collections."""

    __abstract__ = True

    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    def touch(self) -> None:
        self.updated_at = utc_now()


class TenantDocument(BaseDocument):
    """Base for documents isolated by business (tenant)."""

    __abstract__ = True

    # Indexed automatically; concrete models add compound indexes in Settings.
    business_id: Indexed(PydanticObjectId)

    class Settings:
        # Concrete subclasses normally extend this class and add compound
        # indexes / a collection name. `business_id` stays mandatory.
        indexes: list = []


# Re-exported so model modules can build compound indexes consistently.
__all__ = ["ASCENDING", "BaseDocument", "TenantDocument", "utc_now"]
