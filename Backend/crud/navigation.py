from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Optional, TypedDict, Union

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


async def get_all_spots(db: AsyncSession) -> list[tuple[int, str, str]]:
    stmt = select(Navigation.id, Navigation.name, Navigation.initial)
    result = await db.execute(stmt)
    return [(row.id, row.name, row.initial) for row in result.all()]


def _normalize_navigation_tags(raw_tags: object) -> list[str]:
    if not isinstance(raw_tags, list):
        return []
    return [tag for tag in raw_tags if isinstance(tag, str)]


async def get_spot_detail(db: AsyncSession, spot_id: int) -> Optional[dict]:
    stmt = select(
        Navigation.id,
        Navigation.name,
        Navigation.initial,
        Navigation.description,
        Navigation.tag,
        Navigation.rating_avg,
        Navigation.rating_count,
    ).where(Navigation.id == spot_id)
    result = await db.execute(stmt)
    row = result.one_or_none()
    if row is None:
        return None

    return {
        "id": int(row.id),
        "name": row.name,
        "initial": row.initial,
        "description": row.description,
        "tags": _normalize_navigation_tags(row.tag),
        "ratingAvg": float(row.rating_avg or 0),
        "ratingCount": int(row.rating_count or 0),
        "imageUrl": f"/api/spots/{int(row.id)}/image",
    }

_spot_centers_cache = None
_spot_location_profiles_cache = None

LOCATION_MATCH_TOLERANCE_METERS = 600


class SpotLocationProfile(TypedDict):
    min_lat: float
    max_lat: float
    min_lon: float
    max_lon: float
    center: tuple[float, float]
    radius: float


def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    a = math.sin(delta_phi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius * c


def _extract_node_coordinates(data: dict) -> list[tuple[float, float]]:
    coordinates: list[tuple[float, float]] = []
    for element in data.get("elements", []):
        if element.get("type") != "node":
            continue
        lat = element.get("lat")
        lon = element.get("lon")
        if isinstance(lat, (int, float)) and isinstance(lon, (int, float)):
            coordinates.append((float(lat), float(lon)))
    return coordinates


def _build_spot_location_profile(data: dict) -> Optional[SpotLocationProfile]:
    coordinates = _extract_node_coordinates(data)
    if not coordinates:
        return None

    latitudes = [lat for lat, _ in coordinates]
    longitudes = [lon for _, lon in coordinates]
    center_lat = sum(latitudes) / len(latitudes)
    center_lon = sum(longitudes) / len(longitudes)
    radius = max(_haversine(center_lat, center_lon, lat, lon) for lat, lon in coordinates)

    return {
        "min_lat": min(latitudes),
        "max_lat": max(latitudes),
        "min_lon": min(longitudes),
        "max_lon": max(longitudes),
        "center": (center_lat, center_lon),
        "radius": radius,
    }


def _distance_to_bounds_meters(lat: float, lon: float, profile: SpotLocationProfile) -> float:
    clamped_lat = min(max(lat, profile["min_lat"]), profile["max_lat"])
    clamped_lon = min(max(lon, profile["min_lon"]), profile["max_lon"])
    return _haversine(lat, lon, clamped_lat, clamped_lon)


async def get_nearest_spot(lat: float, lon: float, db: AsyncSession) -> Optional[str]:
    global _spot_centers_cache, _spot_location_profiles_cache
    if _spot_centers_cache is None or _spot_location_profiles_cache is None:
        centers = {}
        profiles = {}
        stmt = select(Navigation.id, Navigation.name)
        result = await db.execute(stmt)
        spots = result.all()
        for spot in spots:
            try:
                data = load_navigation_json_by_id(spot.id)
                profile = _build_spot_location_profile(data)
                if profile is None:
                    continue
                profiles[spot.name] = profile
                centers[spot.name] = profile["center"]
            except Exception:
                continue
        _spot_centers_cache = centers
        _spot_location_profiles_cache = profiles

    nearest_name = None
    nearest_bounds_distance = float("inf")
    nearest_center_distance = float("inf")
    nearest_profile: Optional[SpotLocationProfile] = None

    for name, profile in _spot_location_profiles_cache.items():
        bounds_distance = _distance_to_bounds_meters(lat, lon, profile)
        center_lat, center_lon = profile["center"]
        center_distance = _haversine(lat, lon, center_lat, center_lon)

        if (bounds_distance, center_distance) < (nearest_bounds_distance, nearest_center_distance):
            nearest_name = name
            nearest_bounds_distance = bounds_distance
            nearest_center_distance = center_distance
            nearest_profile = profile

    if nearest_name and nearest_profile:
        radius = float(nearest_profile["radius"])
        if nearest_bounds_distance <= LOCATION_MATCH_TOLERANCE_METERS:
            return nearest_name
        if nearest_center_distance <= max(1000.0, radius + LOCATION_MATCH_TOLERANCE_METERS):
            return nearest_name

    return None
