"""Shared pytest fixtures.

Tests do not start the FastAPI lifespan (which requires MongoDB). Integration
verification is done against a live stack - see docs/development/development-workflow.md.
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture()
def client() -> TestClient:
    return TestClient(create_app())
