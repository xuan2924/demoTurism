from __future__ import annotations

import heapq
from typing import TypedDict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.model.navigation import Navigation


class HotRankingSpot(TypedDict):
    id: int
    name: str
    ratingAvg: float
    ratingCount: int
    description: str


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


def _count_matching_tags(spot_tags: object, user_tags: set[str]) -> int:
    if not user_tags or not isinstance(spot_tags, list):
        return 0
    return sum(1 for tag in spot_tags if isinstance(tag, str) and tag in user_tags)


async def get_recommended_spots(
    db: AsyncSession,
    user_tags: list[str] | None,
    top_k: int,
) -> list[str]:
    stmt = select(Navigation.name, Navigation.tag, Navigation.rating_avg)
    result = await db.execute(stmt)

    normalized_user_tags = {tag for tag in (user_tags or []) if isinstance(tag, str)}
    ranked_spots = [
        (
            name,
            _count_matching_tags(spot_tags, normalized_user_tags),
            float(rating_avg or 0),
        )
        for name, spot_tags, rating_avg in result.all()
    ]

    top_spots = heapq.nlargest(top_k, ranked_spots, key=lambda item: (item[1], item[2]))
    return [name for name, _, _ in top_spots]
