from typing import Dict, List, Optional, NamedTuple
from dataclasses import dataclass

@dataclass
class Edge:
    """边数据结构"""
    to: int              # 目标节点ID
    distance: float      # 物理距离（米）
    ideal_speed: float   # 道路设计速度（m/s）
    congestion: float    # 拥挤度 ∈ (0, 1]
    road_type: str       # "walk" | "bike" | "cart"
    
    def get_time_cost(self, vehicle: str = "walk") -> float:
        """计算时间成本"""
        speed_multiplier = {
            "walk": 1.0,
            "bike": 3.0,
            "cart": 2.0
        }.get(vehicle, 1.0)
        
        actual_speed = self.ideal_speed * speed_multiplier * self.congestion
        return self.distance / actual_speed if actual_speed > 0 else float('inf')

@dataclass
class Node:
    """节点数据结构"""
    id: int
    name: str
    lat: float
    lng: float
    node_type: str  # 'scenic', 'building', 'facility', 'junction'
    category: str
    heat: int = 0
    rating: float = 0.0
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []

class Graph:
    """图数据结构，使用邻接表存储"""
    
    def __init__(self):
        self._nodes: Dict[int, Node] = {}
        self._adj: Dict[int, List[Edge]] = {}
    
    def add_node(self, node: Node) -> None:
        """添加节点"""
        self._nodes[node.id] = node
        if node.id not in self._adj:
            self._adj[node.id] = []
    
    def add_edge(self, from_id: int, to_id: int, edge: Edge) -> None:
        """添加边（单向）"""
        if from_id not in self._adj:
            self._adj[from_id] = []
        self._adj[from_id].append(edge)
    
    def add_bidirectional_edge(self, from_id: int, to_id: int, edge: Edge) -> None:
        """添加双向边"""
        # 正向边
        self.add_edge(from_id, to_id, edge)
        # 反向边
        reverse_edge = Edge(
            to=from_id,
            distance=edge.distance,
            ideal_speed=edge.ideal_speed,
            congestion=edge.congestion,
            road_type=edge.road_type
        )
        self.add_edge(to_id, from_id, reverse_edge)
    
    def get_node(self, node_id: int) -> Optional[Node]:
        """获取节点"""
        return self._nodes.get(node_id)
    
    def get_neighbors(self, node_id: int) -> List[Edge]:
        """获取节点的邻居边"""
        return self._adj.get(node_id, [])
    
    def get_nodes(self) -> Dict[int, Node]:
        """获取所有节点"""
        return self._nodes
    
    def get_all_edges(self) -> Dict[int, List[Edge]]:
        """获取所有边"""
        return self._adj
    
    def node_exists(self, node_id: int) -> bool:
        """检查节点是否存在"""
        return node_id in self._nodes
    
    def get_node_count(self) -> int:
        """获取节点数量"""
        return len(self._nodes)
    
    def get_edge_count(self) -> int:
        """获取边数量（单向）"""
        return sum(len(edges) for edges in self._adj.values())
    
    def get_nodes_by_type(self, node_type: str) -> List[Node]:
        """根据类型获取节点"""
        return [node for node in self._nodes.values() if node.node_type == node_type]
    
    def get_nodes_by_category(self, category: str) -> List[Node]:
        """根据分类获取节点"""
        return [node for node in self._nodes.values() if node.category == category]
    
    def calculate_distance(self, node1_id: int, node2_id: int) -> float:
        """计算两节点间的直线距离（使用欧几里得距离）"""
        node1 = self.get_node(node1_id)
        node2 = self.get_node(node2_id)
        
        if not node1 or not node2:
            return float('inf')
        
        # 简化的距离计算，实际应用中应该使用Haversine公式
        lat_diff = node1.lat - node2.lat
        lng_diff = node1.lng - node2.lng
        return (lat_diff ** 2 + lng_diff ** 2) ** 0.5 * 111000  # 大约转换为米
