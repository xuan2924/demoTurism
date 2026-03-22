"""
附近查询API - 基于位置的搜索
"""

from fastapi import APIRouter, HTTPException, status, Query, Depends
from typing import Optional
from sqlalchemy.orm import Session
from schemas.dto import APIResponse
from models.database import get_db
from services import nearby as nearby_service
from core.graph_loader import get_global_graph
from algorithms.dijkstra import find_nearby_nodes
from schemas.dto import PlaceResponse
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/nearby", tags=["nearby facilities"])

@router.get("/places", response_model=APIResponse)
async def get_nearby_places(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_meters: float = Query(1000, ge=1, description="搜索半径（米）"),
    place_type: Optional[str] = Query(None, description="景点类型过滤"),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    查找附近的景点
    
    参数：
        latitude: 纬度
        longitude: 经度
        radius_meters: 搜索半径（米）
        place_type: 景点类型过滤 (scenic/building/facility)
        limit: 返回最多多少个结果
    """
    try:
        result = nearby_service.get_nearby_places(
            db,
            latitude,
            longitude,
            radius_meters,
            place_type,
            limit
        )
        
        return APIResponse(
            code=200,
            msg="查询成功",
            data=result
        )
    except Exception as e:
        logger.error(f"查询失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="查询失败"
        )

@router.get("/foods", response_model=APIResponse)
async def get_nearby_foods(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_meters: float = Query(1000, ge=1),
    cuisine_filter: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """查找附近的美食"""
    try:
        result = nearby_service.get_nearby_foods(
            db,
            latitude,
            longitude,
            radius_meters,
            cuisine_filter,
            limit
        )
        
        return APIResponse(
            code=200,
            msg="查询成功",
            data=result
        )
    except Exception as e:
        logger.error(f"查询失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="查询失败"
        )

@router.get("/diaries", response_model=APIResponse)
async def get_nearby_diaries(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_meters: float = Query(1000, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """查找附近的日记"""
    try:
        result = nearby_service.get_nearby_diaries(
            db,
            latitude,
            longitude,
            radius_meters,
            limit
        )
        
        return APIResponse(
            code=200,
            msg="查询成功",
            data=result
        )
    except Exception as e:
        logger.error(f"查询失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="查询失败"
        )

@router.get("/search", response_model=APIResponse)
async def search_places_by_location_and_keyword(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    keyword: str = Query(...),
    radius_meters: float = Query(1000, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """在特定位置范围内搜索景点"""
    try:
        result = nearby_service.search_places_by_location_and_keyword(
            db,
            latitude,
            longitude,
            keyword,
            radius_meters,
            limit
        )
        
        return APIResponse(
            code=200,
            msg="搜索成功",
            data=result
        )
    except Exception as e:
        logger.error(f"搜索失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="搜索失败"
        )

@router.get("/area", response_model=APIResponse)
async def get_places_by_area(
    min_lat: float = Query(..., ge=-90, le=90),
    max_lat: float = Query(..., ge=-90, le=90),
    min_lng: float = Query(..., ge=-180, le=180),
    max_lng: float = Query(..., ge=-180, le=180),
    place_type: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取某个区域内的所有景点"""
    try:
        result = nearby_service.get_places_by_area(
            db,
            min_lat,
            max_lat,
            min_lng,
            max_lng,
            place_type,
            limit
        )
        
        return APIResponse(
            code=200,
            msg="获取成功",
            data=result
        )
    except Exception as e:
        logger.error(f"获取失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取失败"
        )

@router.get("/scenic", response_model=APIResponse)
async def get_nearby_scenic_spots(
    node_id: int = Query(...),
    radius_m: float = Query(1000, ge=0),  # 默认1公里
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """获取附近景点"""
    try:
        graph = get_global_graph()
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="图数据未初始化"
        )
    
    if not graph.node_exists(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )
    
    # 使用Dijkstra算法查找附近节点
    nearby_nodes = find_nearby_nodes(graph, node_id, radius_m, "distance")
    
    # 限制返回数量
    nearby_nodes = nearby_nodes[:limit]
    
    # 获取景点信息
    node_ids = [node_id for node_id, _ in nearby_nodes]
    places = db.query(Place).filter(
        Place.id.in_(node_ids),
        Place.type == "scenic"
    ).all()
    
    # 构建响应数据
    result = []
    place_dict = {place.id: place for place in places}
    
    for node_id, distance in nearby_nodes:
        if node_id in place_dict:
            place = place_dict[node_id]
            place_data = PlaceResponse.from_orm(place).dict()
            place_data["distance"] = distance
            place_data["walking_time"] = distance / 1.4
            result.append(place_data)
    
    # 按热度排序
    result.sort(key=lambda x: x["heat"], reverse=True)
    
    return APIResponse(data=result)

@router.get("/facilities", response_model=APIResponse)
async def get_nearby_facilities(
    node_id: int = Query(..., description="当前节点ID"),
    radius_m: float = Query(1000, ge=0, description="搜索半径（米）"),
    category: Optional[str] = Query(None, description="设施类别过滤"),
    limit: int = Query(20, ge=1, le=100, description="返回数量限制"),
    db: Session = Depends(get_db)
):
    """
    查找附近的服务设施
    
    参数：
    - node_id: 当前节点ID
    - radius_m: 搜索半径（米）
    - category: 设施类别过滤
    - limit: 返回数量限制
    """
    try:
        graph = get_global_graph()
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="图数据未初始化"
        )
    
    if not graph.node_exists(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )
    
    # 使用Dijkstra算法查找附近节点
    from algorithms.dijkstra import find_nearby_nodes
    nearby_nodes = find_nearby_nodes(graph, node_id, radius_m, "distance")
    
    # 获取设施信息
    node_ids = [node_id for node_id, _ in nearby_nodes]
    query = db.query(Place).filter(
        Place.id.in_(node_ids),
        Place.type == "facility"
    )
    
    if category:
        query = query.filter(Place.category == category)
    
    facilities = query.limit(limit).all()
    
    # 构建响应数据
    result = []
    for facility in facilities:
        # 计算实际距离
        distance = next((dist for nid, dist in nearby_nodes if nid == facility.id), 0)
        
        result.append({
            "id": facility.id,
            "name": facility.name,
            "category": facility.category,
            "description": facility.description,
            "latitude": facility.lat,
            "longitude": facility.lng,
            "distance_m": distance,
            "walking_time": distance / 1.4  # 假设步行速度1.4m/s
        })
    
    # 按距离排序
    result.sort(key=lambda x: x["distance_m"])
    
    return APIResponse(data=result)

