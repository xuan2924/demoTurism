"""
美食推荐服务
"""

from typing import Dict, List, Optional

from sqlalchemy import desc
from sqlalchemy.orm import Session

from algorithms.heap import MinHeap
from models.tables import Food, ScenicArea


def _food_to_dict(food: Food, scenic: Optional[ScenicArea] = None, score: Optional[float] = None) -> Dict:
    data = {
        "id": food.id,
        "name": food.name,
        "scenic_id": food.scenic_id,
        "cuisine": food.cuisine,
        "price_range": food.price_range,
        "rating": food.rating,
        "rating_count": food.rating_count,
        "description": food.description,
        "image_url": food.image_url,
        "tags": food.tags,
        "created_at": food.created_at.isoformat() if food.created_at else None,
    }
    if scenic:
        data["scenic"] = {"id": scenic.id, "name": scenic.name}
    if score is not None:
        data["score"] = score
    return data


def get_food_at_place(db: Session, scenic_id: int, skip: int = 0, limit: int = 20) -> List[Dict]:
    foods = (
        db.query(Food)
        .filter(Food.scenic_id == scenic_id)
        .order_by(desc(Food.rating), desc(Food.rating_count))
        .offset(skip)
        .limit(limit)
        .all()
    )
    scenic = db.query(ScenicArea).filter(ScenicArea.id == scenic_id).first()
    return [_food_to_dict(food, scenic=scenic) for food in foods]


def get_recommended_foods(
    db: Session,
    scenic_ids: List[int],
    k: int = 10,
    cuisine_filter: Optional[str] = None,
) -> List[Dict]:
    top_k_heap = MinHeap(capacity=k)
    query = db.query(Food).filter(Food.scenic_id.in_(scenic_ids))
    if cuisine_filter:
        query = query.filter(Food.cuisine == cuisine_filter)

    foods = query.all()
    for food in foods:
        score = food.rating * (1 + food.rating_count / 100)
        top_k_heap.push((score, food.id))

    scenic_map = {
        area.id: area
        for area in db.query(ScenicArea).filter(ScenicArea.id.in_(scenic_ids)).all()
    }
    result = []
    for score, food_id in top_k_heap.to_sorted_list(desc=True):
        food = db.query(Food).filter(Food.id == food_id).first()
        if food:
            result.append(_food_to_dict(food, scenic=scenic_map.get(food.scenic_id), score=score))
    return result


def get_trending_foods(db: Session, limit: int = 10) -> List[Dict]:
    foods = (
        db.query(Food)
        .order_by(desc(Food.rating), desc(Food.rating_count))
        .limit(limit)
        .all()
    )
    scenic_ids = [food.scenic_id for food in foods]
    scenic_map = {
        area.id: area
        for area in db.query(ScenicArea).filter(ScenicArea.id.in_(scenic_ids)).all()
    }
    return [_food_to_dict(food, scenic=scenic_map.get(food.scenic_id)) for food in foods]


def search_foods(
    db: Session,
    keyword: str,
    cuisine_filter: Optional[str] = None,
    price_range_filter: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
) -> List[Dict]:
    query = db.query(Food)
    if keyword:
        query = query.filter(
            Food.name.ilike(f"%{keyword}%") | Food.description.ilike(f"%{keyword}%")
        )
    if cuisine_filter:
        query = query.filter(Food.cuisine == cuisine_filter)
    if price_range_filter:
        query = query.filter(Food.price_range == price_range_filter)

    foods = query.order_by(desc(Food.rating), desc(Food.rating_count)).offset(skip).limit(limit).all()
    scenic_ids = [food.scenic_id for food in foods]
    scenic_map = {
        area.id: area
        for area in db.query(ScenicArea).filter(ScenicArea.id.in_(scenic_ids)).all()
    }
    return [_food_to_dict(food, scenic=scenic_map.get(food.scenic_id)) for food in foods]


def rate_food(db: Session, food_id: int, rating: float) -> Optional[Dict]:
    if not 0 <= rating <= 5:
        raise ValueError("评分必须在0-5之间")

    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        return None

    new_count = food.rating_count + 1
    new_rating = (food.rating * food.rating_count + rating) / new_count
    food.rating = new_rating
    food.rating_count = new_count
    db.commit()
    return {"id": food.id, "rating": food.rating, "rating_count": food.rating_count}


def get_cuisine_types(db: Session) -> List[str]:
    cuisines = db.query(Food.cuisine).distinct().all()
    return [c[0] for c in cuisines if c[0]]


def get_price_ranges(db: Session) -> List[str]:
    prices = db.query(Food.price_range).distinct().all()
    return [p[0] for p in prices if p[0]]
