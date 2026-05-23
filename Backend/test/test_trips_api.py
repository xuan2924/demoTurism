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


def _make_user(user_id: int = 10001):
    return SimpleNamespace(
        id=user_id,
        phone="13800138000",
        password="$2b$12$hashed",
        nickname="user-13800138000",
        tag=[],
        visited_spots=[],
    )


def _trip_detail_payload():
    return {
        "id": 501,
        "title": "同济大学参观点路线",
        "spotId": 169,
        "spotName": "同济大学",
        "source": "navigation",
        "strategy": "distance",
        "status": "planned",
        "totalDistance": 860,
        "totalDuration": 720,
        "createdAt": "2026-05-22T12:00:00",
        "updatedAt": "2026-05-22T12:00:00",
        "stops": [
            {
                "id": 9001,
                "internalPointId": 1001,
                "internalPointName": "校门",
                "displayOrder": 1,
                "checkedIn": False,
                "checkedInAt": None,
            },
            {
                "id": 9002,
                "internalPointId": 1002,
                "internalPointName": "教学楼",
                "displayOrder": 2,
                "checkedIn": True,
                "checkedInAt": "2026-05-22T12:15:00",
            },
        ],
    }


def _multi_segment_trip_detail_payload():
    return {
        "id": 601,
        "title": "圆明园-故宫-颐和园行程",
        "spotId": 23,
        "spotName": "圆明园",
        "source": "manual",
        "strategy": "distance",
        "status": "planned",
        "totalDistance": None,
        "totalDuration": None,
        "createdAt": "2026-05-22T12:00:00",
        "updatedAt": "2026-05-22T12:00:00",
        "stops": [
            {
                "id": 9101,
                "internalPointId": 1101,
                "internalPointName": "圆明园A",
                "displayOrder": 1,
                "checkedIn": False,
                "checkedInAt": None,
            },
            {
                "id": 9102,
                "internalPointId": 1102,
                "internalPointName": "圆明园B",
                "displayOrder": 2,
                "checkedIn": False,
                "checkedInAt": None,
            },
        ],
        "segments": [
            {
                "id": 7001,
                "spotId": 23,
                "spotName": "圆明园",
                "displayOrder": 1,
                "stops": [
                    {
                        "id": 9101,
                        "internalPointId": 1101,
                        "internalPointName": "圆明园A",
                        "displayOrder": 1,
                        "checkedIn": False,
                        "checkedInAt": None,
                    },
                    {
                        "id": 9102,
                        "internalPointId": 1102,
                        "internalPointName": "圆明园B",
                        "displayOrder": 2,
                        "checkedIn": False,
                        "checkedInAt": None,
                    },
                ],
            },
            {
                "id": 7002,
                "spotId": 24,
                "spotName": "故宫",
                "displayOrder": 2,
                "stops": [
                    {
                        "id": 9201,
                        "internalPointId": 2101,
                        "internalPointName": "故宫A",
                        "displayOrder": 1,
                        "checkedIn": False,
                        "checkedInAt": None,
                    },
                    {
                        "id": 9202,
                        "internalPointId": 2102,
                        "internalPointName": "故宫B",
                        "displayOrder": 2,
                        "checkedIn": False,
                        "checkedInAt": None,
                    },
                ],
            },
        ],
    }


