"""
附近查询服务：基于位置的搜索
"""

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from models.tables import Place, Food, Diary, User
import math

def get_nearby_places(
    db: Session,
    latitude: float,
    longitude: float,
    radius_meters: float = 1000,
    place_type: Optional[str] = None,
    limit: int = 20
) -> List[Dict]:
    """
    查找附近的地点
    
    参数：
        db: 数据库会话
        latitude: 纬度
        longitude: 经度
        radius_meters: 搜索半径（米）
        place_type: 地点类型过滤 (scenic/building/facility)
        limit: 返回最多多少个结果
    
    返回：
        按距离排序的地点列表
    """
    # 查询所有地点
    query = db.query(Place)
    
    if place_type:
        query = query.filter(Place.type == place_type)
    
    places = query.all()
    
    # 计算距离并过滤
    nearby = []
    for place in places:
        distance = _calculate_distance(latitude, longitude, place.lat, place.lng)
        
        if distance <= radius_meters:
            nearby.append({
                "id": place.id,
                "name": place.name,
                "type": place.type,
                "category": place.category,
                "lat": place.lat,
                "lng": place.lng,
                "distance": round(distance, 1),
                "rating": place.rating,
                "heat": place.heat,
                "tags": place.tags
            })
    
    # 按距离排序并限制结果
    nearby.sort(key=lambda x: x["distance"])
    return nearby[:limit]

def get_nearby_foods(
    db: Session,
    latitude: float,
    longitude: float,
    radius_meters: float = 1000,
    cuisine_filter: Optional[str] = None,
    limit: int = 20
) -> List[Dict]:
    """
    查找附近的美食
    
    参数：
        db: 数据库会话
        latitude: 纬度
        longitude: 经度
        radius_meters: 搜索半径（米）
        cuisine_filter: 菜系过滤
        limit: 返回最多多少个结果
    
    返回：
        按距离排序的美食列表
    """
    # 首先找到附近的地点
    nearby_places = get_nearby_places(
        db, latitude, longitude, radius_meters,
        place_type=None, limit=100  # 多取一些
    )
    
    place_ids = [p["id"] for p in nearby_places]
    
    if not place_ids:
        return []
    
    # 查询这些地点的美食
    query = db.query(Food).filter(Food.place_id.in_(place_ids))
    
    if cuisine_filter:
        query = query.filter(Food.cuisine == cuisine_filter)
    
    foods = query.all()
    
    # 补充距离信息
    result = []
    for food in foods:
        place = next((p for p in nearby_places if p["id"] == food.place_id), None)
        if place:
            result.append({
                "id": food.id,
                "name": food.name,
                "cuisine": food.cuisine,
                "price_range": food.price_range,
                "rating": food.rating,
                "rating_count": food.rating_count,
                "place": {
                    "id": place["id"],
                    "name": place["name"]
                },
                "distance": place["distance"],
                "image_url": food.image_url,
                "description": food.description
            })
    
    # 按距离排序并限制结果
    result.sort(key=lambda x: x["distance"])
    return result[:limit]

def get_nearby_diaries(
    db: Session,
    latitude: float,
    longitude: float,
    radius_meters: float = 1000,
    limit: int = 20
) -> List[Dict]:
    """
    查找附近的日记
    
    参数：
        db: 数据库会话
        latitude: 纬度
        longitude: 经度
        radius_meters: 搜索半径（米）
        limit: 返回最多多少个结果
    
    返回：
        按距离和热度排序的日记列表
    """
    # 首先找到附近的地点
    nearby_places = get_nearby_places(
        db, latitude, longitude, radius_meters,
        limit=100
    )
    
    place_ids = [p["id"] for p in nearby_places]
    
    if not place_ids:
        return []
    
    # 查询这些地点的日记
    diaries = db.query(Diary).filter(Diary.place_id.in_(place_ids)).all()
    
    result = []
    for diary in diaries:
        place = next((p for p in nearby_places if p["id"] == diary.place_id), None)
        user = db.query(User).filter(User.id == diary.user_id).first()
        
        if place:
            result.append({
                "id": diary.id,
                "title": diary.title,
                "username": user.username if user else "Unknown",
                "place": {
                    "id": place["id"],
                    "name": place["name"]
                },
                "distance": place["distance"],
                "views": diary.views,
                "rating": diary.rating,
                "created_at": diary.created_at.isoformat(),
                "snippet": _get_snippet(diary.content)
            })
    
    # 按热度排序
    result.sort(key=lambda x: x["views"], reverse=True)
    return result[:limit]

def search_places_by_location_and_keyword(
    db: Session,
    latitude: float,
    longitude: float,
    keyword: str,
    radius_meters: float = 1000,
    limit: int = 20
) -> List[Dict]:
    """
    在特定位置范围内搜索景点
    
    参数：
        db: 数据库会话
        latitude: 纬度
        longitude: 经度
        keyword: 搜索关键词
        radius_meters: 搜索半径（米）
        limit: 返回最多多少个结果
    
    返回：
        搜索结果列表
    """
    # 首先找到附近的地点
    nearby_places = get_nearby_places(
        db, latitude, longitude, radius_meters,
        limit=100
    )
    
    # 进行关键词过滤
    filtered_places = [
        p for p in nearby_places
        if keyword.lower() in p["name"].lower()
        or keyword.lower() in p["category"].lower()
    ]
    
    return filtered_places[:limit]

def get_places_by_area(
    db: Session,
    min_lat: float,
    max_lat: float,
    min_lng: float,
    max_lng: float,
    place_type: Optional[str] = None,
    limit: int = 50
) -> List[Dict]:
    """
    获取某个区域内的所有地点
    
    参数：
        db: 数据库会话
        min_lat, max_lat: 纬度范围
        min_lng, max_lng: 经度范围
        place_type: 地点类型过滤
        limit: 返回最多多少个结果
    
    返回：
        地点列表
    """
    query = db.query(Place).filter(
        Place.lat >= min_lat,
        Place.lat <= max_lat,
        Place.lng >= min_lng,
        Place.lng <= max_lng
    )
    
    if place_type:
        query = query.filter(Place.type == place_type)
    
    places = query.limit(limit).all()
    
    result = []
    for place in places:
        result.append({
            "id": place.id,
            "name": place.name,
            "type": place.type,
            "category": place.category,
            "lat": place.lat,
            "lng": place.lng,
            "rating": place.rating,
            "heat": place.heat,
            "tags": place.tags
        })
    
    return result

def _calculate_distance(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float
) -> float:
    """
    计算两点间的距离（米）
    
    使用简化的公式：
    - 1度纬度 ≈ 111km
    - 1度经度 ≈ 111km * cos(lat)
    """
    dlat = (lat2 - lat1) * 111000
    dlng = (lng2 - lng1) * 111000 * math.cos(math.radians(lat1))
    
    return math.sqrt(dlat**2 + dlng**2)

def _get_snippet(text: str, max_length: int = 100) -> str:
    """获取文本摘要"""
    if not text:
        return ""
    
    if len(text) > max_length:
        return text[:max_length] + "..."
    
    return text
