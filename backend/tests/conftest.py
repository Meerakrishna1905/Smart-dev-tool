import asyncio
from typing import AsyncGenerator
import pytest
from httpx import ASGITransport, AsyncClient
from unittest.mock import MagicMock, AsyncMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.api.deps import get_db


@pytest.fixture
def mock_db() -> MagicMock:
    """Fixture to provide a mocked AsyncSession for database interactions."""
    db = MagicMock(spec=AsyncSession)
    db.execute = AsyncMock()
    db.add = MagicMock()
    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    db.refresh = AsyncMock()
    db.close = AsyncMock()
    return db


from fastapi.testclient import TestClient

@pytest.fixture
def client(mock_db):
    """Fixture to provide a test client with mocked DB dependency."""
    async def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()

