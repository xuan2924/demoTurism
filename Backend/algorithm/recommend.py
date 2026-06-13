from __future__ import annotations

from typing import TypedDict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.algorithms.heap import MinHeap
from Backend.model.navigation import Navigation


class HotRankingSpot(TypedDict):
    id: int
    name: str
    ratingAvg: float
    ratingCount: int
    description: str


class RecommendationRankingSpot(TypedDict):
    id: int
    name: str
    initial: str
    description: str
    tags: list[str]
    ratingAvg: float
    ratingCount: int
    matchingTagCount: int


async def get_hot_ranking_spots(db: AsyncSession, top_k: int) -> list[HotRankingSpot]:
    stmt = (
        select(
            Navigation.id,
            Navigation.name,
            Navigation.rating_avg,
            Navigation.rating_count,
            Navigation.description,
        )
        .order_by(
            (Navigation.rating_avg * Navigation.rating_count).desc(),
            Navigation.rating_avg.desc(),
        )
        .limit(top_k)
    )
    result = await db.execute(stmt)
    return [
        {
            "id": spot_id,
            "name": name,
            "ratingAvg": float(rating_avg or 0),
            "ratingCount": int(rating_count or 0),
            "description": description,
        }
        for spot_id, name, rating_avg, rating_count, description in result.all()
    ]


async def get_hot_spots(db: AsyncSession, top_k: int) -> list[str]:
    return [spot["name"] for spot in await get_hot_ranking_spots(db, top_k)]


def _normalize_tags(raw_tags: object) -> list[str]:
    if not isinstance(raw_tags, list):
        return []
    return [tag for tag in raw_tags if isinstance(tag, str)]


def _count_matching_tags(spot_tags: object, user_tags: set[str]) -> int:
    if not user_tags:
        return 0
    return sum(1 for tag in _normalize_tags(spot_tags) if tag in user_tags)


def _build_recommendation_sort_key(spot: RecommendationRankingSpot) -> tuple[float, float, float, int]:
    rating_avg = float(spot["ratingAvg"] or 0)
    rating_count = int(spot["ratingCount"] or 0)
    popularity_score = rating_avg * rating_count
    return (
        float(spot["matchingTagCount"]),
        popularity_score,
        rating_avg,
        -int(spot["id"]),
    )


async def get_recommend_ranking_spots(
    db: AsyncSession,
    user_tags: list[str] | None,
    top_k: int,
) -> list[RecommendationRankingSpot]:
    stmt = select(
        Navigation.id,
        Navigation.name,
        Navigation.initial,
        Navigation.description,
        Navigation.tag,
        Navigation.rating_avg,
        Navigation.rating_count,
    )
    result = await db.execute(stmt)

    normalized_user_tags = {tag for tag in (user_tags or []) if isinstance(tag, str)}
    ranked_spots: list[RecommendationRankingSpot] = []
    for spot_id, name, initial, description, raw_tags, rating_avg, rating_count in result.all():
        tags = _normalize_tags(raw_tags)
        ranked_spots.append(
            {
                "id": int(spot_id),
                "name": name,
                "initial": initial,
                "description": description,
                "tags": tags,
                "ratingAvg": float(rating_avg or 0),
                "ratingCount": int(rating_count or 0),
                "matchingTagCount": _count_matching_tags(tags, normalized_user_tags),
            }
        )

    heap = MinHeap(capacity=top_k)
    for spot in ranked_spots:
        key = _build_recommendation_sort_key(spot)
        # MinHeap 按第一个元素排序，用 key 元组作为分数
        # 为保证 Top-K 正确性，需要将 tuple 转为可比较的单一数值
        # 这里用 (matchingTagCount, popularity_score, rating_avg) 组合
        score = key[0] * 1e15 + key[1] * 1e8 + key[2] * 1e5
        heap.push((score, spot))

    # MinHeap.to_sorted_list 返回升序，需要反转得到降序
    sorted_items = heap.to_sorted_list(desc=True)
    return [item for _, item in sorted_items]


async def get_recommended_spots(
    db: AsyncSession,
    user_tags: list[str] | None,
    top_k: int,
) -> list[str]:
    return [spot["name"] for spot in await get_recommend_ranking_spots(db, user_tags, top_k)]
