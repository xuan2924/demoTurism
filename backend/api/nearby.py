from fastapi import APIRouter, HTTPException, status, Query, Depends
from typing import List, Optional
from schemas.dto import PlaceResponse, APIResponse
from algorithms.dijkstra import find_nearby_nodes
from core.graph_loader import get_graph
from sqlalchemy.orm import Session
from models.database import get_db
from models.tables import Place

router = APIRouter(prefix="/nearby", tags=["nearby facilities"])

@router.get("/facilities", response_model=APIResponse)
async def get_nearby_facilities(
    node_id: int = Query(...),
    radius_m: float = Query(500, ge=0),  # 默认500米
    category: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取附近设施"""
    try:
        graph = get_graph()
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
    
    # 获取节点信息
    node_ids = [node_id for node_id, _ in nearby_nodes]
    places = db.query(Place).filter(Place.id.in_(node_ids)).all()
    
    # 过滤分类
    if category:
        places = [place for place in places if place.category == category]
    
    # 构建响应数据
    result = []
    place_dict = {place.id: place for place in places}
    
    for node_id, distance in nearby_nodes:
        if node_id in place_dict:
            place = place_dict[node_id]
            place_data = PlaceResponse.from_orm(place).dict()
            place_data["distance"] = distance
            
            # 计算步行时间（假设步行速度1.4m/s）
            place_data["walking_time"] = distance / 1.4
            
            result.append(place_data)
    
    return APIResponse(data=result)

@router.get("/scenic", response_model=APIResponse)
async def get_nearby_scenic_spots(
    node_id: int = Query(...),
    radius_m: float = Query(1000, ge=0),  # 默认1公里
    limit: int = Query(5, ge=1, le=20),
    db: Session = Depends(get_db)
):
    """获取附近景点"""
    try:
        graph = get_graph()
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
        graph = get_graph()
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
        graph = get_graph()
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
