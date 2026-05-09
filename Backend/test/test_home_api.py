from __future__ import annotations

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
async def test_home_hot_ranking_returns_full_items():
    transport = ASGITransport(app=app)
    rows = [
        {
            "id": 23,
            "name": "颐和园",
            "ratingAvg": 4.9,
            "ratingCount": 12840,
            "description": "皇家园林",
        },
        {
            "id": 169,
            "name": "北京大学",
            "ratingAvg": 4.8,
            "ratingCount": 6210,
            "description": "校园漫游",
        },
    ]

    with patch("Backend.routers.home.get_hot_ranking_spots", return_value=rows):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/home/hot-ranking", params={"topK": 2})

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == rows


@pytest.mark.asyncio
async def test_home_hot_ranking_topk_overflow_returns_400_with_envelope():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/home/hot-ranking", params={"topK": 501})

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_home_recommend_ranking_returns_full_items_for_authenticated_user():
    transport = ASGITransport(app=app)
    rows = [
        {
            "id": 23,
            "name": "颐和园",
            "initial": "Y",
            "description": "皇家园林",
            "tags": ["自然风光", "摄影出片"],
            "ratingAvg": 4.9,
            "ratingCount": 12840,
            "matchingTagCount": 2,
        },
        {
            "id": 169,
            "name": "北京大学",
            "initial": "B",
            "description": "校园漫游",
            "tags": ["学习参观", "城市漫游"],
            "ratingAvg": 4.8,
            "ratingCount": 6210,
            "matchingTagCount": 1,
        },
    ]

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=SimpleNamespace(tag=["自然风光", "摄影出片"])),
        patch("Backend.routers.home.get_recommend_ranking_spots", return_value=rows) as mock_get_recommend_ranking_spots,
    ):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/home/recommend-ranking",
                params={"topK": 2},
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == rows
    mock_get_recommend_ranking_spots.assert_awaited_once()
    assert mock_get_recommend_ranking_spots.await_args.args[1] == ["自然风光", "摄影出片"]
    assert mock_get_recommend_ranking_spots.await_args.args[2] == 2


@pytest.mark.asyncio
async def test_home_recommend_ranking_requires_authentication():
    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/home/recommend-ranking", params={"topK": 3})

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_home_recommend_ranking_topk_overflow_returns_400_with_envelope():
    transport = ASGITransport(app=app)

    with patch("Backend.utils.auth.users.get_user_by_token", return_value=SimpleNamespace(tag=["自然风光"])):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/home/recommend-ranking",
                params={"topK": 501},
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None
