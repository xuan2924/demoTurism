"""
附近查询服务：基于位置的搜索
"""

import math
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from models.tables import Diary, Food, Place, ScenicArea, User


def _calculate_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    dlat = (lat2 - lat1) * 111000
    dlng = (lng2 - lng1) * 111000 * math.cos(math.radians(lat1))
    return math.sqrt(dlat**2 + dlng**2)


def _get_snippet(text: str, max_length: int = 100) -> str:
    if not text:
        return ""
    return text[:max_length] + "..." if len(text) > max_length else text


def get_nearby_places(
    db: Session,
    latitude: float,
    longitude: float,
    radius_meters: float = 1000,
    place_type: Optional[str] = None,
    limit: int = 20,
) -> List[Dict]:
    results: List[Dict] = []

    if place_type in (None, "building", "facility"):
        query = db.query(Place)
        if place_type in ("building", "facility"):
            query = query.filter(Place.type == place_type)
        for place in query.all():
            distance = _calculate_distance(latitude, longitude, place.lat, place.lng)
            if distance <= radius_meters:
                results.append(
                    {
                        "kind": "place",
                        "id": place.id,
                        "name": place.name,
                        "type": place.type,
                        "category": place.category,
                        "lat": place.lat,
                        "lng": place.lng,
                        "distance": round(distance, 1),
                        "rating": place.rating,
                        "heat": place.heat,
                        "tags": place.tags,
                        "scenic_id": place.scenic_id,
                    }
                )

    if place_type in (None, "scenic"):
        for scenic in db.query(ScenicArea).all():
            distance = _calculate_distance(latitude, longitude, scenic.lat, scenic.lng)
            if distance <= radius_meters:
                results.append(
                    {
                        "kind": "scenic",
                        "id": scenic.id,
                        "name": scenic.name,
                        "type": "scenic",
                        "category": scenic.category,
                        "lat": scenic.lat,
                        "lng": scenic.lng,
                        "distance": round(distance, 1),
                        "rating": scenic.rating,
                        "heat": scenic.heat,
                        "tags": scenic.tags,
                        "city": scenic.city,
                    }
                )

    results.sort(key=lambda x: x["distance"])
    return results[:limit]


def get_nearby_foods(
    db: Session,
    latitude: float,
    longitude: float,
    radius_meters: float = 1000,
    cuisine_filter: Optional[str] = None,
    limit: int = 20,
) -> List[Dict]:
    nearby_scenics = get_nearby_places(db, latitude, longitude, radius_meters, "scenic", 200)
    scenic_ids = [item["id"] for item in nearby_scenics]
    if not scenic_ids:
        return []

    query = db.query(Food).filter(Food.scenic_id.in_(scenic_ids))
    if cuisine_filter:
        query = query.filter(Food.cuisine == cuisine_filter)

    scenic_map = {item["id"]: item for item in nearby_scenics}
    result = []
    for food in query.all():
        scenic = scenic_map.get(food.scenic_id)
        if scenic:
            result.append(
                {
                    "id": food.id,
                    "name": food.name,
                    "cuisine": food.cuisine,
                    "price_range": food.price_range,
                    "rating": food.rating,
                    "rating_count": food.rating_count,
                    "distance": scenic["distance"],
                    "description": food.description,
                    "image_url": food.image_url,
                    "scenic": {"id": scenic["id"], "name": scenic["name"]},
                }
            )

    result.sort(key=lambda x: (x["distance"], -x["rating"]))
    return result[:limit]


def get_nearby_diaries(
    db: Session,
    latitude: float,
    longitude: float,
    radius_meters: float = 1000,
    limit: int = 20,
) -> List[Dict]:
    nearby_scenics = get_nearby_places(db, latitude, longitude, radius_meters, "scenic", 200)
    scenic_ids = [item["id"] for item in nearby_scenics]
    if not scenic_ids:
        return []

    scenic_map = {item["id"]: item for item in nearby_scenics}
    result = []
    for diary in db.query(Diary).filter(Diary.scenic_id.in_(scenic_ids)).all():
        scenic = scenic_map.get(diary.scenic_id)
        user = db.query(User).filter(User.id == diary.user_id).first()
        if scenic:
            result.append(
                {
                    "id": diary.id,
                    "title": diary.title,
                    "username": user.username if user else "Unknown",
                    "distance": scenic["distance"],
                    "views": diary.views,
                    "rating": diary.rating,
                    "created_at": diary.created_at.isoformat(),
                    "snippet": _get_snippet(diary.content),
                    "scenic": {"id": scenic["id"], "name": scenic["name"]},
                }
            )

    result.sort(key=lambda x: (-x["views"], x["distance"]))
    return result[:limit]


def search_places_by_location_and_keyword(
    db: Session,
    latitude: float,
    longitude: float,
    keyword: str,
    radius_meters: float = 1000,
    limit: int = 20,
) -> List[Dict]:
    nearby_items = get_nearby_places(db, latitude, longitude, radius_meters, None, 200)
    keyword_lower = keyword.lower()
    filtered = [
        item
        for item in nearby_items
        if keyword_lower in item["name"].lower() or keyword_lower in item["category"].lower()
    ]
    return filtered[:limit]


def get_places_by_area(
    db: Session,
    min_lat: float,
    max_lat: float,
    min_lng: float,
    max_lng: float,
    place_type: Optional[str] = None,
    limit: int = 50,
) -> List[Dict]:
    results: List[Dict] = []
    if place_type in (None, "building", "facility"):
        query = db.query(Place).filter(
            Place.lat >= min_lat,
            Place.lat <= max_lat,
            Place.lng >= min_lng,
            Place.lng <= max_lng,
        )
        if place_type in ("building", "facility"):
            query = query.filter(Place.type == place_type)
        for place in query.limit(limit).all():
            results.append(
                {
                    "kind": "place",
                    "id": place.id,
                    "name": place.name,
                    "type": place.type,
                    "category": place.category,
                    "lat": place.lat,
                    "lng": place.lng,
                    "rating": place.rating,
                    "heat": place.heat,
                    "tags": place.tags,
                    "scenic_id": place.scenic_id,
                }
            )
    if place_type in (None, "scenic") and len(results) < limit:
        scenic_limit = max(0, limit - len(results))
        scenics = (
            db.query(ScenicArea)
            .filter(
                ScenicArea.lat >= min_lat,
                ScenicArea.lat <= max_lat,
                ScenicArea.lng >= min_lng,
                ScenicArea.lng <= max_lng,
            )
            .limit(scenic_limit)
            .all()
        )
        for scenic in scenics:
            results.append(
                {
                    "kind": "scenic",
                    "id": scenic.id,
                    "name": scenic.name,
                    "type": "scenic",
                    "category": scenic.category,
                    "lat": scenic.lat,
                    "lng": scenic.lng,
                    "rating": scenic.rating,
                    "heat": scenic.heat,
                    "tags": scenic.tags,
                    "city": scenic.city,
                }
            )
    return results[:limit]