@pytest.mark.asyncio
async def test_create_trip_returns_detail_with_ordered_internal_stops():
    current_user = _make_user()
    payload = {
        "title": "同济大学参观点路线",
        "spotId": 169,
        "spotName": "同济大学",
        "source": "navigation",
        "strategy": "distance",
        "totalDistance": 860,
        "totalDuration": 720,
        "stops": [
            {"internalPointId": 1001, "internalPointName": "校门", "displayOrder": 1},
            {"internalPointId": 1002, "internalPointName": "教学楼", "displayOrder": 2},
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.trips.create_trip", return_value=_trip_detail_payload()) as mock_create,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/trips",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["stops"][0]["internalPointName"] == "校门"
    assert body["data"]["stops"][1]["displayOrder"] == 2
    mock_create.assert_awaited_once()
    assert mock_create.await_args.args[1] == current_user.id


@pytest.mark.asyncio
async def test_create_trip_accepts_multi_spot_segments():
    current_user = _make_user()
    payload = {
        "title": "圆明园-故宫-颐和园行程",
        "source": "manual",
        "strategy": "distance",
        "segments": [
            {
                "spotId": 23,
                "spotName": "圆明园",
                "displayOrder": 1,
                "stops": [
                    {"internalPointId": 1101, "internalPointName": "圆明园A", "displayOrder": 1},
                    {"internalPointId": 1102, "internalPointName": "圆明园B", "displayOrder": 2},
                ],
            },
            {
                "spotId": 24,
                "spotName": "故宫",
                "displayOrder": 2,
                "stops": [
                    {"internalPointId": 2101, "internalPointName": "故宫A", "displayOrder": 1},
                    {"internalPointId": 2102, "internalPointName": "故宫B", "displayOrder": 2},
                ],
            },
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.trips.create_trip", return_value=_multi_segment_trip_detail_payload()) as mock_create,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/trips",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["data"]["segments"][0]["spotName"] == "圆明园"
    assert body["data"]["segments"][1]["stops"][0]["internalPointName"] == "故宫A"
    normalized_payload = mock_create.await_args.args[2]
    assert normalized_payload["spotId"] == 23
    assert normalized_payload["spotName"] == "圆明园"
    assert normalized_payload["segments"][1]["stops"][1]["displayOrder"] == 2


@pytest.mark.asyncio
async def test_create_trip_accepts_segment_without_internal_stops():
    current_user = _make_user()
    payload = {
        "title": "北京邮电大学-故宫行程",
        "source": "manual",
        "segments": [
            {
                "spotId": 169,
                "spotName": "北京邮电大学",
                "displayOrder": 1,
                "stops": [],
            },
            {
                "spotId": 24,
                "spotName": "故宫",
                "displayOrder": 2,
                "stops": [
                    {"internalPointId": 2101, "internalPointName": "故宫A", "displayOrder": 1},
                ],
            },
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.trips.create_trip", return_value=_multi_segment_trip_detail_payload()) as mock_create,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/trips",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 200
    normalized_payload = mock_create.await_args.args[2]
    assert normalized_payload["segments"][0]["stops"] == []


@pytest.mark.asyncio
async def test_create_trip_rejects_duplicate_segment_display_order():
    current_user = _make_user()
    payload = {
        "title": "重复景区段",
        "source": "manual",
        "segments": [
            {
                "spotId": 23,
                "spotName": "圆明园",
                "displayOrder": 1,
                "stops": [{"internalPointId": 1101, "internalPointName": "圆明园A", "displayOrder": 1}],
            },
            {
                "spotId": 24,
                "spotName": "故宫",
                "displayOrder": 1,
                "stops": [{"internalPointId": 2101, "internalPointName": "故宫A", "displayOrder": 1}],
            },
        ],
    }

    with patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/trips",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 400
    assert resp.json()["code"] == 400


@pytest.mark.asyncio
async def test_create_trip_rejects_duplicate_internal_points():
    current_user = _make_user()
    payload = {
        "title": "重复路线",
        "spotId": 169,
        "spotName": "同济大学",
        "source": "manual",
        "stops": [
            {"internalPointId": 1001, "internalPointName": "校门", "displayOrder": 1},
            {"internalPointId": 1001, "internalPointName": "校门", "displayOrder": 2},
        ],
    }

    with patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/trips",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 400
    assert resp.json()["code"] == 400


@pytest.mark.asyncio
async def test_list_my_trips_requires_authentication():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/auth/me/trips")

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_list_my_trips_returns_summaries():
    current_user = _make_user()
    list_payload = {
        "page": 1,
        "pageSize": 10,
        "total": 1,
        "items": [
            {
                "id": 501,
                "title": "同济大学参观点路线",
                "spotName": "同济大学",
                "status": "planned",
                "source": "navigation",
                "strategy": "distance",
                "stopCount": 2,
                "checkedInCount": 1,
                "totalDistance": 860,
                "totalDuration": 720,
                "createdAt": "2026-05-22T12:00:00",
                "updatedAt": "2026-05-22T12:00:00",
            }
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.trips.list_user_trips", return_value=list_payload) as mock_list,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/auth/me/trips",
                headers={"Authorization": "valid-token"},
                params={"page": 1, "pageSize": 10},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["data"]["items"][0]["checkedInCount"] == 1
    assert "stops" not in body["data"]["items"][0]
    mock_list.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_trip_detail_returns_only_current_users_trip():
    current_user = _make_user()

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.trips.get_trip_detail_for_user", return_value=_trip_detail_payload()) as mock_get,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/auth/me/trips/501",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == 501
    mock_get.assert_awaited_once()
    assert mock_get.await_args.args[2] == current_user.id


@pytest.mark.asyncio
async def test_toggle_trip_stop_checkin_returns_updated_stop():
    current_user = _make_user()
    stop_payload = {
        "id": 9001,
        "internalPointId": 1001,
        "internalPointName": "校门",
        "displayOrder": 1,
        "checkedIn": True,
        "checkedInAt": "2026-05-22T12:20:00",
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.trips.update_trip_stop_checkin", return_value=stop_payload) as mock_update,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.patch(
                "/api/auth/me/trips/501/stops/9001",
                headers={"Authorization": "valid-token"},
                json={"checkedIn": True},
            )

    assert resp.status_code == 200
    assert resp.json()["data"]["checkedIn"] is True
    mock_update.assert_awaited_once()
    assert mock_update.await_args.args[4] is True


@pytest.mark.asyncio
async def test_delete_trip_for_user_returns_deleted_true():
    current_user = _make_user()

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.trips.delete_trip_for_user", return_value={"id": 501, "deleted": True}) as mock_delete,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/auth/me/trips/501",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    assert resp.json()["data"] == {"id": 501, "deleted": True}
    mock_delete.assert_awaited_once()
