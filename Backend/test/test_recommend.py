from __future__ import annotations

import asyncio
from decimal import Decimal

from Backend.algorithm.recommend import get_recommended_spots


class _FakeResult:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows


class _FakeSession:
    def __init__(self, rows):
        self._rows = rows

    async def execute(self, _stmt):
        return _FakeResult(self._rows)


def test_get_recommended_spots_prioritizes_tag_matches_then_rating():
    db = _FakeSession(
        [
            ("颐和园", ["自然风光"], Decimal("4.7")),
            ("北京大学", ["自然风光", "学习参观"], Decimal("4.5")),
            ("圆明园", ["自然风光", "摄影出片"], Decimal("4.3")),
            ("故宫", ["人文历史"], Decimal("5.0")),
        ]
    )

    result = asyncio.run(get_recommended_spots(db, ["自然风光", "摄影出片"], 3))

    assert result == ["圆明园", "颐和园", "北京大学"]


def test_get_recommended_spots_falls_back_to_rating_when_user_has_no_tags():
    db = _FakeSession(
        [
            ("颐和园", ["自然风光"], Decimal("4.7")),
            ("北京大学", ["学习参观"], Decimal("4.5")),
            ("故宫", ["人文历史"], Decimal("5.0")),
        ]
    )

    result = asyncio.run(get_recommended_spots(db, [], 2))

    assert result == ["故宫", "颐和园"]
