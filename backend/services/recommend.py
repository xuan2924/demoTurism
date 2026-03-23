"""
推荐服务：Top-K景点推荐
"""

from typing import List, Dict
from sqlalchemy.orm import Session
from models.tables import Place, User, ScenicArea
from algorithms.heap import MinHeap

def get_top_k_places(
    db: Session,
    k: int = 10,
    user_interests: List[str] = None,
) -> List[Dict]:
    """
    获取Top-K景区推荐
    
    使用暴力+堆结构实现不完全排序，时间复杂度O(n·log k)
    
    参数：
        db: 数据库会话
        k: 返回前K个
        user_interests: 用户兴趣标签列表
    
    返回：
        [{"id": int, "name": str, "score": float, "heat": int, "rating": float}, ...]
    """
    top_k_heap = MinHeap(capacity=k)
    
    query = db.query(ScenicArea)
    areas = query.all()
    
    for area in areas:
        score = _calculate_place_score(area, user_interests)
        top_k_heap.push((score, area.id))
    
    top_k_items = top_k_heap.to_sorted_list(desc=True)
    
    result = []
    for score, area_id in top_k_items:
        area = db.query(ScenicArea).filter(ScenicArea.id == area_id).first()
        if area:
            result.append({
                "id": area.id,
                "name": area.name,
                "category": area.category,
                "lat": area.lat,
                "lng": area.lng,
                "score": score,
                "heat": area.heat,
                "rating": area.rating,
                "rating_count": area.rating_count,
                "tags": area.tags
            })
    
    return result

def _calculate_place_score(
    place: ScenicArea,
    user_interests: List[str] = None
) -> float:
    """
    计算景点的综合得分
    
    得分公式：
        score = hot_weight * normalized_heat + rating_weight * rating + interest_weight * interest_match
    """
    hot_weight = 0.4
    rating_weight = 0.3
    interest_weight = 0.3
    
    heat_score = min(place.heat / 1000.0, 1.0)
    
    rating_score = place.rating / 5.0 if place.rating > 0 else 0
    
    interest_match = 0.0
    if user_interests and place.tags:
        matched_tags = len(set(user_interests) & set(place.tags))
        total_tags = max(len(user_interests), len(place.tags))
        interest_match = matched_tags / total_tags if total_tags > 0 else 0
    
    score = (
        hot_weight * heat_score +
        rating_weight * rating_score +
        interest_weight * interest_match
    )
    
    return score

def get_recommended_places_for_user(
    db: Session,
    user_id: int,
    k: int = 10
) -> List[Dict]:
    """
    为特定用户获取个性化推荐
    
    参数：
        db: 数据库会话
        user_id: 用户ID
        k: 返回前K个
    
    返回：
        推荐景点列表
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return get_top_k_places(db, k)
    
    return get_top_k_places(db, k, user_interests=user.interests)

def increment_place_heat(db: Session, place_id: int, increment: int = 1):
    """
    增加景点的热度计数
    
    在用户访问、浏览、评分时调用
    """
    place = db.query(Place).filter(Place.id == place_id).first()
    if place:
        place.heat += increment
        db.commit()

def increment_scenic_heat(db: Session, scenic_id: int, increment: int = 1):
    area = db.query(ScenicArea).filter(ScenicArea.id == scenic_id).first()
    if area:
        area.heat += increment
        db.commit()

def get_trending_places(
    db: Session,
    k: int = 10
) -> List[Dict]:
    """
    获取热门景点（按热度排序）
    
    参数：
        db: 数据库会话
        k: 返回前K个热门景点
    
    返回：
        按热度排序的景点列表
    """
    areas = db.query(ScenicArea).order_by(ScenicArea.heat.desc()).limit(k).all()
    
    result = []
    for area in areas:
        result.append({
            "id": area.id,
            "name": area.name,
            "category": area.category,
            "heat": area.heat,
            "rating": area.rating,
            "tags": area.tags
        })
    
    return result
