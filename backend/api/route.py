"""
路线规划API - 支持单目标、多目标(TSP)、多工具路线规划
"""

from fastapi import APIRouter, HTTPException, status, Query, Depends
from typing import List, Optional
from sqlalchemy.orm import Session
from schemas.dto import APIResponse, RoutePlanRequest
from models.database import get_db
from services import route as route_service
from core.graph_loader import get_global_graph
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/route", tags=["route planning"])

@router.post("/plan", response_model=APIResponse)
async def plan_route(
    request: RoutePlanRequest,
    db: Session = Depends(get_db)
):
    """
    规划路线
    
    支持：
    - 单目标路线规划（Dijkstra）
    - 多目标路线优化（TSP）
    - 多交通工具混合路线
    - 返回起点选项
    """
    try:
        result = route_service.plan_route(
            db,
            start_node=request.start_node,
            end_nodes=request.end_nodes,
            strategy=request.strategy,
            vehicle=request.vehicle,
            return_to_start=request.return_to_start
        )
        
        return APIResponse(
            code=200,
            msg="路线规划成功",
            data=result
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"路线规划失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="路线规划失败"
        )

@router.get("/nearby", response_model=APIResponse)
async def get_nearby(
    place_id: int = Query(...),
    radius: float = Query(1000, description="搜索半径（米）"),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """
    查询附近的地点
    
    参数：
        place_id: 参考地点ID
        radius: 搜索半径（米），默认1000米
        limit: 返回最多多少个结果
    """
    try:
        result = route_service.find_nearby_places(db, place_id, radius, limit)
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

@router.get("/indoor/{building_id}", response_model=APIResponse)
async def indoor_navigation(
    building_id: int,
    start_id: int = Query(...),
    end_id: int = Query(...),
    db: Session = Depends(get_db)
):
    """
    室内导航：在同一建筑内规划路径
    
    基于parent_id逻辑的跨楼层路径搜索
    """
    try:
        result = route_service.navigate_indoors(db, start_id, end_id, building_id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="无法规划室内路线"
            )
        
        return APIResponse(
            code=200,
            msg="室内导航成功",
            data=result
        )
    except Exception as e:
        logger.error(f"室内导航失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="室内导航失败"
        )
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="无法找到可达路径"
                )
            
            segments = _create_segments(graph, path, request.vehicle)
            
        else:
            # 多目标路径规划（TSP）
            if request.strategy == "distance":
                path, total_cost = tsp_dp(
                    graph, 
                    request.start_node, 
                    request.end_nodes, 
                    request.return_to_start
                )
            else:
                # 对于时间和多模式策略，使用贪心算法
                path, total_cost = greedy_tsp(
                    graph, 
                    request.start_node, 
                    request.end_nodes, 
                    request.return_to_start
                )
            
            if not path or total_cost == float('inf'):
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="无法找到可达路径"
                )
            
            segments = _create_segments(graph, path, request.vehicle)
        
        # 计算总距离和时间
        total_distance = sum(seg.distance for seg in segments)
        total_time = sum(seg.time for seg in segments)
        
        route_response = RouteResponse(
            path=path,
            total_distance=total_distance,
            total_time=total_time,
            segments=segments
        )
        
        return APIResponse(data=route_response.dict())
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"路径规划失败: {str(e)}"
        )

@router.get("/indoor", response_model=APIResponse)
async def indoor_navigation(
    building_id: int = Query(...),
    src_floor: int = Query(...),
    src_room: str = Query(...),
    dst_floor: int = Query(...),
    dst_room: str = Query(...)
):
    """室内导航"""
    try:
        graph = get_graph()
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="图数据未初始化"
        )
    
    # 室内导航逻辑（简化实现）
    # 实际应用中需要更复杂的室内地图数据结构
    
    # 查找建筑内的入口和出口节点
    building_nodes = graph.get_nodes_by_type("building")
    entrance_nodes = [node for node in building_nodes if node.id == building_id]
    
    if not entrance_nodes:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="建筑物不存在"
        )
    
    # 简化的室内路径规划
    # 实际应用中需要楼层平面图和房间连接关系
    indoor_segments = [
        {
            "floor": src_floor,
            "instruction": f"从 {src_room} 出发，向楼梯间移动",
            "distance": 50.0,
            "time": 60.0
        },
        {
            "floor": src_floor,
            "instruction": f"乘坐楼梯到 {dst_floor} 层",
            "distance": 30.0,
            "time": 45.0
        },
        {
            "floor": dst_floor,
            "instruction": f"从楼梯间移动到 {dst_room}",
            "distance": 40.0,
            "time": 48.0
        }
    ]
    
    return APIResponse(data={
        "building_id": building_id,
        "segments": indoor_segments,
        "total_distance": sum(seg["distance"] for seg in indoor_segments),
        "total_time": sum(seg["time"] for seg in indoor_segments)
    })

@router.get("/shortest", response_model=APIResponse)
async def shortest_path(
    start: int = Query(...),
    end: int = Query(...),
    strategy: str = Query("distance", pattern="^(distance|time)$"),
    vehicle: str = Query("walk", pattern="^(walk|bike|cart)$")
):
    """计算两点间最短路径"""
    try:
        graph = get_graph()
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="图数据未初始化"
        )
    
    if not graph.node_exists(start):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"起始节点 {start} 不存在"
        )
    
    if not graph.node_exists(end):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"目标节点 {end} 不存在"
        )
    
    try:
        path, total_cost = find_shortest_path(graph, start, end, strategy, vehicle)
        
        if not path:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="无法找到可达路径"
            )
        
        segments = _create_segments(graph, path, vehicle)
        total_distance = sum(seg.distance for seg in segments)
        total_time = sum(seg.time for seg in segments)
        
        route_response = RouteResponse(
            path=path,
            total_distance=total_distance,
            total_time=total_time,
            segments=segments
        )
        
        return APIResponse(data=route_response.dict())
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"路径计算失败: {str(e)}"
        )

def _create_segments(graph: Graph, path: List[int], vehicle: str) -> List[RouteSegment]:
    """根据路径创建路段详情"""
    segments = []
    
    for i in range(len(path) - 1):
        from_node = path[i]
        to_node = path[i + 1]
        
        # 获取边信息
        target_edge = None
        for edge in graph.get_edges():
            if (edge.from_id == from_node and edge.to_id == to_node) or \
               (edge.from_id == to_node and edge.to_id == from_node):
                target_edge = edge
                break
        
        if target_edge:
            segment = RouteSegment(
                from_node=from_node,
                to=to_node,
                distance=target_edge.distance,
                time=target_edge.get_time_cost(vehicle),
                road_type=target_edge.road_type
            )
            segments.append(segment)
    
    return segments
