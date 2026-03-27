#!/usr/bin/env python3
"""
手动初始化图数据的脚本
"""

from models.database import SessionLocal
from core.graph_loader import initialize_graph
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """初始化图数据"""
    db = SessionLocal()
    
    try:
        logger.info("开始初始化图数据...")
        graph = initialize_graph(db)
        
        if graph:
            logger.info(f"图数据初始化成功！")
            logger.info(f"节点数量: {graph.get_node_count()}")
            logger.info(f"边数量: {graph.get_edge_count()}")
            
            # 测试图的基本功能
            logger.info("测试图的基本功能...")
            test_nodes = [1, 2, 3] if graph.node_exists(1) else list(graph.get_nodes().keys())[:3]
            
            if len(test_nodes) >= 2:
                from algorithms.dijkstra import find_shortest_path
                path, cost = find_shortest_path(graph, test_nodes[0], test_nodes[1])
                if path:
                    logger.info(f"路径测试成功: {test_nodes[0]} -> {test_nodes[1]}")
                    logger.info(f"路径: {path}")
                    logger.info(f"成本: {cost}")
                else:
                    logger.warning(f"路径测试失败: {test_nodes[0]} -> {test_nodes[1]} 不可达")
            
        else:
            logger.error("图数据初始化失败")
            
    except Exception as e:
        logger.error(f"初始化过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()

if __name__ == "__main__":
    main()
