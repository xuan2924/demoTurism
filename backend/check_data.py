from models.database import SessionLocal
from models.tables import Place, Edge
from core.graph_loader import get_global_graph

# 检查数据库数据
db = SessionLocal()
place_count = db.query(Place).count()
edge_count = db.query(Edge).count()
print(f'数据库: {place_count} 个地点, {edge_count} 条边')

# 检查图数据
try:
    graph = get_global_graph()
    if graph:
        print(f'内存图: {graph.get_node_count()} 个节点, {graph.get_edge_count()} 条边')
    else:
        print('内存图未初始化')
except Exception as e:
    print(f'图数据获取失败: {e}')

db.close()
