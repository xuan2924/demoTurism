"""
景点管理API - 包含推荐、热度排序等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
from models.database import get_db
from models.tables import Place, User, ScenicArea
from schemas.dto import (
    APIResponse,
    PlaceResponse,
    PlaceCreate,
    PlaceUpdate,
    PaginatedResponse,
    ScenicAreaResponse,
)
from services import recommend as recommend_service
from core.graph_loader import get_graph
from algorithms.heap import top_k_recommend
from api.auth import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/places", tags=["places"])


def _scenic_score(scenic: ScenicArea, user_interests: Optional[List[str]] = None) -> float:
    hot_weight = 0.4
    rating_weight = 0.3
    interest_weight = 0.3
    heat_score = min(scenic.heat / 1000.0, 1.0)
    rating_score = scenic.rating / 5.0 if scenic.rating > 0 else 0
    interest_match = 0.0
    if user_interests and scenic.tags:
        matched_tags = len(set(user_interests) & set(scenic.tags))
        total_tags = max(len(user_interests), len(scenic.tags))
        interest_match = matched_tags / total_tags if total_tags > 0 else 0
    return (
        hot_weight * heat_score
        + rating_weight * rating_score
        + interest_weight * interest_match
    )


def _scenic_to_dict(scenic: ScenicArea, score: Optional[float] = None) -> dict:
    d = {
        "id": scenic.id,
        "name": scenic.name,
        "category": scenic.category,
        "city": scenic.city,
        "lat": scenic.lat,
        "lng": scenic.lng,
        "description": scenic.description,
        "heat": scenic.heat,
        "rating": scenic.rating,
        "rating_count": scenic.rating_count,
        "tags": scenic.tags,
    }
    if score is not None:
        d["score"] = score
    return d


@router.get("/recommend", response_model=APIResponse)
async def get_recommended_places(
    k: int = Query(10, ge=1, le=50, description="返回前K个推荐"),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    获取个性化推荐景点

    基于用户兴趣和景点热度的Top-K推荐
    使用堆结构实现O(n·log k)复杂度的不完全排序
    """
    try:
        user_id = current_user.id if current_user else None
        user_interests = None
        if user_id:
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user_interests = user.interests

        scenics = db.query(ScenicArea).all()
        selected = top_k_recommend(
            scenics,
            k,
            lambda s: _scenic_score(s, user_interests),
        )
        result = [
            _scenic_to_dict(s, score=_scenic_score(s, user_interests)) for s in selected
        ]

        return APIResponse(
            code=200,
            msg="获取推荐成功",
            data=result,
        )
    except Exception as e:
        logger.error(f"获取推荐失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取推荐失败",
        )


@router.get("/trending", response_model=APIResponse)
async def get_trending_places(
    limit: int = Query(10, ge=1, le=50, description="返回最多多少个"),
    db: Session = Depends(get_db),
):
    """
    获取热门景点（按热度排序）

    基于用户浏览量、评分等因素
    """
    try:
        scenics = (
            db.query(ScenicArea).order_by(ScenicArea.heat.desc()).limit(limit).all()
        )
        result = [_scenic_to_dict(s) for s in scenics]

        return APIResponse(
            code=200,
            msg="获取热门景点成功",
            data=result,
        )
    except Exception as e:
        logger.error(f"获取热门景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取热门景点失败",
        )


