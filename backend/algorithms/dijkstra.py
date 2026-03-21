from typing import Dict, List, Tuple, Optional, Set
from algorithms.graph import Graph, Edge
from algorithms.heap import MinHeap
import math

class DijkstraResult:
    """Dijkstra算法结果"""
    
    def __init__(self):
        self.distances: Dict[int, float] = {}
        self.previous: Dict[int, Optional[int]] = {}
        self.visited: Set[int] = set()
    
    def get_path(self, target: int) -> List[int]:
        """获取从起点到目标点的路径"""
        if target not in self.distances or self.distances[target] == math.inf:
            return []
        
        path = []
        current = target
        while current is not None:
            path.append(current)
            current = self.previous.get(current)
        
        return path[::-1]  # 反转路径
    
    def get_distance(self, target: int) -> float:
        """获取到目标点的距离"""
        return self.distances.get(target, math.inf)

def dijkstra_distance(graph: Graph, start: int) -> DijkstraResult:
    """
    基于距离的Dijkstra算法（最短距离）
    
    使用场景：查找两点间的最短物理距离
    时间复杂度：O((V+E)log V)
    """
    result = DijkstraResult()
    
    # 初始化
    for node_id in graph.get_nodes():
        result.distances[node_id] = math.inf
        result.previous[node_id] = None
    
    result.distances[start] = 0
    
    # 使用优先队列
    heap = MinHeap()
    heap.push((0, start))
    
    while heap:
        current_dist, current_node = heap.pop()
        
        if current_node in result.visited:
            continue
        
        result.visited.add(current_node)
        
        # 检查所有邻居
        for edge in graph.get_neighbors(current_node):
            neighbor = edge.to
            distance = current_dist + edge.distance
            
            if distance < result.distances[neighbor]:
                result.distances[neighbor] = distance
                result.previous[neighbor] = current_node
                heap.push((distance, neighbor))
    
    return result

def dijkstra_time(graph: Graph, start: int, vehicle: str = "walk") -> DijkstraResult:
    """
    基于时间的Dijkstra算法（最短时间）
    
    考虑拥挤度和交通工具速度
    参数：
        vehicle: "walk" | "bike" | "cart"
    """
    result = DijkstraResult()
    
    # 初始化
    for node_id in graph.get_nodes():
        result.distances[node_id] = math.inf
        result.previous[node_id] = None
    
    result.distances[start] = 0
    
    # 使用优先队列
    heap = MinHeap()
    heap.push((0, start))
    
    while heap:
        current_time, current_node = heap.pop()
        
        if current_node in result.visited:
            continue
        
        result.visited.add(current_node)
        
        # 检查所有邻居
        for edge in graph.get_neighbors(current_node):
            neighbor = edge.to
            time_cost = current_time + edge.get_time_cost(vehicle)
            
            if time_cost < result.distances[neighbor]:
                result.distances[neighbor] = time_cost
                result.previous[neighbor] = current_node
                heap.push((time_cost, neighbor))
    
    return result

def dijkstra_multimodal(graph: Graph, start: int, vehicles: List[str] = ["walk", "bike", "cart"]) -> DijkstraResult:
    """
    多模式交通的Dijkstra算法（支持混合交通）
    
    支持在不同地点切换交通工具，换乘成本为0
    
    返回：包含最优时间的DijkstraResult
    """
    result = DijkstraResult()
    
    # 初始化
    for node_id in graph.get_nodes():
        result.distances[node_id] = math.inf
        result.previous[node_id] = None
    
    result.distances[start] = 0
    
    # 使用优先队列，状态为 (time_cost, node_id)
    # 我们跟踪的是到达每个节点的最小时间，不关心具体的交通工具
    heap = MinHeap()
    heap.push((0, start))
    
    # 记录每个节点的最佳时间
    best_times: Dict[int, float] = {}
    best_times[start] = 0
    
    while heap:
        current_time, current_node = heap.pop()
        
        if current_node in result.visited:
            continue
        
        result.visited.add(current_node)
        result.distances[current_node] = current_time
        
        # 检查所有邻居，尝试所有可能的交通工具
        for edge in graph.get_neighbors(current_node):
            neighbor = edge.to
            
            # 尝试所有可能的交通工具
            best_time_to_neighbor = math.inf
            best_vehicle = None
            
            for vehicle in vehicles:
                # 换乘成本为0（在节点处免费切换交通工具）
                time_cost = current_time + edge.get_time_cost(vehicle)
                
                if time_cost < best_time_to_neighbor:
                    best_time_to_neighbor = time_cost
                    best_vehicle = vehicle
            
            if neighbor not in best_times or best_time_to_neighbor < best_times[neighbor]:
                best_times[neighbor] = best_time_to_neighbor
                result.distances[neighbor] = best_time_to_neighbor
                result.previous[neighbor] = current_node
                heap.push((best_time_to_neighbor, neighbor))
    
    return result

def find_shortest_path(
    graph: Graph,
    start: int,
    end: int,
    strategy: str = "distance",
    vehicle: str = "walk",
    vehicles: List[str] = ["walk", "bike", "cart"]
) -> Tuple[List[int], float]:
    """
    查找两点间的最短路径
    
    参数：
        graph: 图对象
        start: 起点ID
        end: 终点ID
        strategy: "distance" | "time" | "multimodal"
        vehicle: 单工具时的选择 "walk" | "bike" | "cart"
        vehicles: 多工具时的选择列表
    
    返回：(路径列表, 成本值)
    """
    if not graph.node_exists(start) or not graph.node_exists(end):
        return [], math.inf
    
    if strategy == "distance":
        result = dijkstra_distance(graph, start)
    elif strategy == "time":
        result = dijkstra_time(graph, start, vehicle)
    elif strategy == "multimodal":
        result = dijkstra_multimodal(graph, start, vehicles)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    
    path = result.get_path(end)
    cost = result.get_distance(end)
    
    return path, cost

def find_multiple_targets(
    graph: Graph,
    start: int,
    targets: List[int],
    strategy: str = "distance",
    vehicle: str = "walk"
) -> Dict[int, Tuple[List[int], float]]:
    """
    一次计算从起点到多个目标的最短路径
    
    返回：{target_id: (path, cost), ...}
    """
    if strategy == "distance":
        result = dijkstra_distance(graph, start)
    elif strategy == "time":
        result = dijkstra_time(graph, start, vehicle)
    else:
        result = dijkstra_multimodal(graph, start)
    
    paths = {}
    for target in targets:
        path = result.get_path(target)
        cost = result.get_distance(target)
        paths[target] = (path, cost)
    
    return paths
    """找到两点间的最短路径"""
    if strategy == "distance":
        result = dijkstra_distance(graph, start)
    elif strategy == "time":
        result = dijkstra_time(graph, start, vehicle)
    elif strategy == "multimodal":
        result = dijkstra_multimodal(graph, start, [vehicle])
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    
    path = result.get_path(end)
    distance = result.distances.get(end, math.inf)
    
    return path, distance

def find_nearby_nodes(graph: Graph, start: int, radius: float, strategy: str = "distance") -> List[Tuple[int, float]]:
    """找到指定半径内的所有节点"""
    if strategy == "distance":
        result = dijkstra_distance(graph, start)
    elif strategy == "time":
        result = dijkstra_time(graph, start)
    else:
        raise ValueError(f"Unknown strategy: {strategy}")
    
    nearby = []
    for node_id, distance in result.distances.items():
        if node_id != start and distance <= radius:
            nearby.append((node_id, distance))
    
    # 按距离排序
    nearby.sort(key=lambda x: x[1])
    return nearby