@router.get("/facilities/types", response_model=APIResponse)
async def get_facility_types(db: Session = Depends(get_db)):
    """获取设施类型列表"""
    facility_types = db.query(Place.category).filter(
        Place.type.in_(["facility", "building"])
    ).distinct().all()
    
    type_list = [facility_type[0] for facility_type in facility_types]
    
    return APIResponse(data=type_list)

@router.get("/emergency", response_model=APIResponse)
async def get_nearby_emergency_facilities(
    node_id: int = Query(...),
    radius_m: float = Query(2000, ge=0),  # 默认2公里
    db: Session = Depends(get_db)
):
    """获取附近应急设施"""
    try:
        graph = get_global_graph()
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="图数据未初始化"
        )
    
    if not graph.node_exists(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )
    
    # 应急设施分类
    emergency_categories = ["医院", "药店", "警察局", "消防站", "急救中心"]
    
    # 使用Dijkstra算法查找附近节点
    nearby_nodes = find_nearby_nodes(graph, node_id, radius_m, "distance")
    
    # 获取应急设施信息
    node_ids = [node_id for node_id, _ in nearby_nodes]
    places = db.query(Place).filter(
        Place.id.in_(node_ids),
        Place.category.in_(emergency_categories)
    ).all()
    
    # 构建响应数据
    result = []
    place_dict = {place.id: place for place in places}
    
    for node_id, distance in nearby_nodes:
        if node_id in place_dict:
            place = place_dict[node_id]
            place_data = PlaceResponse.from_orm(place).dict()
            place_data["distance"] = distance
            place_data["walking_time"] = distance / 1.4
            result.append(place_data)
    
    # 按距离排序
    result.sort(key=lambda x: x["distance"])
    
    return APIResponse(data=result)

@router.get("/services", response_model=APIResponse)
async def get_nearby_services(
    node_id: int = Query(...),
    radius_m: float = Query(1000, ge=0),  # 默认1公里
    service_type: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """获取附近服务设施"""
    try:
        graph = get_global_graph()
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="图数据未初始化"
        )
    
    if not graph.node_exists(node_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="节点不存在"
        )
    
    # 服务设施分类
    service_categories = ["餐厅", "商店", "银行", "ATM", "厕所", "休息区", "停车场"]
    
    if service_type:
        service_categories = [service_type]
    
    # 使用Dijkstra算法查找附近节点
    nearby_nodes = find_nearby_nodes(graph, node_id, radius_m, "distance")
    
    # 获取服务设施信息
    node_ids = [node_id for node_id, _ in nearby_nodes]
    places = db.query(Place).filter(
        Place.id.in_(node_ids),
        Place.category.in_(service_categories)
    ).all()
    
    # 构建响应数据
    result = []
    place_dict = {place.id: place for place in places}
    
    for node_id, distance in nearby_nodes:
        if node_id in place_dict:
            place = place_dict[node_id]
            place_data = PlaceResponse.from_orm(place).dict()
            place_data["distance"] = distance
            place_data["walking_time"] = distance / 1.4
            result.append(place_data)
    
    # 按距离排序
    result.sort(key=lambda x: x["distance"])
    
    return APIResponse(data=result)
