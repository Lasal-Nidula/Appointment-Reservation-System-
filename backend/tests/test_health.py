"""Health endpoint and shared HTTP error-contract tests."""

from __future__ import annotations

import importlib
from typing import Any

import pytest
from fastapi.testclient import TestClient

health_router = importlib.import_module("app.api.v1.health.router")


def _set_db_state(monkeypatch: pytest.MonkeyPatch, connected: bool) -> None:
    async def fake_check() -> bool:
        return connected

    monkeypatch.setattr(health_router, "check_database_connection", fake_check)


def test_health_returns_200_when_database_connected(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _set_db_state(monkeypatch, True)
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "BookSync API",
        "database": "connected",
    }
    assert response.headers["X-Request-ID"]


def test_health_returns_503_when_database_unavailable(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _set_db_state(monkeypatch, False)
    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json()["database"] == "disconnected"
    assert response.json()["status"] == "degraded"


def test_unknown_route_uses_error_envelope(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    _set_db_state(monkeypatch, True)
    response = client.get("/api/v1/does-not-exist")

    assert response.status_code == 404
    body: dict[str, Any] = response.json()
    assert body["error"]["code"] == "not_found"
    assert body["error"]["request_id"] == response.headers["X-Request-ID"]


def test_root_endpoint(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "BookSync API"
    assert response.json()["health"] == "/api/v1/health"
