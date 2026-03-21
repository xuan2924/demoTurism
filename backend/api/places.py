"""
景点管理API - 包含推荐、热度排序等功能
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from models.database import get_db
from models.tables import Place
from schemas.dto import APIResponse, PlaceResponse
from services import recommend as recommend_service
from api.auth import get_current_user
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/places", tags=["places"])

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
        page_size=page_size,
        total_pages=math.ceil(total / page_size)
    )
    
    return APIResponse(data=paginated_response.dict())

@router.get("/{place_id}", response_model=APIResponse)
async def get_place_detail(place_id: int, db: Session = Depends(get_db)):
    """获取景点详情"""
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="景点不存在"
        )
    
    place_response = PlaceResponse.from_orm(place)
    return APIResponse(data=place_response.dict())

@router.get("/search", response_model=APIResponse)
async def search_places(
    q: str = Query(..., min_length=1),
    sort_by: str = Query("relevance", pattern="^(relevance|rating|heat)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """搜索景点"""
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
    
    place_responses = [PlaceResponse.from_orm(place) for place in places]
    
    paginated_response = PaginatedResponse(
        items=place_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size)
    )
    
    return APIResponse(data=paginated_response.dict())

@router.get("/recommend", response_model=APIResponse)
async def recommend_places(
    scenic_id: Optional[int] = Query(None),
    strategy: str = Query("heat", pattern="^(heat|rating|distance)$"),
    k: int = Query(10, ge=1, le=50),
    category: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取景点推荐"""
    query = db.query(Place)
    
    # 如果指定了景区ID，获取同类型的景点
    if scenic_id:
        scenic_place = db.query(Place).filter(Place.id == scenic_id).first()
        if scenic_place:
            query = query.filter(Place.category == scenic_place.category)
    
    # 过滤分类
    if category:
        query = query.filter(Place.category == category)
    
    places = query.all()
    
    # 定义评分函数
    def score_fn(place):
        if strategy == "heat":
            return place.heat
        elif strategy == "rating":
            return place.rating * place.rating_count  # 加权评分
        elif strategy == "distance" and scenic_id:
            graph = get_graph()
            try:
                distance = graph.calculate_distance(scenic_id, place.id)
                return 1.0 / (distance + 1)  # 距离越近分数越高
            except:
                return 0.0
        return place.heat
    
    # 使用Top-K算法推荐
    recommended_places = top_k_recommend(places, k, score_fn)
    place_responses = [PlaceResponse.from_orm(place) for place in recommended_places]
    
    return APIResponse(data=place_responses)

@router.get("/categories", response_model=APIResponse)
async def get_categories(db: Session = Depends(get_db)):
    """获取景点分类列表"""
    categories = db.query(Place.category).distinct().all()
    category_list = [cat[0] for cat in categories]
    
    return APIResponse(data=category_list)

@router.get("/popular", response_model=APIResponse)
async def get_popular_places(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取热门景点"""
    places = db.query(Place).order_by(Place.heat.desc()).limit(limit).all()
    place_responses = [PlaceResponse.from_orm(place) for place in places]
    
    return APIResponse(data=place_responses)

@router.get("/nearby", response_model=APIResponse)
async def get_nearby_places(
    node_id: int = Query(...),
    radius: float = Query(1000, ge=0),  # 默认1公里
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取附近景点"""
    graph = get_graph()
    
    if not graph.node_exists(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )
    
    # 使用Dijkstra算法查找附近节点
    from algorithms.dijkstra import find_nearby_nodes
    nearby_nodes = find_nearby_nodes(graph, node_id, radius, "distance")
    
    # 限制返回数量
    nearby_nodes = nearby_nodes[:limit]
    
    # 获取景点信息
    place_ids = [node_id for node_id, _ in nearby_nodes]
    places = db.query(Place).filter(Place.id.in_(place_ids)).all()
    
    # 构建响应数据
    result = []
    place_dict = {place.id: place for place in places}
    
    for node_id, distance in nearby_nodes:
        if node_id in place_dict:
            place = place_dict[node_id]
            place_data = PlaceResponse.from_orm(place).dict()
            place_data["distance"] = distance
            result.append(place_data)
    
    return APIResponse(data=result)

@router.post("/{place_id}/heat", response_model=APIResponse)
async def update_place_heat(
    place_id: int,
    db: Session = Depends(get_db)
):
    """更新景点热度"""
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="景点不存在"
        )
    
    # 增加热度
    place.heat += 1
    db.commit()
    
    # 同步到图结构
    try:
        from core.graph_loader import get_graph_loader
        graph_loader = get_graph_loader()
        graph_loader.update_node_heat(place_id, 1)
    except:
        pass  # 图结构未初始化时忽略
    
    return APIResponse(data={"heat": place.heat})

@router.post("/{place_id}/rating", response_model=APIResponse)
async def rate_place(
    place_id: int,
    rating: float = Query(..., ge=0, le=5),
    db: Session = Depends(get_db)
):
    """景点评分"""
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="景点不存在"
        )
    
    # 更新加权评分
    total_score = place.rating * place.rating_count + rating
    place.rating_count += 1
    place.rating = total_score / place.rating_count
    
    db.commit()
    
    return APIResponse(data={
        "rating": place.rating,
        "rating_count": place.rating_count
    })

# 管理员接口（需要权限验证）
@router.post("/", response_model=APIResponse)
async def create_place(
    place_data: PlaceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_placeholder)
):
    """创建景点（管理员）"""
    place = Place(**place_data.dict())
    db.add(place)
    db.commit()
    db.refresh(place)
    
    place_response = PlaceResponse.from_orm(place)
    return APIResponse(data=place_response.dict())

@router.put("/{place_id}", response_model=APIResponse)
async def update_place(
    place_id: int,
    place_update: PlaceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_placeholder)
):
    """更新景点信息（管理员）"""
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="景点不存在"
        )
    
    update_data = place_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(place, field, value)
    
    db.commit()
    db.refresh(place)
    
    place_response = PlaceResponse.from_orm(place)
    return APIResponse(data=place_response.dict())
