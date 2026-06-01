from __future__ import annotations

from typing import Optional, Union

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.crud.navigation import load_navigation_json_by_id
from Backend.model.navigation import Navigation

INTERNAL_INCLUDE_KEYS = frozenset(
    ["tourism", "amenity", "shop", "historic", "leisure", "building", "office", "public_transport"]
)
INTERNAL_EXCLUDE_KEYS = frozenset(["highway", "railway", "waterway", "barrier", "boundary", "landuse"])


def _should_include_element(element: dict) -> bool:
    if element.get("type") == "relation":
        return False
    tags = element.get("tags")
    if not isinstance(tags, dict) or not tags.get("name"):
        return False
    if any(tags.get(key) for key in INTERNAL_INCLUDE_KEYS):
        return True
    if any(tags.get(key) for key in INTERNAL_EXCLUDE_KEYS):
        return False
    return element.get("type") == "node"


def extract_internal_points(spot_id: int) -> list[dict]:
    data = load_navigation_json_by_id(spot_id)
    results: list[dict] = []
    for element in data.get("elements", []):
        if not _should_include_element(element):
            continue
        tags = element.get("tags", {})
        lat = element.get("lat")
        lon = element.get("lon")
        if element.get("type") == "way" and not lat:
            node_ids = element.get("nodes", [])
            if node_ids:
                for node in data.get("elements", []):
                    if node.get("type") == "node" and node.get("id") == node_ids[0]:
                        lat = node.get("lat")
                        lon = node.get("lon")
                        break
        results.append({
            "id": element["id"],
            "name": tags["name"],
            "lat": lat,
            "lon": lon,
        })
    return results


async def get_all_spot_whitelist(db: AsyncSession) -> list[dict]:
    stmt = select(Navigation.id, Navigation.name)
    result = await db.execute(stmt)
    return [{"id": row.id, "name": row.name} for row in result.all()]


def get_internal_point_whitelist(spot_id: int) -> list[dict]:
    return extract_internal_points(spot_id)


def validate_spot_ids(spot_ids: list[int], whitelist: list[dict]) -> tuple[list[int], list[int]]:
    valid_ids = {item["id"] for item in whitelist}
    accepted = [sid for sid in spot_ids if sid in valid_ids]
    rejected = [sid for sid in spot_ids if sid not in valid_ids]
    return accepted, rejected


def validate_internal_point_ids(
    internal_point_ids: list[int], spot_id: int
) -> tuple[list[int], list[int]]:
    whitelist = get_internal_point_whitelist(spot_id)
    valid_ids = {item["id"] for item in whitelist}
    accepted = [pid for pid in internal_point_ids if pid in valid_ids]
    rejected = [pid for pid in internal_point_ids if pid not in valid_ids]
    return accepted, rejected


def build_candidate_prompt_context(db_spots: list[dict], spot_internal_points: dict[int, list[dict]]) -> str:
    lines: list[str] = []
    lines.append("以下是系统中可用的景区和对应的小景点清单：")
    lines.append("")
    for spot in db_spots:
        sid = spot["id"]
        name = spot["name"]
        points = spot_internal_points.get(sid, [])
        lines.append(f'【景区】id={sid}，名称="{name}"')
        if points:
            for pt in points:
                pt_id = pt["id"]
                pt_name = pt["name"]
                lines.append(f'  - 小景点 id={pt_id}，名称="{pt_name}"')
        else:
            lines.append("  （暂无小景点数据）")
        lines.append("")
    return "\n".join(lines)
