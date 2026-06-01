from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import ANY, patch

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


def _make_user(
    user_id: int = 10001,
    nickname: str = "user-13800138000",
    tag: list[str] | None = None,
):
    return SimpleNamespace(
        id=user_id,
        phone="13800138000",
        password="$2b$12$hashed",
        nickname=nickname,
        tag=list(tag or []),
        visited_spots=[],
        last_login_at="2026-05-06T18:00:00Z",
    )


@pytest.mark.asyncio
async def test_upload_travel_note_image_returns_jpg_url():
    current_user = _make_user()

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch(
            "Backend.routers.travel_notes.save_uploaded_travel_note_image",
            return_value="/comment-img/20260506182000-10001-1.jpg",
        ) as mock_save,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/travel-notes/images",
                headers={"Authorization": "valid-token"},
                data={"usage": "cover"},
                files={"file": ("cover.png", b"fake-image-bytes", "image/png")},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["url"] == "/comment-img/20260506182000-10001-1.jpg"
    mock_save.assert_awaited_once()


@pytest.mark.asyncio
async def test_upload_travel_note_image_requires_auth():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/travel-notes/images",
            data={"usage": "cover"},
            files={"file": ("cover.png", b"fake-image-bytes", "image/png")},
        )

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_create_travel_note_returns_detail_payload():
    current_user = _make_user()
    created_note = {
        "id": 3001,
        "author": {"userId": 10001, "nickname": "user-13800138000"},
        "title": "One day in Beijing",
        "coverImage": "/comment-img/20260506182000-10001-1.jpg",
        "intro": "Intro",
        "outro": "Outro",
        "createdAt": "2026-05-06T18:20:00Z",
        "reviews": [
            {
                "id": 9001,
                "spotId": 101,
                "spotName": "BUPT",
                "score": 4,
                "content": "First section",
                "images": ["/comment-img/20260506182001-10001-1.jpg"],
                "displayOrder": 1,
                "createdAt": "2026-05-06T18:20:00Z",
                "updatedAt": "2026-05-06T18:20:00Z",
            }
        ],
    }

    payload = {
        "title": "One day in Beijing",
        "coverImage": "/comment-img/20260506182000-10001-1.jpg",
        "intro": "Intro",
        "outro": "Outro",
        "reviews": [
            {
                "spotId": 101,
                "score": 4,
                "content": "First section",
                "images": ["/comment-img/20260506182001-10001-1.jpg"],
                "displayOrder": 1,
            }
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.travel_notes.create_travel_note", return_value=created_note) as mock_create,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/travel-notes",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["intro"] == "Intro"
    assert body["data"]["reviews"][0]["content"] == "First section"
    mock_create.assert_awaited_once()


@pytest.mark.asyncio
async def test_generate_travel_note_review_content_returns_ai_payload():
    current_user = _make_user()
    payload = {
        "title": "北京半日游",
        "intro": "上午想轻松逛逛",
        "reviews": [
            {
                "localId": "review-1",
                "spotId": 101,
                "spotName": "北京邮电大学",
                "displayOrder": 1,
            },
            {
                "localId": "review-2",
                "spotId": 102,
                "spotName": "故宫",
                "internalPointName": "太和殿",
                "displayOrder": 2,
            },
        ],
    }

    generated_payload = {
        "reviews": [
            {"localId": "review-1", "content": "第一段 AI 文案"},
            {"localId": "review-2", "content": "第二段 AI 文案"},
        ]
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch(
            "Backend.routers.travel_notes.generate_travel_note_review_content",
            return_value=generated_payload,
        ) as mock_generate,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/travel-notes/ai-review-content",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["reviews"][0]["content"] == "第一段 AI 文案"
    assert body["data"]["reviews"][1]["localId"] == "review-2"
    mock_generate.assert_awaited_once()


@pytest.mark.asyncio
async def test_generate_travel_note_review_content_requires_auth():
    payload = {
        "title": "北京半日游",
        "intro": "上午想轻松逛逛",
        "reviews": [
            {
                "localId": "review-1",
                "spotId": 101,
                "spotName": "北京邮电大学",
                "displayOrder": 1,
            }
        ],
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/auth/me/travel-notes/ai-review-content",
            json=payload,
        )

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_create_travel_note_accepts_internal_point_metadata():
    current_user = _make_user()
    created_note = {
        "id": 3002,
        "author": {"userId": 10001, "nickname": "user-13800138000"},
        "title": "同济路线日记",
        "coverImage": "/comment-img/cover.jpg",
        "intro": "Intro",
        "outro": "Outro",
        "createdAt": "2026-05-22T18:20:00Z",
        "reviews": [
            {
                "id": 9101,
                "spotId": 169,
                "spotName": "同济大学",
                "navigationId": 169,
                "internalPointId": 1001,
                "internalPointName": "校门",
                "score": 5,
                "content": "First section",
                "images": [],
                "displayOrder": 1,
                "createdAt": "2026-05-22T18:20:00Z",
                "updatedAt": "2026-05-22T18:20:00Z",
            }
        ],
    }
    payload = {
        "title": "同济路线日记",
        "coverImage": "/comment-img/cover.jpg",
        "intro": "Intro",
        "outro": "Outro",
        "reviews": [
            {
                "spotId": 169,
                "navigationId": 169,
                "internalPointId": 1001,
                "internalPointName": "校门",
                "score": 5,
                "content": "First section",
                "images": [],
                "displayOrder": 1,
            }
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.travel_notes.create_travel_note", return_value=created_note) as mock_create,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/auth/me/travel-notes",
                headers={"Authorization": "valid-token"},
                json=payload,
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["data"]["reviews"][0]["internalPointName"] == "校门"
    review_payload = mock_create.await_args.args[2]["reviews"][0]
    assert review_payload["navigationId"] == 169
    assert review_payload["internalPointId"] == 1001


@pytest.mark.asyncio
async def test_list_my_travel_notes_omits_intro():
    current_user = _make_user()
    list_payload = {
        "page": 1,
        "pageSize": 10,
        "total": 1,
        "items": [
            {
                "id": 3001,
                "title": "One day in Beijing",
                "coverImage": "/comment-img/20260506182000-10001-1.jpg",
                "spotCount": 2,
                "createdAt": "2026-05-06T18:20:00Z",
            }
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.travel_notes.list_user_travel_notes", return_value=list_payload) as mock_list,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/auth/me/travel-notes",
                headers={"Authorization": "valid-token"},
                params={"page": 1, "pageSize": 10},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert "intro" not in body["data"]["items"][0]
    mock_list.assert_awaited_once()


@pytest.mark.asyncio
async def test_list_public_travel_notes_returns_author_summary():
    list_payload = {
        "page": 1,
        "pageSize": 10,
        "total": 2,
        "items": [
            {
                "id": 1006,
                "title": "Xi'an old city walk",
                "coverImage": "https://example.com/xian.jpg",
                "spotCount": 1,
                "createdAt": "2026-05-05T10:30:00Z",
                "likeCount": 12,
                "likedByMe": False,
                "author": {"userId": 3, "nickname": "seed-user-3"},
            }
        ],
    }

    with patch("Backend.routers.travel_notes.list_public_travel_notes", return_value=list_payload) as mock_list:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/travel-notes", params={"page": 1, "pageSize": 10})

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["items"][0]["author"]["nickname"] == "seed-user-3"
    assert body["data"]["items"][0]["likeCount"] == 12
    assert body["data"]["items"][0]["likedByMe"] is False
    assert "intro" not in body["data"]["items"][0]
    mock_list.assert_awaited_once()
    assert mock_list.await_args.args == (ANY, 1, 10, None, None)


@pytest.mark.asyncio
async def test_list_public_travel_notes_defaults_page_size_to_twenty():
    list_payload = {
        "page": 1,
        "pageSize": 20,
        "total": 0,
        "items": [],
    }

    with patch("Backend.routers.travel_notes.list_public_travel_notes", return_value=list_payload) as mock_list:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/travel-notes")

    assert resp.status_code == 200
    mock_list.assert_awaited_once()
    assert mock_list.await_args.args == (ANY, 1, 20, None, None)


@pytest.mark.asyncio
async def test_list_public_travel_notes_with_auth_returns_liked_by_me():
    current_user = _make_user(tag=["自然风光", "摄影出片"])
    list_payload = {
        "page": 1,
        "pageSize": 10,
        "total": 1,
        "items": [
            {
                "id": 1001,
                "title": "北京中轴线暴走一日",
                "coverImage": "https://example.com/beijing.jpg",
                "spotCount": 3,
                "createdAt": "2026-05-01T09:00:00Z",
                "likeCount": 24,
                "likedByMe": True,
                "author": {"userId": 1, "nickname": "seed-user-1"},
            }
        ],
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.travel_notes.list_public_travel_notes", return_value=list_payload) as mock_list,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(
                "/api/travel-notes",
                headers={"Authorization": "valid-token"},
                params={"page": 1, "pageSize": 20},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["items"][0]["likedByMe"] is True
    mock_list.assert_awaited_once()
    assert mock_list.await_args.args == (ANY, 1, 20, current_user.id, ["自然风光", "摄影出片"])


@pytest.mark.asyncio
async def test_get_travel_note_detail_returns_full_note():
    detail_payload = {
        "id": 3001,
        "author": {"userId": 10001, "nickname": "user-13800138000"},
        "title": "One day in Beijing",
        "coverImage": "/comment-img/20260506182000-10001-1.jpg",
        "intro": "Intro",
        "outro": "Outro",
        "createdAt": "2026-05-06T18:20:00Z",
        "likeCount": 8,
        "likedByMe": True,
        "reviews": [
            {
                "id": 9001,
                "spotId": 101,
                "spotName": "BUPT",
                "score": 4,
                "content": "First section",
                "images": ["/comment-img/20260506182001-10001-1.jpg"],
                "displayOrder": 1,
                "createdAt": "2026-05-06T18:20:00Z",
                "updatedAt": "2026-05-06T18:20:00Z",
            }
        ],
    }

    with patch("Backend.routers.travel_notes.get_travel_note_detail", return_value=detail_payload) as mock_get_detail:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/travel-notes/3001")

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["intro"] == "Intro"
    assert body["data"]["outro"] == "Outro"
    assert body["data"]["likeCount"] == 8
    assert body["data"]["likedByMe"] is True
    mock_get_detail.assert_awaited_once()


@pytest.mark.asyncio
async def test_like_travel_note_returns_like_state():
    current_user = _make_user()
    like_payload = {
        "noteId": 3001,
        "likeCount": 9,
        "likedByMe": True,
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.travel_notes.like_travel_note", return_value=like_payload) as mock_like,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.post(
                "/api/travel-notes/3001/likes",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == like_payload
    mock_like.assert_awaited_once()


@pytest.mark.asyncio
async def test_like_travel_note_requires_auth():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/api/travel-notes/3001/likes")

    assert resp.status_code == 401
    body = resp.json()
    assert body["code"] == 401
    assert body["data"] is None


@pytest.mark.asyncio
async def test_unlike_travel_note_returns_like_state():
    current_user = _make_user()
    unlike_payload = {
        "noteId": 3001,
        "likeCount": 8,
        "likedByMe": False,
    }

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.travel_notes.unlike_travel_note", return_value=unlike_payload) as mock_unlike,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/travel-notes/3001/likes",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == unlike_payload
    mock_unlike.assert_awaited_once()


@pytest.mark.asyncio
async def test_list_spot_reviews_returns_public_items():
    review_payload = {
        "spotId": 102,
        "page": 1,
        "pageSize": 10,
        "total": 1,
        "items": [
            {
                "id": 9002,
                "travelNoteId": 3001,
                "travelNoteTitle": "One day in Beijing",
                "travelNoteCoverImage": "/comment-img/20260506182000-10001-1.jpg",
                "author": {"userId": 10001, "nickname": "user-13800138000"},
                "score": 5,
                "content": "Second section",
                "images": [
                    "/comment-img/20260506182002-10001-1.jpg",
                    "/comment-img/20260506182002-10001-2.jpg",
                ],
                "displayOrder": 2,
                "createdAt": "2026-05-06T18:20:00Z",
            }
        ],
    }

    with patch("Backend.routers.travel_notes.list_spot_reviews", return_value=review_payload) as mock_list:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/spots/102/reviews", params={"page": 1, "pageSize": 10})

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["items"][0]["travelNoteId"] == 3001
    mock_list.assert_awaited_once()


@pytest.mark.asyncio
async def test_delete_my_travel_note_returns_deleted_true():
    current_user = _make_user()

    with (
        patch("Backend.utils.auth.users.get_user_by_token", return_value=current_user),
        patch("Backend.routers.travel_notes.delete_travel_note_for_user", return_value={"id": 3001, "deleted": True}) as mock_delete,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.request(
                "DELETE",
                "/api/auth/me/travel-notes/3001",
                headers={"Authorization": "valid-token"},
            )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == {"id": 3001, "deleted": True}
    mock_delete.assert_awaited_once()
