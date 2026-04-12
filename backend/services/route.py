"""
路线规划服务：支持多点游览、TSP、室内导航
"""

from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
from models.tables import Place, Edge
from algorithms.dijkstra import find_shortest_path, find_multiple_targets
from algorithms.tsp_dp import tsp_dp, find_optimal_tour
from algorithms.graph import Graph, Node as GraphNode, Edge as GraphEdge
from core.graph_loader import get_global_graph
import math

def _expand_waypoints_to_full_path(
    graph: Graph,
    waypoints: List[int],
    strategy: str = "distance",
    vehicle: str = "walk"
) -> List[int]:
    """将路点列表展开为包含所有中间节点的完整路径"""
    if len(waypoints) <= 1:
        return waypoints
    full_path = [waypoints[0]]
    for i in range(len(waypoints) - 1):
        leg_path, _ = find_shortest_path(graph, waypoints[i], waypoints[i + 1], strategy, vehicle)
        if leg_path and len(leg_path) > 1:
            full_path.extend(leg_path[1:])
    return full_path

def plan_route(
    db: Session,
    start_node: int,
    end_nodes: List[int],
    strategy: str = "distance",
    vehicle: str = "walk",
    return_to_start: bool = False
) -> Dict:
    """
    规划路线
    
    参数：
        db: 数据库会话
        start_node: 起点ID
        end_nodes: 目标点ID列表
        strategy: "distance" | "time" | "multimodal"
        vehicle: 交通工具 "walk" | "bike" | "cart"
        return_to_start: 是否返回起点
    
    返回：
        {
            "waypoints": [node_ids],
            "segments": [
                {
                    "from": int,
                    "to": int,
                    "distance": float,
                    "time": float,
                    "path": [node_ids]
                },
                ...
            ],
            "total_distance": float,
            "total_time": float,
            "estimated_duration": str
        }
    """
    # 获取全局图
    graph = get_global_graph()
    
    if not graph:
        return {"error": "图数据未初始化"}
    
    # 如果只有一个目标点，直接使用Dijkstra
    if len(end_nodes) == 1:
        return _plan_single_target_route(
            db, graph, start_node, end_nodes[0],
            strategy, vehicle, return_to_start
        )
    
    # 多目标点：使用TSP
    return _plan_multi_target_route(
        db, graph, start_node, end_nodes,
        strategy, vehicle, return_to_start
    )

def _plan_single_target_route(
    db: Session,
    graph: Graph,
    start_node: int,
    end_node: int,
    strategy: str = "distance",
    vehicle: str = "walk",
    return_to_start: bool = False
) -> Dict:
    """规划单目标路线"""
    # 查找最短路径
    path, cost = find_shortest_path(graph, start_node, end_node, strategy, vehicle)
    
    if not path:
        return {"error": "无法到达目标点"}
    
    # 构建返回数据
    segments = _build_route_segments(db, graph, path, vehicle)
    
    # 计算总距离和时间
    total_distance = _calculate_total_distance(segments)
    total_time = _calculate_total_time(segments, vehicle)
    
    waypoints = path
    
    # 如果需要返回起点
    if return_to_start and path[-1] != start_node:
        return_path, return_cost = find_shortest_path(
            graph, path[-1], start_node, strategy, vehicle
        )
        if return_path:
            return_segments = _build_route_segments(db, graph, return_path[1:], vehicle)
            segments.extend(return_segments)
            waypoints.extend(return_path[1:])
            total_distance += _calculate_total_distance(return_segments)
            total_time += _calculate_total_time(return_segments, vehicle)
    
    return {
        "waypoints": waypoints,
        "segments": segments,
        "total_distance": total_distance,
        "total_time": total_time,
        "estimated_duration": _format_duration(total_time)
    }

def _plan_multi_target_route(
    db: Session,
    graph: Graph,
    start_node: int,
    end_nodes: List[int],
    strategy: str = "distance",
    vehicle: str = "walk",
    return_to_start: bool = False
) -> Dict:
    """规划多目标路线（TSP）"""
    # 使用TSP求解最优访问顺序
    tsp_path, _ = tsp_dp(
        graph, start_node, end_nodes,
        return_to_start=return_to_start,
        strategy=strategy
    )
    
    if not tsp_path:
        return {"error": "无法规划路线"}
    
    # 从TSP结果中提取有序路点（兼容DP仅返回路点和贪心返回完整路径两种情况）
    key_nodes_set = set([start_node] + end_nodes)
    ordered_waypoints = []
    seen = set()
    for node in tsp_path:
        if node in key_nodes_set and node not in seen:
            ordered_waypoints.append(node)
            seen.add(node)
    
    if not ordered_waypoints:
        ordered_waypoints = tsp_path

    # 逐段用Dijkstra展开为完整路径
    full_path = _expand_waypoints_to_full_path(graph, ordered_waypoints, strategy, vehicle)
    
    # 构建路由段
    segments = _build_route_segments(db, graph, full_path, vehicle)
    
    # 计算总距离和时间
    total_distance = _calculate_total_distance(segments)
    total_time = _calculate_total_time(segments, vehicle)
    
    return {
        "waypoints": ordered_waypoints,
        "segments": segments,
        "total_distance": total_distance,
        "total_time": total_time,
        "estimated_duration": _format_duration(total_time),
        "strategy": "tsp"
    }

