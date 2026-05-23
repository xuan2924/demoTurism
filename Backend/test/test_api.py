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
async def test_hot_topk_overflow_returns_400_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/spots/hot", params={"topK": 51})
    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_route_invalid_strategy_returns_400_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/outdoor",
            json={
                "spot": "颐和园",
                "origin": 1,
                "destination": 2,
                "waypoints": [],
                "strategy": "foot",
            },
        )
    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_route_waypoints_too_many_returns_400_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/outdoor",
            json={
                "spot": "颐和园",
                "origin": 1,
                "destination": 2,
                "waypoints": [1, 2, 3, 4, 5, 6],
                "strategy": "distance",
            },
        )
    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_route_spot_not_found_returns_404_with_envelope():
    transport = ASGITransport(app=app)
    with patch("Backend.routers.router.load_navigation_id_by_name", return_value=None):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/route/outdoor",
                json={
                    "spot": "不存在",
                    "origin": 1,
                    "destination": 2,
                    "waypoints": [],
                    "strategy": "distance",
                },
            )
    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["data"] is None


@pytest.mark.asyncio
async def test_indoor_buildings_returns_default_building_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/indoor/buildings")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["message"] == "success"
    assert body["data"] == [{
        "id": "default",
        "name": "默认室内建筑",
        "floors": ["1L", "2L", "3L"],
    }]


@pytest.mark.asyncio
async def test_indoor_map_unknown_building_returns_404_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/indoor/buildings/unknown/map")
    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["data"] is None


@pytest.mark.asyncio
async def test_indoor_route_success_returns_shortest_distance_route():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/indoor",
            json={
                "buildingId": "default",
                "origin": 1,
                "destination": 5,
                "waypoints": [],
                "strategy": "distance",
            },
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["order"] == [1, 5]
    assert body["data"]["segments"][0]["nodeIds"] == [1, 2, 4, 5]


@pytest.mark.asyncio
async def test_indoor_route_waypoints_too_many_returns_400_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/indoor",
            json={
                "buildingId": "default",
                "origin": 1,
                "destination": 5,
                "waypoints": [1, 2, 3, 4, 5, 6],
                "strategy": "distance",
            },
        )
    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_indoor_route_unknown_node_returns_404_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/indoor",
            json={
                "buildingId": "default",
                "origin": 999,
                "destination": 5,
                "waypoints": [],
                "strategy": "distance",
            },
        )
    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["data"] is None


@pytest.mark.asyncio
async def test_spots_osm_not_found_returns_404_with_envelope():
    transport = ASGITransport(app=app)
    with patch("Backend.routers.spots.load_navigation_id_by_name", return_value=None):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/osm", params={"name": "不存在"})
    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["data"] is None


@pytest.mark.asyncio
async def test_nearest_spot_found():
    transport = ASGITransport(app=app)
    with patch("Backend.routers.spots.get_nearest_spot", return_value="颐和园"):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/nearest", params={"lat": 39.9, "lon": 116.4})
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["name"] == "颐和园"


@pytest.mark.asyncio
async def test_nearest_spot_not_found():
    transport = ASGITransport(app=app)
    with patch("Backend.routers.spots.get_nearest_spot", return_value=None):
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/nearest", params={"lat": 0.0, "lon": 0.0})
    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert "您当前不在支持的景区中" in body["message"]
