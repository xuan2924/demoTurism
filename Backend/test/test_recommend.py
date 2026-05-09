from __future__ import annotations

import asyncio
from decimal import Decimal

from Backend.algorithm.recommend import get_recommend_ranking_spots, get_recommended_spots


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
            (23, "颐和园", "Y", "皇家园林", ["自然风光"], Decimal("4.7"), 1000),
            (169, "北京大学", "B", "校园漫游", ["自然风光", "学习参观"], Decimal("4.5"), 8000),
            (3, "圆明园", "Y", "遗址公园", ["自然风光", "摄影出片"], Decimal("4.3"), 200),
            (5, "故宫", "G", "世界遗产", ["人文历史"], Decimal("5.0"), 50000),
        ]
    )

    result = asyncio.run(get_recommended_spots(db, ["自然风光", "摄影出片"], 3))

    assert result == ["圆明园", "北京大学", "颐和园"]


def test_get_recommended_spots_falls_back_to_rating_when_user_has_no_tags():
    db = _FakeSession(
        [
            (23, "颐和园", "Y", "皇家园林", ["自然风光"], Decimal("4.7"), 1000),
            (169, "北京大学", "B", "校园漫游", ["学习参观"], Decimal("4.5"), 8000),
            (5, "故宫", "G", "世界遗产", ["人文历史"], Decimal("5.0"), 5000),
        ]
    )

    result = asyncio.run(get_recommended_spots(db, [], 2))

    assert result == ["北京大学", "故宫"]


def test_get_recommend_ranking_spots_returns_full_rows_with_matching_count():
    db = _FakeSession(
        [
            (23, "颐和园", "Y", "皇家园林", ["自然风光", "摄影出片"], Decimal("4.7"), 1000),
            (169, "北京大学", "B", "校园漫游", ["学习参观"], Decimal("4.5"), 8000),
        ]
    )

    result = asyncio.run(get_recommend_ranking_spots(db, ["自然风光", "摄影出片"], 2))

    assert result == [
        {
            "id": 23,
            "name": "颐和园",
            "initial": "Y",
            "description": "皇家园林",
            "tags": ["自然风光", "摄影出片"],
            "ratingAvg": 4.7,
            "ratingCount": 1000,
            "matchingTagCount": 2,
        },
        {
            "id": 169,
            "name": "北京大学",
            "initial": "B",
            "description": "校园漫游",
            "tags": ["学习参观"],
            "ratingAvg": 4.5,
            "ratingCount": 8000,
            "matchingTagCount": 0,
        },
    ]
