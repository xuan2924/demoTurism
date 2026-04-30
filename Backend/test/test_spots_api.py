from __future__ import annotations

from unittest.mock import patch

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from httpx import ASGITransport, AsyncClient

from Backend.config.db_config import get_db
from Backend.main import app


@pytest.fixture(autouse=True)
def override_db_dependency():
    async def _fake_get_db():
        yield object()

    app.dependency_overrides[get_db] = _fake_get_db
    yield
    app.dependency_overrides.pop(get_db, None)


@pytest.mark.asyncio
async def test_spots_all_returns_id_name_and_initial():
    transport = ASGITransport(app=app)
    rows = [
        (23, "黄山风景区", "H"),
        (169, "北京大学", "B"),
    ]

    with patch("Backend.routers.spots.get_all_spots", return_value=rows):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/all")

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == [
        {"id": 23, "name": "黄山风景区", "initial": "H"},
        {"id": 169, "name": "北京大学", "initial": "B"},
    ]