def _build_route_segments(
    db: Session,
    graph: Graph,
    path: List[int],
    vehicle: str = "walk"
) -> List[Dict]:
    """
    从路径构建路由段详情
    
    包括每段的距离、时间等信息
    """
    segments = []
    
    for i in range(len(path) - 1):
        from_node = path[i]
        to_node = path[i + 1]
        
        # 获取节点信息
        from_place = db.query(Place).filter(Place.id == from_node).first()
        to_place = db.query(Place).filter(Place.id == to_node).first()
        
        # 获取边信息
        edge = db.query(Edge).filter(
            Edge.from_id == from_node,
            Edge.to_id == to_node,
            Edge.road_type == vehicle
        ).first()
        
        if not edge:
            # 如果特定交通工具的边不存在，使用任何可用的边
            edge = db.query(Edge).filter(
                Edge.from_id == from_node,
                Edge.to_id == to_node
            ).first()
        
        if not edge:
            continue
        
        # 计算时间
        if edge.ideal_speed > 0:
            time_cost = edge.distance / (edge.ideal_speed * edge.congestion)
        else:
            time_cost = 0
        
        segment = {
            "from": from_node,
            "from_name": from_place.name if from_place else f"Node {from_node}",
            "from_lat": from_place.lat if from_place else None,
            "from_lng": from_place.lng if from_place else None,
            "to": to_node,
            "to_name": to_place.name if to_place else f"Node {to_node}",
            "to_lat": to_place.lat if to_place else None,
            "to_lng": to_place.lng if to_place else None,
            "distance": edge.distance,
            "time": time_cost,
            "vehicle": vehicle,
            "congestion": edge.congestion
        }
        
        segments.append(segment)
    
    return segments

def _calculate_total_distance(segments: List[Dict]) -> float:
    """计算总距离"""
    return sum(segment.get("distance", 0) for segment in segments)

def _calculate_total_time(segments: List[Dict], vehicle: str = "walk") -> float:
    """计算总时间（秒）"""
    return sum(segment.get("time", 0) for segment in segments)

def _format_duration(seconds: float) -> str:
    """格式化时间显示"""
    if seconds < 60:
        return f"{int(seconds)}秒"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes}分钟"
    else:
        hours = int(seconds / 3600)
        minutes = int((seconds % 3600) / 60)
        return f"{hours}小时{minutes}分钟"

def find_nearby_places(
    db: Session,
    place_id: int,
    radius_meters: float = 1000,
    limit: int = 10
) -> List[Dict]:
    """
    查找附近的地点
    
    参数：
        db: 数据库会话
        place_id: 参考地点ID
        radius_meters: 搜索半径（米）
        limit: 返回最多多少个结果
    
    返回：
        附近地点列表
    """
    # 获取参考地点
    reference_place = db.query(Place).filter(Place.id == place_id).first()
    if not reference_place:
        return []
    
    # 查询所有其他地点
    all_places = db.query(Place).filter(Place.id != place_id).all()
    
    # 计算距离并过滤
    nearby = []
    for place in all_places:
        # 使用欧几里得距离近似
        distance = _calculate_euclidean_distance(
            reference_place.lat, reference_place.lng,
            place.lat, place.lng
        )
        
        if distance <= radius_meters:
            nearby.append({
                "id": place.id,
                "name": place.name,
                "type": place.type,
                "category": place.category,
                "distance": distance,
                "lat": place.lat,
                "lng": place.lng,
                "rating": place.rating
            })
    
    # 按距离排序并限制结果数量
    nearby.sort(key=lambda x: x["distance"])
    return nearby[:limit]

def _calculate_euclidean_distance(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float
) -> float:
    """
    计算两点间的欧几里得距离
    
    简化实现：1度纬度 ≈ 111km，1度经度 ≈ 111km * cos(lat)
    """
    dlat = (lat2 - lat1) * 111000  # 转换为米
    dlng = (lng2 - lng1) * 111000 * math.cos(math.radians(lat1))
    
    return math.sqrt(dlat**2 + dlng**2)

def navigate_indoors(
    db: Session,
    start_place_id: int,
    end_place_id: int,
    building_id: int
) -> Optional[Dict]:
    """
    室内导航：同一景区（scenic）内的点位路径
    
    参数：
        db: 数据库会话
        start_place_id: 起点ID
        end_place_id: 终点ID
        building_id: 景区ID（scenic_area.id）
    
    返回：
        导航信息或None
    """
    places_in_building = db.query(Place).filter(
        Place.scenic_id == building_id
    ).all()
    
    if not places_in_building:
        return None
    
    # 查找起点和终点
    start = None
    end = None
    for place in places_in_building:
        if place.id == start_place_id:
            start = place
        if place.id == end_place_id:
            end = place
    
    if not start or not end:
        return None
    
    return {
        "building_id": building_id,
        "start": {
            "id": start.id,
            "name": start.name,
            "lat": start.lat,
            "lng": start.lng
        },
        "end": {
            "id": end.id,
            "name": end.name,
            "lat": end.lat,
            "lng": end.lng
        },
        "instruction": f"请使用电梯或楼梯从{start.name}到达{end.name}",
        "has_elevator": True
    }
