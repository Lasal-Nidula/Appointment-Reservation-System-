"""BookSync FastAPI application entry point.

Run from the `backend/` directory:

    uvicorn app.main:app --reload --port 8000
"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.database.mongodb import close_mongo_connection, connect_to_mongo
from app.middleware.request_context import RequestContextMiddleware

logger = logging.getLogger(__name__)

OPENAPI_TAGS = [
    {"name": "Health", "description": "Liveness and database readiness."},
    {"name": "Authentication", "description": "Registration, login, JWTs, password reset."},
    {"name": "Businesses", "description": "Tenant registration and business profile."},
    {"name": "Employees", "description": "Staff, availability and leave management."},
    {"name": "Services", "description": "Service catalogue, pricing and assignment."},
    {"name": "Appointments", "description": "Booking, rescheduling, cancellation, availability."},
    {"name": "Customers", "description": "Tenant customer profiles and booking history."},
    {"name": "Analytics", "description": "Business overview, revenue and appointment reports."},
]


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Connect to MongoDB/Beanie on startup and close cleanly on shutdown."""

    settings = get_settings()
    configure_logging(settings.log_level)
    logger.info(
        "Starting %s v%s (environment=%s)",
        settings.app_name,
        settings.app_version,
        settings.environment,
    )

    await connect_to_mongo(settings)
    try:
        yield
    finally:
        await close_mongo_connection()
        logger.info("BookSync API stopped")


def create_app() -> FastAPI:
    """Application factory - tests and workers can build an isolated app."""

    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Multi-tenant appointment and reservation management API. "
            "This foundation exposes health checks only; feature modules are "
            "implemented by their assigned owners."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
    )

    # Middleware executes in reverse registration order: CORS wraps requests.
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID", "X-Process-Time-Ms"],
    )

    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.api_v1_prefix)

    @app.get("/", include_in_schema=False)
    async def root() -> dict[str, str]:
        return {
            "service": settings.app_name,
            "version": settings.app_version,
            "docs": "/docs",
            "health": f"{settings.api_v1_prefix}/health",
        }

    return app


app = create_app()
