"""
推荐服务：Top-K景点推荐
"""

from typing import List, Dict
from sqlalchemy.orm import Session
from models.tables import Place, User, Diary
from algorithms.heap import MinHeap
import random

def get_top_k_places(
    db: Session,
    k: int = 10,
    user_interests: List[str] = None,
    filtering_type: str = None
) -> List[Dict]:
    """
    获取Top-K景点推荐
    
    使用暴力+堆结构实现不完全排序，时间复杂度O(n·log k)
    
    参数：
        db: 数据库会话
        k: 返回前K个
        user_interests: 用户兴趣标签列表
        filtering_type: 景点类型过滤 (scenic/building/facility)
    
    返回：
        [{"id": int, "name": str, "score": float, "heat": int, "rating": float}, ...]
    """
    # 构建Top-K小顶堆（容量为k）
    top_k_heap = MinHeap(capacity=k)
    
    # 查询所有景点
    query = db.query(Place)
    
    # 应用过滤
    if filtering_type:
        query = query.filter(Place.type == filtering_type)
    
    places = query.all()
    
    # 遍历所有景点，计算得分
    for place in places:
        # 计算综合得分：热度 + 评分 + 兴趣匹配度
        score = _calculate_place_score(place, user_interests)
        
        # 添加到Top-K堆
        top_k_heap.push((score, place.id))
    
    # 从堆中获取排序结果
    top_k_items = top_k_heap.to_sorted_list(desc=True)
    
    # 获取完整的景点信息
    result = []
    for score, place_id in top_k_items:
        place = db.query(Place).filter(Place.id == place_id).first()
        if place:
            result.append({
                "id": place.id,
                "name": place.name,
                "type": place.type,
                "category": place.category,
                "lat": place.lat,
                "lng": place.lng,
                "score": score,
                "heat": place.heat,
                "rating": place.rating,
                "rating_count": place.rating_count,
                "tags": place.tags
            })
    
    return result

def _calculate_place_score(
    place: Place,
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
    
    # 热度得分（0-1）
    # 假设最高热度为1000
    heat_score = min(place.heat / 1000.0, 1.0)
    
    # 评分（已经在0-5范围内）
    rating_score = place.rating / 5.0 if place.rating > 0 else 0
    
    # 兴趣匹配度
    interest_match = 0.0
    if user_interests and place.tags:
        matched_tags = len(set(user_interests) & set(place.tags))
        total_tags = max(len(user_interests), len(place.tags))
        interest_match = matched_tags / total_tags if total_tags > 0 else 0
    
    # 综合得分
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
    # 获取用户的兴趣
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        # 用户不存在，返回通用推荐
        return get_top_k_places(db, k)
    
    # 获取基于用户兴趣的推荐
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
    # 直接按热度排序查询（这里相对简单，不需要堆）
    places = db.query(Place).order_by(Place.heat.desc()).limit(k).all()
    
    result = []
    for place in places:
        result.append({
            "id": place.id,
            "name": place.name,
            "type": place.type,
            "category": place.category,
            "heat": place.heat,
            "rating": place.rating,
            "tags": place.tags
        })
    
    return result
