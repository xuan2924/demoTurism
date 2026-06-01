from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from httpx import ASGITransport, AsyncClient

from Backend.config.db_config import get_db
from Backend.main import app
from Backend.services.agent_service import AgentConfigurationError, AgentInputError, AgentProviderError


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
        nickname="test-user",
        tag=[],
        visited_spots=[],
    )


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_trip_planning_request")
async def test_plan_trip_success(mock_process):
    mock_process.return_value = SimpleNamespace(
        model_dump=lambda: {
            "isTripPlan": True,
            "message": "ok",
            "draft": {
                "title": "trip",
                "summary": "desc",
                "segments": [
                    {
                        "spotId": 134,
                        "spotName": "spot",
                        "displayOrder": 1,
                        "stops": [
                            {"internalPointId": 100, "internalPointName": "p1", "displayOrder": 1},
                        ],
                    }
                ],
            },
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/plan", json={"message": "plan a trip"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    data = body["data"]
    assert data["isTripPlan"] is True
    assert data["draft"] is not None
    assert data["draft"]["title"] == "trip"


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_trip_planning_request")
async def test_plan_trip_reject_non_trip(mock_process):
    mock_process.return_value = SimpleNamespace(
        model_dump=lambda: {
            "isTripPlan": False,
            "message": "not a trip request",
            "draft": None,
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/plan", json={"message": "what is the weather"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    data = body["data"]
    assert data["isTripPlan"] is False
    assert data["draft"] is None


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_trip_planning_request")
async def test_plan_trip_multi_segment(mock_process):
    mock_process.return_value = SimpleNamespace(
        model_dump=lambda: {
            "isTripPlan": True,
            "message": "multi segment",
            "draft": {
                "title": "two spots",
                "summary": "desc",
                "segments": [
                    {
                        "spotId": 134,
                        "spotName": "A",
                        "displayOrder": 1,
                        "stops": [{"internalPointId": 100, "internalPointName": "p1", "displayOrder": 1}],
                    },
                    {
                        "spotId": 169,
                        "spotName": "B",
                        "displayOrder": 2,
                        "stops": [{"internalPointId": 200, "internalPointName": "p2", "displayOrder": 1}],
                    },
                ],
            },
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/plan", json={"message": "plan two spots"})
    assert resp.status_code == 200
    body = resp.json()
    data = body["data"]
    assert data["isTripPlan"] is True
    assert len(data["draft"]["segments"]) == 2


@pytest.mark.asyncio
async def test_plan_trip_empty_message():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/plan", json={"message": ""})
    assert resp.status_code == 400


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_trip_planning_request")
async def test_plan_trip_configuration_error_returns_friendly_message(mock_process):
    mock_process.side_effect = AgentConfigurationError("Missing credentials")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/plan", json={"message": "plan a trip"})
    assert resp.status_code == 502
    assert resp.json()["message"] == "行程规划服务未完成模型配置，请检查后端环境变量。"


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_trip_planning_request")
async def test_plan_trip_provider_error_returns_friendly_message(mock_process):
    mock_process.side_effect = AgentProviderError("provider down")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/plan", json={"message": "plan a trip"})
    assert resp.status_code == 502
    assert resp.json()["message"] == "行程规划服务暂时不可用，请稍后再试。"


@pytest.mark.asyncio
@patch("Backend.routers.agent.transcribe_agent_audio", new_callable=AsyncMock)
async def test_transcribe_audio_success(mock_transcribe):
    mock_transcribe.return_value = "我在上海，有一天时间"

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/api/agent/transcribe",
            json={
                "audioBase64": "YQ==",
                "mimeType": "audio/webm",
                "durationMs": 5000,
            },
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["text"] == "我在上海，有一天时间"
    mock_transcribe.assert_awaited_once_with(
        audio_base64="YQ==",
        mime_type="audio/webm",
        duration_ms=5000,
    )


@pytest.mark.asyncio
async def test_transcribe_audio_rejects_timeout_duration():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/api/agent/transcribe",
            json={
                "audioBase64": "YQ==",
                "mimeType": "audio/webm",
                "durationMs": 16000,
            },
        )

    assert resp.status_code == 400


@pytest.mark.asyncio
@patch("Backend.routers.agent.transcribe_agent_audio", new_callable=AsyncMock)
async def test_transcribe_audio_input_error_returns_400(mock_transcribe):
    mock_transcribe.side_effect = AgentInputError("bad audio")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/api/agent/transcribe",
            json={
                "audioBase64": "YQ==",
                "mimeType": "audio/webm",
                "durationMs": 5000,
            },
        )

    assert resp.status_code == 400
    assert resp.json()["message"] == "bad audio"


@pytest.mark.asyncio
@patch("Backend.routers.agent.transcribe_agent_audio", new_callable=AsyncMock)
async def test_transcribe_audio_configuration_error_returns_502(mock_transcribe):
    mock_transcribe.side_effect = AgentConfigurationError("Missing credentials")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/api/agent/transcribe",
            json={
                "audioBase64": "YQ==",
                "mimeType": "audio/webm",
                "durationMs": 5000,
            },
        )

    assert resp.status_code == 502
    assert resp.json()["message"] == "语音识别服务未完成模型配置，请检查后端环境变量。"


@pytest.mark.asyncio
@patch("Backend.routers.agent.transcribe_agent_audio", new_callable=AsyncMock)
async def test_transcribe_audio_provider_error_returns_502(mock_transcribe):
    mock_transcribe.side_effect = AgentProviderError("provider down")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/api/agent/transcribe",
            json={
                "audioBase64": "YQ==",
                "mimeType": "audio/webm",
                "durationMs": 5000,
            },
        )

    assert resp.status_code == 502
    assert resp.json()["message"] == "语音识别服务暂时不可用，请稍后再试。"


# ---------------------------------------------------------------------------
# Navigate endpoint tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_success(mock_navigate):
    mock_navigate.return_value = SimpleNamespace(
        model_dump=lambda: {
            "spotId": 3,
            "spotName": "故宫",
            "origin": {"id": 123456, "name": "午门"},
            "destination": {"id": 789012, "name": "御花园"},
            "waypoints": [{"id": 345678, "name": "太和殿"}],
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={
            "message": "从午门到御花园，途经太和殿",
            "currentSpotName": "故宫",
        })
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    data = body["data"]
    assert data["spotId"] == 3
    assert data["spotName"] == "故宫"
    assert data["origin"]["name"] == "午门"
    assert data["destination"]["name"] == "御花园"
    assert len(data["waypoints"]) == 1


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_without_current_spot(mock_navigate):
    mock_navigate.return_value = SimpleNamespace(
        model_dump=lambda: {
            "spotId": 3,
            "spotName": "故宫",
            "origin": None,
            "destination": {"id": 789012, "name": "御花园"},
            "waypoints": [],
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": "去御花园"})
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["origin"] is None
    assert data["destination"]["name"] == "御花园"


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_input_error(mock_navigate):
    mock_navigate.side_effect = AgentInputError("无法识别目标景区")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": "随便逛逛"})
    assert resp.status_code == 400
    assert "无法识别" in resp.json()["message"]


@pytest.mark.asyncio
async def test_navigate_empty_message():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": ""})
    assert resp.status_code == 400


@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_configuration_error(mock_navigate):
    mock_navigate.side_effect = AgentConfigurationError("Missing credentials")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": "去故宫"})
    assert resp.status_code == 502
    assert "模型配置" in resp.json()["message"]
