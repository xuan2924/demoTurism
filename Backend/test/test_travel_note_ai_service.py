from __future__ import annotations

import sys
import types
from unittest.mock import patch

import pytest

from Backend.services.travel_note_ai_service import (
    TravelNoteAiConfigurationError,
    generate_travel_note_review_content,
)


@pytest.mark.asyncio
async def test_generate_travel_note_review_content_falls_back_when_configuration_missing():
    payload = {
        "title": "北京半日游",
        "intro": "上午慢慢逛",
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
                "displayOrder": 2,
            },
        ],
    }

    with patch(
        "Backend.services.travel_note_ai_service._build_llm",
        side_effect=TravelNoteAiConfigurationError("missing"),
    ):
        result = await generate_travel_note_review_content(payload)

    assert len(result["reviews"]) == 2
    assert result["reviews"][0]["localId"] == "review-1"
    assert "北京邮电大学" in result["reviews"][0]["content"]
    assert "故宫" in result["reviews"][1]["content"]


@pytest.mark.asyncio
async def test_generate_travel_note_review_content_fills_missing_items_with_fallback():
    payload = {
        "title": "杭州夜游",
        "intro": "",
        "reviews": [
            {
                "localId": "review-1",
                "spotId": 201,
                "spotName": "西湖",
                "displayOrder": 1,
            },
            {
                "localId": "review-2",
                "spotId": 202,
                "spotName": "灵隐寺",
                "displayOrder": 2,
            },
        ],
    }

    class _FakeResponse:
        content = '{"reviews":[{"localId":"review-1","content":"西湖这一段适合先写夜色和湖边的风。"}]}'

    class _FakeLlm:
        async def ainvoke(self, _messages):
            return _FakeResponse()

    fake_messages_module = types.SimpleNamespace(
        HumanMessage=lambda content: {"role": "user", "content": content},
        SystemMessage=lambda content: {"role": "system", "content": content},
    )

    with (
        patch("Backend.services.travel_note_ai_service._build_llm", return_value=_FakeLlm()),
        patch.dict(sys.modules, {"langchain_core.messages": fake_messages_module}),
    ):
        result = await generate_travel_note_review_content(payload)

    assert len(result["reviews"]) == 2
    assert result["reviews"][0]["content"] == "西湖这一段适合先写夜色和湖边的风。"
    assert "灵隐寺" in result["reviews"][1]["content"]
