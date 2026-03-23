from sqlalchemy.orm import Session
from models.tables import Place, Edge
from algorithms.graph import Graph, Node, Edge as GraphEdge
from typing import Optional
import logging

logger = logging.getLogger(__name__)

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

def get_graph() -> Graph:
    if _global_graph is None:
        raise RuntimeError("Graph not initialized. Call initialize_graph first.")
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
