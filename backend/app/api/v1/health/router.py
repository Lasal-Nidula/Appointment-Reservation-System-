"""Health-check API.

Shared infrastructure route, owned by Student 1. It is intentionally public and
is used by Docker Compose, Railway and uptime monitors.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Response, status
from pydantic import BaseModel

from app.core.config import get_settings
from app.database.mongodb import check_database_connection

router = APIRouter()


class HealthResponse(BaseModel):
    status: Literal["healthy", "degraded"]
    service: str
    database: Literal["connected", "disconnected"]

    model_config = {
        "json_schema_extra": {
            "example": {
                "status": "healthy",
                "service": "BookSync API",
                "database": "connected",
            }
        }
    }


@router.get(
    "",
    response_model=HealthResponse,
    summary="Service health",
    responses={503: {"model": HealthResponse, "description": "Database unreachable"}},
)
async def health_check(response: Response) -> HealthResponse:
    """Report API and MongoDB readiness."""

    database_connected = await check_database_connection()
    if not database_connected:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    settings = get_settings()
    return HealthResponse(
        status="healthy" if database_connected else "degraded",
        service=settings.app_name,
        database="connected" if database_connected else "disconnected",
    )
