from sqlalchemy.orm import Session
from models.tables import Place, Edge
from algorithms.graph import Graph, Node, Edge as GraphEdge
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

# 全局图实例
_global_graph: Optional[Graph] = None

class GraphLoader:
    """图数据加载器，从数据库加载图结构到内存"""
    
    def __init__(self, db: Session):
        self.db = db
        self.graph = Graph()
    
    def load_graph(self) -> Graph:
        """从数据库加载完整的图结构"""
        self._load_nodes()
        self._load_edges()
        return self.graph
    
    def _load_nodes(self):
        """加载所有节点"""
        places = self.db.query(Place).all()
        
        for place in places:
            node = Node(
                id=place.id,
                name=place.name,
                lat=place.lat,
                lng=place.lng,
                node_type=place.type,
                category=place.category,
                heat=place.heat,
                rating=place.rating,
                tags=place.tags or []
            )
            self.graph.add_node(node)
    
    def _load_edges(self):
        """加载所有边"""
        edges = self.db.query(Edge).all()
        
        for edge in edges:
            graph_edge = GraphEdge(
                to=edge.to_id,
                distance=edge.distance,
                ideal_speed=edge.ideal_speed,
                congestion=edge.congestion,
                road_type=edge.road_type
            )
            # 注意：由于数据库中已经存储了双向边，这里不需要再次调用add_bidirectional_edge
            self.graph.add_edge(edge.from_id, edge.to_id, graph_edge)

def initialize_graph(db: Session) -> Graph:
    """
    初始化全局图实例
    
    在应用启动时调用，将图从数据库加载到内存
    """
    global _global_graph
    
    try:
        loader = GraphLoader(db)
        _global_graph = loader.load_graph()
        logger.info(f"图数据加载完成：{_global_graph.get_node_count()} 个节点，"
                   f"{_global_graph.get_edge_count()} 条边")
        return _global_graph
    except Exception as e:
        logger.error(f"图数据加载失败: {e}")
        raise

def get_global_graph() -> Optional[Graph]:
    """
    获取全局图实例
    
    返回：
        全局图实例，如果未初始化则返回None
    """
    return _global_graph

def reload_graph(db: Session) -> Graph:
    """
    重新加载图数据（在数据库更新后调用）
    """
    global _global_graph
    
    try:
        loader = GraphLoader(db)
        _global_graph = loader.load_graph()
        logger.info("图数据已重新加载")
        return _global_graph
    except Exception as e:
        logger.error(f"图数据重新加载失败: {e}")
        raise
    
    def reload_graph(self) -> Graph:
        """重新加载图结构"""
        self.graph = Graph()
        return self.load_graph()
    
    def get_graph(self) -> Graph:
        """获取当前图结构"""
        return self.graph
    
    def update_node_heat(self, node_id: int, heat_increment: int = 1):
        """更新节点热度并同步到数据库"""
        node = self.graph.get_node(node_id)
        if node:
            node.heat += heat_increment
            
            # 同步到数据库
            place = self.db.query(Place).filter(Place.id == node_id).first()
            if place:
                place.heat = node.heat
                self.db.commit()
    
    def update_edge_congestion(self, from_id: int, to_id: int, congestion: float):
        """更新边的拥挤度并同步到数据库"""
        # 更新图中的边
        for edge in self.graph.get_neighbors(from_id):
            if edge.to == to_id:
                edge.congestion = congestion
        
        for edge in self.graph.get_neighbors(to_id):
            if edge.to == from_id:
                edge.congestion = congestion
        
        # 同步到数据库
        db_edge = self.db.query(Edge).filter(
            ((Edge.from_id == from_id) & (Edge.to_id == to_id)) |
            ((Edge.from_id == to_id) & (Edge.to_id == from_id))
        ).first()
        
        if db_edge:
            db_edge.congestion = congestion
            self.db.commit()

# 全局图实例
_graph_instance: Graph = None
_graph_loader: GraphLoader = None

def initialize_graph(db: Session) -> Graph:
    """初始化全局图实例"""
    global _graph_instance, _graph_loader
    _graph_loader = GraphLoader(db)
    _graph_instance = _graph_loader.load_graph()
    return _graph_instance

def get_graph() -> Graph:
    """获取全局图实例"""
    global _graph_instance
    if _graph_instance is None:
        raise RuntimeError("Graph not initialized. Call initialize_graph first.")
    return _graph_instance

def get_graph_loader() -> GraphLoader:
    """获取图加载器实例"""
    global _graph_loader
    if _graph_loader is None:
        raise RuntimeError("Graph loader not initialized. Call initialize_graph first.")
    return _graph_loader
