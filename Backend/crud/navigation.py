from __future__ import annotations

import json
from pathlib import Path
from typing import Optional, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.model.navigation import Navigation


def load_navigation_json_by_id(id: Union[int, str]) -> dict:
    repo_root = Path(__file__).resolve().parents[2]
    json_path = repo_root / "Database" / "json" / f"{id}.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise TypeError(f"Expected JSON object (dict) in {json_path}, got {type(data).__name__}")
    return data


async def load_navigation_id_by_name(name: str, db: AsyncSession) -> Optional[int]:
    if not isinstance(name, str) or not name.strip():
        return None

    result = await db.execute(select(Navigation.id).where(Navigation.name == name))
    return result.scalar_one_or_none()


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


async def get_all_spots(db: AsyncSession) -> list[tuple[str, str]]:
    stmt = select(Navigation.name, Navigation.initial)
    result = await db.execute(stmt)
    return [(row.name, row.initial) for row in result.all()]
