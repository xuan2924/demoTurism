"""
美食推荐服务
"""

from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from models.tables import Food, Place, User
from algorithms.heap import MinHeap

def get_food_at_place(
    db: Session,
    place_id: int,
    skip: int = 0,
    limit: int = 20
) -> List[Dict]:
    """
    获取某个地点的美食列表
    """
    foods = db.query(Food).filter(
        Food.place_id == place_id
    ).order_by(
        desc(Food.rating)
    ).offset(skip).limit(limit).all()
    
    result = []
    for food in foods:
        result.append({
            "id": food.id,
            "name": food.name,
            "cuisine": food.cuisine,
            "price_range": food.price_range,
            "rating": food.rating,
            "rating_count": food.rating_count,
            "description": food.description,
            "image_url": food.image_url,
            "tags": food.tags,
            "created_at": food.created_at.isoformat()
        })
    
    return result

def get_recommended_foods(
    db: Session,
    place_ids: List[int],
    k: int = 10,
    cuisine_filter: str = None
) -> List[Dict]:
    """
    获取推荐美食
    
    参数：
        db: 数据库会话
        place_ids: 地点ID列表
        k: 返回前K个
        cuisine_filter: 菜系过滤
    
    返回：
        推荐美食列表
    """
    # 构建Top-K堆
    top_k_heap = MinHeap(capacity=k)
    
    # 查询这些地点的美食
    query = db.query(Food).filter(Food.place_id.in_(place_ids))
    
    if cuisine_filter:
        query = query.filter(Food.cuisine == cuisine_filter)
    
    foods = query.all()
    
    # 计算得分并加入堆
    for food in foods:
        # 综合考虑评分和评价数量
        score = food.rating * (1 + food.rating_count / 100)
        top_k_heap.push((score, food.id))
    
    # 获取排序结果
    top_k_items = top_k_heap.to_sorted_list(desc=True)
    
    # 补充完整信息
    result = []
    for score, food_id in top_k_items:
        food = db.query(Food).filter(Food.id == food_id).first()
        if food:
            place = db.query(Place).filter(Place.id == food.place_id).first()
            result.append({
                "id": food.id,
                "name": food.name,
                "cuisine": food.cuisine,
                "price_range": food.price_range,
                "rating": food.rating,
                "rating_count": food.rating_count,
                "place": {
                    "id": place.id,
                    "name": place.name
                } if place else None,
                "description": food.description,
                "image_url": food.image_url,
                "tags": food.tags,
                "score": score
            })
    
    return result

def get_trending_foods(
    db: Session,
    limit: int = 10
) -> List[Dict]:
    """获取热门美食（按评分排序）"""
    foods = db.query(Food).order_by(
        desc(Food.rating)
    ).limit(limit).all()
    
    result = []
    for food in foods:
        place = db.query(Place).filter(Place.id == food.place_id).first()
        result.append({
            "id": food.id,
            "name": food.name,
            "cuisine": food.cuisine,
            "price_range": food.price_range,
            "rating": food.rating,
            "rating_count": food.rating_count,
            "place": {
                "id": place.id,
                "name": place.name
            } if place else None,
            "image_url": food.image_url,
            "description": food.description
        })
    
    return result

def search_foods(
    db: Session,
    keyword: str,
    cuisine_filter: str = None,
    price_range_filter: str = None,
    skip: int = 0,
    limit: int = 20
) -> List[Dict]:
    """
    搜索美食
    
    参数：
        db: 数据库会话
        keyword: 搜索关键词
        cuisine_filter: 菜系过滤
        price_range_filter: 价格范围过滤
        skip: 分页偏移
        limit: 每页数量
    
    返回：
        搜索结果列表
    """
    query = db.query(Food)
    
    # 关键词搜索（名字或描述）
    if keyword:
        query = query.filter(
            Food.name.ilike(f"%{keyword}%") |
            Food.description.ilike(f"%{keyword}%")
        )
    
    # 菜系过滤
    if cuisine_filter:
        query = query.filter(Food.cuisine == cuisine_filter)
    
    # 价格范围过滤
    if price_range_filter:
        query = query.filter(Food.price_range == price_range_filter)
    
    foods = query.order_by(desc(Food.rating)).offset(skip).limit(limit).all()
    
    result = []
    for food in foods:
        place = db.query(Place).filter(Place.id == food.place_id).first()
        result.append({
            "id": food.id,
            "name": food.name,
            "cuisine": food.cuisine,
            "price_range": food.price_range,
            "rating": food.rating,
            "rating_count": food.rating_count,
            "place": {
                "id": place.id,
                "name": place.name
            } if place else None,
            "description": food.description,
            "image_url": food.image_url,
            "tags": food.tags
        })
    
    return result

def rate_food(
    db: Session,
    food_id: int,
    rating: float
) -> Optional[Dict]:
    """
    对美食评分
    
    参数：
        db: 数据库会话
        food_id: 美食ID
        rating: 评分（0-5）
    
    返回：
        更新后的美食信息
    """
    if not 0 <= rating <= 5:
        raise ValueError("评分必须在0-5之间")
    
    food = db.query(Food).filter(Food.id == food_id).first()
    
    if not food:
        return None
    
    # 计算新的平均评分
    new_count = food.rating_count + 1
    new_rating = (food.rating * food.rating_count + rating) / new_count
    
    food.rating = new_rating
    food.rating_count = new_count
    
    db.commit()
    
    return {
        "id": food.id,
        "rating": food.rating,
        "rating_count": food.rating_count
    }

def get_cuisine_types(db: Session) -> List[str]:
    """获取所有菜系类型"""
    cuisines = db.query(Food.cuisine).distinct().all()
    return [c[0] for c in cuisines if c[0]]

def get_price_ranges(db: Session) -> List[str]:
    """获取所有价格范围"""
    prices = db.query(Food.price_range).distinct().all()
    return [p[0] for p in prices if p[0]]
