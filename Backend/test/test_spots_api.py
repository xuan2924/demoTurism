from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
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


@pytest.mark.asyncio
async def test_spots_recommend_returns_names_for_authenticated_user():
    transport = ASGITransport(app=app)
    current_user = SimpleNamespace(tag=["自然风光", "摄影出片"])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch(
            "Backend.routers.spots.get_recommended_spots",
            return_value=["颐和园", "圆明园", "北京大学"],
        ) as mock_get_recommended_spots,
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/spots/recommend",
                params={"topK": 3},
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == [
        {"name": "颐和园"},
        {"name": "圆明园"},
        {"name": "北京大学"},
    ]
    mock_get_recommended_spots.assert_awaited_once()
    assert mock_get_recommended_spots.await_args.args[1] == ["自然风光", "摄影出片"]
    assert mock_get_recommended_spots.await_args.args[2] == 3


@pytest.mark.asyncio
async def test_spots_recommend_requires_authentication():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/spots/recommend", params={"topK": 3})

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_spot_image_returns_file(tmp_path: Path):
    transport = ASGITransport(app=app)
    image_path = tmp_path / "1.jpg"
    image_path.write_bytes(b"fake-image-bytes")

    with patch("Backend.routers.spots.resolve_spot_image_path", return_value=image_path):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/1/image")

    assert resp.status_code == 200
    assert resp.content == b"fake-image-bytes"
    assert resp.headers["content-type"].startswith("image/jpeg")


@pytest.mark.asyncio
async def test_spot_detail_returns_metadata():
    transport = ASGITransport(app=app)
    row = {
        "id": 23,
        "name": "颐和园",
        "initial": "Y",
        "description": "皇家园林",
        "tags": ["自然风光", "摄影出片"],
        "ratingAvg": 4.9,
        "ratingCount": 12840,
        "imageUrl": "/api/spots/23/image",
    }

    with patch("Backend.routers.spots.get_spot_detail", return_value=row):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/23/detail")

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == row


@pytest.mark.asyncio
async def test_spot_detail_not_found_returns_404_with_envelope():
    transport = ASGITransport(app=app)

    with patch("Backend.routers.spots.get_spot_detail", return_value=None):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/999999/detail")

    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["message"] == "景区不存在"
    assert body["data"] is None


@pytest.mark.asyncio
async def test_spot_detail_invalid_id_returns_400_with_envelope():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/spots/0/detail")

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_spot_image_not_found_returns_404_with_envelope():
    transport = ASGITransport(app=app)

    with patch("Backend.routers.spots.resolve_spot_image_path", return_value=None):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/999999/image")

    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["message"] == "图片不存在"
    assert body["data"] is None
