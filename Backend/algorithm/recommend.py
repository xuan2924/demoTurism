from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.model.navigation import Navigation


async def get_hot_spots(db: AsyncSession, top_k: int) -> list[str]:
    stmt = (
        select(Navigation.name)
        .order_by(
            (Navigation.rating_avg * Navigation.rating_count).desc(),
            Navigation.rating_avg.desc(),
        )
        .limit(top_k)
    )
    result = await db.execute(stmt)
    return list(result.scalars().all())
