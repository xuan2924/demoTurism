"""
景点管理API - 包含推荐、热度排序等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import List, Optional
import math
from models.database import get_db
from models.tables import Place, User
from schemas.dto import APIResponse, PlaceResponse, PlaceCreate, PlaceUpdate, PaginatedResponse
from services import recommend as recommend_service
from core.graph_loader import get_global_graph
from algorithms.heap import top_k_recommend
from api.auth import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/places", tags=["places"])

# 具体路径路由放在前面
@router.get("/recommend", response_model=APIResponse)
async def get_recommended_places(
    k: int = Query(10, ge=1, le=50, description="返回前K个推荐"),
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取个性化推荐景点
    
    基于用户兴趣和景点热度的Top-K推荐
    使用堆结构实现O(n·log k)复杂度的不完全排序
    """
    try:
        # 如果用户未登录，返回通用推荐
        user_id = current_user.id if current_user else None
        
        if user_id:
            result = recommend_service.get_recommended_places_for_user(db, user_id, k)
        else:
            result = recommend_service.get_top_k_places(db, k)
        
        return APIResponse(
            code=200,
            msg="获取推荐成功",
            data=result
        )
    except Exception as e:
        logger.error(f"获取推荐失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取推荐失败"
        )

@router.get("/trending", response_model=APIResponse)
async def get_trending_places(
    limit: int = Query(10, ge=1, le=50, description="返回最多多少个"),
    db: Session = Depends(get_db)
):
    """
    获取热门景点（按热度排序）
    
    基于用户浏览量、评分等因素
    """
    try:
        result = recommend_service.get_trending_places(db, limit)
        
        return APIResponse(
            code=200,
            msg="获取热门景点成功",
            data=result
        )
    except Exception as e:
        logger.error(f"获取热门景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取热门景点失败"
        )

@router.get("/search", response_model=APIResponse)
async def search_places(
    q: str = Query(..., min_length=1),
    sort_by: str = Query("relevance", pattern="^(relevance|rating|heat)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """搜索景点"""
    try:
        # 构建搜索条件
        search_condition = or_(
            Place.name.contains(q),
            Place.category.contains(q)
        )
        
        query = db.query(Place).filter(search_condition)
        
        # 排序
        if sort_by == "rating":
            query = query.order_by(Place.rating.desc())
        elif sort_by == "heat":
            query = query.order_by(Place.heat.desc())
        else:  # relevance
            query = query.order_by(Place.name)
        
        # 计算总数
        total = query.count()
        
        # 分页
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
                "tags": p.tags
            }
            for p in places
        ]
        
        return APIResponse(
            code=200,
            msg="搜索成功",
            data={
                "items": place_responses,
                "total": total,
                "page": page,
                "page_size": page_size
            }
        )
    except Exception as e:
        logger.error(f"搜索景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索景点失败"
        )

@router.get("/categories", response_model=APIResponse)
async def get_categories(db: Session = Depends(get_db)):
    """获取景点分类列表"""
    try:
        categories = db.query(Place.category).distinct().all()
        category_list = [cat[0] for cat in categories if cat[0]]
        
        return APIResponse(data=category_list)
    except Exception as e:
        logger.error(f"获取分类失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取分类失败"
        )

@router.get("/popular", response_model=APIResponse)
async def get_popular_places(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取热门景点"""
    try:
        places = db.query(Place).order_by(Place.heat.desc()).limit(limit).all()
        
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
                "tags": p.tags
            }
            for p in places
        ]
        
        return APIResponse(data=place_responses)
    except Exception as e:
        logger.error(f"获取热门景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取热门景点失败"
        )

@router.get("/nearby", response_model=APIResponse)
async def get_nearby_places(
    node_id: int = Query(...),
    radius: float = Query(1000, ge=0),  # 默认1公里
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取附近景点"""
    try:
        graph = get_global_graph()
        
        if not graph.node_exists(node_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="节点不存在"
            )
        
        # 使用Dijkstra算法查找附近节点
        from algorithms.dijkstra import find_nearby_nodes
        nearby_nodes = find_nearby_nodes(graph, node_id, radius, "distance")
        
        # 获取对应的景点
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
                    "distance": distance  # 添加距离信息
                }
                nearby_places.append(place_data)
        
        return APIResponse(data=nearby_places)
    except Exception as e:
        logger.error(f"获取附近景点失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取附近景点失败"
        )

@router.get("/", response_model=APIResponse)
async def get_places(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    place_type: Optional[str] = Query(None, alias="type"),
    db: Session = Depends(get_db)
):
    """获取景点列表（分页）"""
    try:
        query = db.query(Place)
        
        # 过滤条件
        if category:
            query = query.filter(Place.category == category)
        if place_type:
            query = query.filter(Place.type == place_type)
        
        # 计算总数
        total = query.count()
        
        # 分页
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
                "tags": p.tags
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
                "page_size": page_size
            }
        )
    except Exception as e:
        logger.error(f"获取景点列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取景点列表失败"
        )

# 参数路由放在最后
@router.get("/{place_id}", response_model=APIResponse)
async def get_place_detail(
    place_id: int,
    db: Session = Depends(get_db)
):
    """获取景点详情"""
    try:
        place = db.query(Place).filter(Place.id == place_id).first()
        
        if not place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="景点不存在"
            )
        
        # 增加热度
        recommend_service.increment_place_heat(db, place_id)
        
        result = {
            "id": place.id,
            "name": place.name,
            "type": place.type,
            "category": place.category,
            "lat": place.lat,
            "lng": place.lng,
            "parent_id": place.parent_id,
            "heat": place.heat,
            "rating": place.rating,
            "rating_count": place.rating_count,
            "tags": place.tags
        }
        
        return APIResponse(
            code=200,
            msg="获取景点详情成功",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取景点详情失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取景点详情失败"
        )
