"""MongoDB connection and Beanie initialization.

The API fails fast when MongoDB is unreachable; Docker Compose and Railway
must therefore provide a reachable `MONGODB_URL`.
"""

from __future__ import annotations

import asyncio
import logging

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import PyMongoError

from app.core.config import Settings
from app.database.registry import discover_document_models

logger = logging.getLogger(__name__)

_client: AsyncIOMotorClient | None = None


def get_mongo_client() -> AsyncIOMotorClient:
    if _client is None:
        raise RuntimeError("MongoDB client is not initialized")
    return _client


def get_database() -> AsyncIOMotorDatabase:
    from app.core.config import get_settings

    return get_mongo_client()[get_settings().mongodb_db]


async def _connect(settings: Settings) -> None:
    global _client

    client: AsyncIOMotorClient = AsyncIOMotorClient(
        settings.mongodb_url,
        appname="booksync-api",
        tz_aware=True,
        uuidRepresentation="standard",
        serverSelectionTimeoutMS=5_000,
        connectTimeoutMS=5_000,
    )
    try:
        await client.admin.command("ping")
        document_models = discover_document_models()
        await init_beanie(
            database=client[settings.mongodb_db],
            document_models=document_models,
        )
    except Exception:
        client.close()
        raise

    _client = client
    logger.info(
        "MongoDB connected: db=%s documents=%s",
        settings.mongodb_db,
        ", ".join(model.__name__ for model in document_models),
    )


async def connect_to_mongo(settings: Settings) -> None:
    """Connect with bounded retries, then fail fast with a clear error."""

    last_error: Exception | None = None

    for attempt in range(1, settings.mongodb_connect_retries + 1):
        try:
            await _connect(settings)
            return
        except Exception as exc:  # network and Beanie initialization errors
            last_error = exc
            logger.warning(
                "MongoDB connection attempt %s/%s failed: %s",
                attempt,
                settings.mongodb_connect_retries,
                exc,
            )
            if attempt < settings.mongodb_connect_retries:
                await asyncio.sleep(settings.mongodb_connect_retry_delay)

    raise RuntimeError(
        "Could not connect to MongoDB. Start it with `docker compose up -d mongo` "
        "or set MONGODB_URL to a reachable cluster."
    ) from last_error


async def check_database_connection() -> bool:
    """Lightweight health probe used by GET /api/v1/health."""

    if _client is None:
        return False
    try:
        await _client.admin.command("ping")
        return True
    except (PyMongoError, RuntimeError):
        return False


async def close_mongo_connection() -> None:
    global _client

    if _client is not None:
        _client.close()
        _client = None
        logger.info("MongoDB connection closed")
