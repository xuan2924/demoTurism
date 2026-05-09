from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch

import pytest
from sqlalchemy.dialects import mysql

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from httpx import ASGITransport, AsyncClient

from Backend.config.db_config import get_db
from Backend.main import app
from Backend.model.user import User


@pytest.fixture(autouse=True)
def override_db_dependency():
    async def _fake_get_db():
        yield object()

    app.dependency_overrides[get_db] = _fake_get_db
    yield
    app.dependency_overrides.pop(get_db, None)


def _make_user(
    user_id: int = 10001,
    phone: str = "13800138000",
    password: str = "$2b$12$hashed",
    nickname: str = "13800138000",
    tag=None,
    visited_spots=None,
    last_login_at: str = "2026-04-30T13:10:00Z",
):
    return SimpleNamespace(
        id=user_id,
        phone=phone,
        password=password,
        nickname=nickname,
        tag=tag,
        visited_spots=visited_spots if visited_spots is not None else [],
        last_login_at=last_login_at,
    )


@pytest.mark.asyncio
async def test_register_success_returns_auth_payload():
    user = _make_user(last_login_at="2026-04-30T13:00:00Z")
    token = SimpleNamespace(token="register-token", expired_at="2026-05-07T13:00:00Z")

    with (
        patch("Backend.routers.auth.users.get_user_by_phone", return_value=None),
        patch("Backend.routers.auth.users.create_user", return_value=user),
        patch("Backend.routers.auth.users.create_token", return_value=token),
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/register",
                json={"phone": "13800138000", "password": "abc123456"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["token"] == "register-token"
    assert body["data"]["userInfo"]["phone"] == "13800138000"


@pytest.mark.asyncio
async def test_register_duplicate_phone_returns_400():
    with patch("Backend.routers.auth.users.get_user_by_phone", return_value=_make_user()):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/register",
                json={"phone": "13800138000", "password": "abc123456"},
            )

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_login_success_returns_auth_payload():
    user = _make_user(tag=["自然风光"], visited_spots=[23])
    refreshed_user = _make_user(tag=["自然风光"], visited_spots=[23], last_login_at="2026-04-30T13:20:00Z")
    token = SimpleNamespace(token="login-token", expired_at="2026-05-07T13:20:00Z")

    with (
        patch("Backend.routers.auth.users.get_user_by_phone", side_effect=[user]),
        patch("Backend.routers.auth.verify_password", return_value=True),
        patch("Backend.routers.auth.users.update_last_login_at", return_value=None),
        patch("Backend.routers.auth.users.get_user_by_id", return_value=refreshed_user),
        patch("Backend.routers.auth.users.create_token", return_value=token),
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/login",
                json={"phone": "13800138000", "password": "abc123456"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["data"]["token"] == "login-token"
    assert body["data"]["userInfo"]["visitedSpots"] == [23]


@pytest.mark.asyncio
async def test_login_invalid_credentials_returns_401():
    user = _make_user()
    with (
        patch("Backend.routers.auth.users.get_user_by_phone", return_value=user),
        patch("Backend.routers.auth.verify_password", return_value=False),
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/login",
                json={"phone": "13800138000", "password": "badpass1"},
            )

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_me_returns_current_user():
    current_user = _make_user(tag=None, visited_spots=[23, 169])
    with patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/auth/me",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["data"]["tag"] == []
    assert body["data"]["visitedSpots"] == [23, 169]


@pytest.mark.asyncio
async def test_me_invalid_token_returns_401():
    with patch("Backend.utils.auth.users.get_user_by_token", return_value=None):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/auth/me",
                headers={"Authorization": "bad-token"},
            )

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_logout_success_revokes_token():
    current_user = _make_user()
    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.users.revoke_token", return_value=True),
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/logout",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] is None


@pytest.mark.asyncio
async def test_add_interest_tags_returns_updated_user():
    current_user = _make_user(tag=["自然风光", "城市漫游"])
    updated_user = _make_user(tag=["自然风光", "城市漫游", "摄影出片"])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.users.update_user_tags", return_value=updated_user) as mock_update_tags,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/tags",
                headers={"Authorization": "valid-token"},
                json={"tags": ["摄影出片", "自然风光"]},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["tag"] == ["自然风光", "城市漫游", "摄影出片"]
    mock_update_tags.assert_awaited_once()
    assert mock_update_tags.await_args.args[2] == ["自然风光", "城市漫游", "摄影出片"]


@pytest.mark.asyncio
async def test_add_interest_tags_invalid_candidate_returns_400():
    current_user = _make_user(tag=["自然风光"])

    with patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/tags",
                headers={"Authorization": "valid-token"},
                json={"tags": ["火锅爱好者"]},
            )

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["message"] == "兴趣标签不合法"
    assert body["data"] is None


@pytest.mark.asyncio
async def test_remove_interest_tags_invalid_candidate_returns_400():
    current_user = _make_user(tag=["自然风光", "城市漫游", "摄影出片"])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.users.update_user_tags") as mock_update_tags,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/auth/me/tags",
                headers={"Authorization": "valid-token"},
                json={"tags": ["摄影出片", "不存在标签"]},
            )

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["message"] == "兴趣标签不合法"
    mock_update_tags.assert_not_called()


