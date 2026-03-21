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

def dijkstra_distance(graph: Graph, start: int) -> DijkstraResult:
    """基于距离的Dijkstra算法（最短距离）"""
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
    """基于时间的Dijkstra算法（最短时间）"""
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
    """多模式交通的Dijkstra算法"""
    result = DijkstraResult()
    
    # 初始化
    for node_id in graph.get_nodes():
        result.distances[node_id] = math.inf
        result.previous[node_id] = None
    
    result.distances[start] = 0
    
    # 使用优先队列，状态为 (time_cost, node_id, vehicle)
    heap = MinHeap()
    heap.push((0, start, "walk"))  # 默认从步行开始
    
    # 记录每个节点每种交通工具的最优时间
    best_times: Dict[Tuple[int, str], float] = {}
    best_times[(start, "walk")] = 0
    
    while heap:
        current_time, current_node, current_vehicle = heap.pop()
        
        if current_node in result.visited:
            continue
        
        # 更新全局最优结果
        if current_time < result.distances[current_node]:
            result.distances[current_node] = current_time
            # 这里简化处理，不记录具体的交通工具转换
        
        # 检查所有邻居
        for edge in graph.get_neighbors(current_node):
            neighbor = edge.to
            
            # 尝试所有可能的交通工具
            for vehicle in vehicles:
                # 换乘成本（这里简化为0，实际可以设置换乘时间）
                transfer_cost = 0
                
                # 计算到达邻居的时间
                time_cost = current_time + transfer_cost + edge.get_time_cost(vehicle)
                
                state = (neighbor, vehicle)
                if state not in best_times or time_cost < best_times[state]:
                    best_times[state] = time_cost
                    heap.push((time_cost, neighbor, vehicle))
    
    # 重新构建路径（简化版本）
    # 实际应用中需要更复杂的状态追踪
    result.visited = set(node_id for (node_id, _) in best_times.keys())
    
    return result

def find_shortest_path(graph: Graph, start: int, end: int, strategy: str = "distance", vehicle: str = "walk") -> Tuple[List[int], float]:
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