@router.get("/search", response_model=APIResponse)
async def search_places(
    q: str = Query(..., min_length=1),
    sort_by: str = Query("relevance", pattern="^(relevance|rating|heat)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """搜索景点"""
    try:
        scenic_cond = or_(
            ScenicArea.name.contains(q),
            ScenicArea.category.contains(q),
        )
        place_cond = or_(
            Place.name.contains(q),
            Place.category.contains(q),
        )
        scenics = db.query(ScenicArea).filter(scenic_cond).all()
        places = db.query(Place).filter(place_cond).all()

        items = []
        for s in scenics:
            items.append(
                {
                    "kind": "scenic",
                    "id": s.id,
                    "name": s.name,
                    "category": s.category,
                    "city": s.city,
                    "lat": s.lat,
                    "lng": s.lng,
                    "heat": s.heat,
                    "rating": s.rating,
                    "rating_count": s.rating_count,
                    "tags": s.tags,
                }
            )
        for p in places:
            items.append(
                {
                    "kind": "place",
                    "id": p.id,
                    "name": p.name,
                    "type": p.type,
                    "category": p.category,
                    "lat": p.lat,
                    "lng": p.lng,
                    "heat": p.heat,
                    "rating": p.rating,
                    "rating_count": p.rating_count,
                    "tags": p.tags,
                }
            )

        if sort_by == "rating":
            items.sort(key=lambda x: x["rating"], reverse=True)
        elif sort_by == "heat":
            items.sort(key=lambda x: x["heat"], reverse=True)
        else:
            items.sort(key=lambda x: (x["name"], x["kind"]))

        total = len(items)
        offset = (page - 1) * page_size
        page_items = items[offset : offset + page_size]

        return APIResponse(
            code=200,
            msg="搜索成功",
            data={
                "items": page_items,
                "total": total,
                "page": page,
                "page_size": page_size,
            },
        )
    except Exception as e:
        logger.error(f"搜索景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索景点失败",
        )


@router.get("/categories", response_model=APIResponse)
async def get_categories(db: Session = Depends(get_db)):
    """获取景点分类列表"""
    try:
        scenic_cats = {
            c[0]
            for c in db.query(ScenicArea.category).distinct().all()
            if c[0]
        }
        place_cats = {
            c[0] for c in db.query(Place.category).distinct().all() if c[0]
        }
        category_list = sorted(scenic_cats | place_cats)

        return APIResponse(data=category_list)
    except Exception as e:
        logger.error(f"获取分类失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取分类失败",
        )


@router.get("/popular", response_model=APIResponse)
async def get_popular_places(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """获取热门景点"""
    try:
        scenics = (
            db.query(ScenicArea).order_by(ScenicArea.heat.desc()).limit(limit).all()
        )
        place_responses = [_scenic_to_dict(p) for p in scenics]

        return APIResponse(data=place_responses)
    except Exception as e:
        logger.error(f"获取热门景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取热门景点失败",
        )


@router.get("/scenic/{scenic_id}/children", response_model=APIResponse)
async def get_scenic_children(scenic_id: int, db: Session = Depends(get_db)):
    places = (
        db.query(Place).filter(Place.scenic_id == scenic_id).all()
    )
    place_responses = [
        {
            "id": p.id,
            "name": p.name,
            "type": p.type,
            "category": p.category,
            "lat": p.lat,
            "lng": p.lng,
            "scenic_id": p.scenic_id,
            "heat": p.heat,
            "rating": p.rating,
            "rating_count": p.rating_count,
            "tags": p.tags,
        }
        for p in places
    ]
    return APIResponse(
        code=200,
        msg="获取景区内地点成功",
        data=place_responses,
    )


@router.get("/nearby", response_model=APIResponse)
async def get_nearby_places(
    node_id: int = Query(...),
    radius: float = Query(1000, ge=0),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    """获取附近景点"""
    try:
        graph = get_graph()

        if not graph.node_exists(node_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="节点不存在",
            )

        from algorithms.dijkstra import find_nearby_nodes

        nearby_nodes = find_nearby_nodes(graph, node_id, radius, "distance")

        nearby_places = []
        for node_id, distance in nearby_nodes[:limit]:
            place = db.query(Place).filter(Place.id == node_id).first()
            if place:
                place_data = {
                    "id": place.id,
                    "name": place.name,
                    "type": place.type,
                    "category": place.category,
                    "lat": place.lat,
                    "lng": place.lng,
                    "heat": place.heat,
                    "rating": place.rating,
                    "rating_count": place.rating_count,
                    "tags": place.tags,
                    "distance": distance,
                }
                nearby_places.append(place_data)

        return APIResponse(data=nearby_places)
    except Exception as e:
        logger.error(f"获取附近景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取附近景点失败",
        )


@router.get("/scenic", response_model=APIResponse)
async def get_scenic_areas(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """获取景区列表（分页）"""
    try:
        query = db.query(ScenicArea)

        if category:
            query = query.filter(ScenicArea.category == category)
        if city:
            query = query.filter(ScenicArea.city == city)

        total = query.count()

        offset = (page - 1) * page_size
        scenic_areas = query.offset(offset).limit(page_size).all()

        scenic_responses = [
            {
                "id": s.id,
                "name": s.name,
                "type": "scenic",
                "category": s.category,
                "city": s.city,
                "lat": s.lat,
                "lng": s.lng,
                "heat": s.heat,
                "rating": s.rating,
                "rating_count": s.rating_count,
                "tags": s.tags,
                "description": s.description,
            }
            for s in scenic_areas
        ]

        return APIResponse(
            code=200,
            msg="获取景区列表成功",
            data={
                "items": scenic_responses,
                "total": total,
                "page": page,
                "page_size": page_size,
            },
        )
    except Exception as e:
        logger.error(f"获取景区列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取景区列表失败",
        )


@router.get("/all", response_model=APIResponse)
async def get_all_places(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    category: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    place_type: Optional[str] = Query(None, alias="type", pattern="^(building|facility|scenic)$"),
    db: Session = Depends(get_db),
):
    """获取所有地点（景区+内部地点）"""
    try:
        all_items = []
        
        # 获取景区数据
        scenic_query = db.query(ScenicArea)
        if category and category != "building" and category != "facility":
            scenic_query = scenic_query.filter(ScenicArea.category == category)
        if city:
            scenic_query = scenic_query.filter(ScenicArea.city == city)
        
        scenic_areas = scenic_query.all()
        for s in scenic_areas:
            all_items.append({
                "id": s.id,
                "name": s.name,
                "type": "scenic",
                "category": s.category,
                "city": s.city,
                "lat": s.lat,
                "lng": s.lng,
                "heat": s.heat,
                "rating": s.rating,
                "rating_count": s.rating_count,
                "tags": s.tags,
                "description": s.description,
            })
        
        # 获取内部地点数据
        place_query = db.query(Place)
        if category:
            place_query = place_query.filter(Place.category == category)
        if place_type:
            place_query = place_query.filter(Place.type == place_type)
        
        places = place_query.all()
        for p in places:
            all_items.append({
                "id": p.id,
                "name": p.name,
                "type": p.type,
                "category": p.category,
                "lat": p.lat,
                "lng": p.lng,
                "heat": p.heat,
                "rating": p.rating,
                "rating_count": p.rating_count,
                "tags": p.tags,
                "description": p.description,
            })

        # 分页处理
        total = len(all_items)
        offset = (page - 1) * page_size
        page_items = all_items[offset : offset + page_size]

        return APIResponse(
            code=200,
            msg="获取所有地点成功",
            data={
                "items": page_items,
                "total": total,
                "page": page,
                "page_size": page_size,
            },
        )
    except Exception as e:
        logger.error(f"获取所有地点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取所有地点失败",
        )


@router.get("/", response_model=APIResponse)
async def get_places(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    place_type: Optional[str] = Query(None, alias="type", pattern="^(building|facility)$"),
    db: Session = Depends(get_db),
):
    """获取景点列表（分页）"""
    try:
        query = db.query(Place)

        if category:
            query = query.filter(Place.category == category)
        if place_type:
            query = query.filter(Place.type == place_type)

        total = query.count()

        offset = (page - 1) * page_size
        places = query.offset(offset).limit(page_size).all()

        place_responses = [
            {
                "id": p.id,
                "name": p.name,
                "type": p.type,
                "category": p.category,
                "lat": p.lat,
                "lng": p.lng,
                "heat": p.heat,
                "rating": p.rating,
                "rating_count": p.rating_count,
                "tags": p.tags,
            }
            for p in places
        ]

        return APIResponse(
            code=200,
            msg="获取景点列表成功",
            data={
                "items": place_responses,
                "total": total,
                "page": page,
                "page_size": page_size,
            },
        )
    except Exception as e:
        logger.error(f"获取景点列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取景点列表失败",
        )


@router.get("/{place_id}", response_model=APIResponse)
async def get_place_detail(
    place_id: int,
    db: Session = Depends(get_db),
):
    """获取景点详情"""
    try:
        place = db.query(Place).filter(Place.id == place_id).first()

        if not place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="景点不存在",
            )

        recommend_service.increment_place_heat(db, place_id)

        result = {
            "id": place.id,
            "name": place.name,
            "type": place.type,
            "category": place.category,
            "lat": place.lat,
            "lng": place.lng,
            "scenic_id": place.scenic_id,
            "heat": place.heat,
            "rating": place.rating,
            "rating_count": place.rating_count,
            "tags": place.tags,
        }

        return APIResponse(
            code=200,
            msg="获取景点详情成功",
            data=result,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取景点详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取景点详情失败",
        )