@pytest.mark.asyncio
async def test_remove_interest_tags_ignores_missing_existing_tags():
    current_user = _make_user(tag=["自然风光", "城市漫游", "摄影出片"])
    updated_user = _make_user(tag=["自然风光", "摄影出片"])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.users.update_user_tags", return_value=updated_user) as mock_update_tags,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/auth/me/tags",
                headers={"Authorization": "valid-token"},
                json={"tags": ["城市漫游", "城市漫游", "学习参观"]},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["tag"] == ["自然风光", "摄影出片"]
    mock_update_tags.assert_awaited_once()
    assert mock_update_tags.await_args.args[2] == ["自然风光", "摄影出片"]


@pytest.mark.asyncio
async def test_remove_interest_tags_returns_empty_list_after_removing_all_tags():
    current_user = _make_user(tag=["自然风光"])
    updated_user = _make_user(tag=None)

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.users.update_user_tags", return_value=updated_user) as mock_update_tags,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/auth/me/tags",
                headers={"Authorization": "valid-token"},
                json={"tags": ["自然风光"]},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["tag"] == []
    mock_update_tags.assert_awaited_once()
    assert mock_update_tags.await_args.args[2] == []


def test_user_tag_json_column_binds_none_as_sql_null():
    processor = User.__table__.c.tag.type.bind_processor(mysql.dialect())
    assert processor is not None
    assert processor(None) is None


@pytest.mark.asyncio
async def test_add_checkin_returns_updated_user():
    current_user = _make_user(tag=["自然风光"], visited_spots=[23])
    updated_user = _make_user(tag=["自然风光"], visited_spots=[23, 169])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.get_nearest_spot", return_value="同济大学"),
        patch("Backend.routers.auth.load_navigation_id_by_name", return_value=169),
        patch("Backend.routers.auth.users.update_user_visited_spots", return_value=updated_user) as mock_update_visited,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/checkins",
                headers={"Authorization": "valid-token"},
                json={"lat": 31.2849, "lon": 121.5021},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["spotId"] == 169
    assert body["data"]["spotName"] == "同济大学"
    assert body["data"]["alreadyCheckedIn"] is False
    assert body["data"]["userInfo"]["visitedSpots"] == [23, 169]
    mock_update_visited.assert_awaited_once()
    assert mock_update_visited.await_args.args[2] == [23, 169]


@pytest.mark.asyncio
async def test_add_checkin_is_idempotent_for_existing_spot():
    current_user = _make_user(tag=["自然风光"], visited_spots=[23, 169])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.get_nearest_spot", return_value="同济大学"),
        patch("Backend.routers.auth.load_navigation_id_by_name", return_value=169),
        patch("Backend.routers.auth.users.update_user_visited_spots") as mock_update_visited,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/checkins",
                headers={"Authorization": "valid-token"},
                json={"lat": 31.2849, "lon": 121.5021},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["alreadyCheckedIn"] is True
    assert body["data"]["userInfo"]["visitedSpots"] == [23, 169]
    mock_update_visited.assert_not_called()


@pytest.mark.asyncio
async def test_remove_checkin_returns_updated_user():
    current_user = _make_user(tag=["鑷劧椋庡厜"], visited_spots=[23, 169])
    updated_user = _make_user(tag=["鑷劧椋庡厜"], visited_spots=[23])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.users.update_user_visited_spots", return_value=updated_user) as mock_update_visited,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/auth/me/checkins/169",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["spotId"] == 169
    assert body["data"]["removed"] is True
    assert body["data"]["userInfo"]["visitedSpots"] == [23]
    mock_update_visited.assert_awaited_once()
    assert mock_update_visited.await_args.args[2] == [23]


@pytest.mark.asyncio
async def test_remove_checkin_is_idempotent_when_spot_missing():
    current_user = _make_user(tag=["鑷劧椋庡厜"], visited_spots=[23])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.users.update_user_visited_spots") as mock_update_visited,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/auth/me/checkins/169",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["spotId"] == 169
    assert body["data"]["removed"] is False
    assert body["data"]["userInfo"]["visitedSpots"] == [23]
    mock_update_visited.assert_not_called()


@pytest.mark.asyncio
async def test_add_checkin_returns_404_when_user_not_in_supported_spot():
    current_user = _make_user(tag=["自然风光"], visited_spots=[23])

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.auth.get_nearest_spot", return_value=None),
        patch("Backend.routers.auth.users.update_user_visited_spots") as mock_update_visited,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/checkins",
                headers={"Authorization": "valid-token"},
                json={"lat": 0.0, "lon": 0.0},
            )

    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert "您当前不在支持的景区中" in body["message"]
    mock_update_visited.assert_not_called()
