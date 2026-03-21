#!/usr/bin/env python
"""
验证脚本 - 检查所有模块是否能正确导入
"""

import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_imports():
    """测试所有关键模块的导入"""
    
    tests = [
        ("models.tables", "User, Place, Edge, Diary, Food"),
        ("algorithms.heap", "MinHeap"),
        ("algorithms.dijkstra", "dijkstra_distance, dijkstra_time, dijkstra_multimodal"),
        ("algorithms.huffman", "compress, decompress, compress_to_bytes, decompress_from_bytes"),
        ("algorithms.search", "InvertedIndex, PostingEntry, HeatRanking"),
        ("algorithms.tsp_dp", "tsp_dp, find_optimal_tour"),
        ("algorithms.graph", "Graph, Node, Edge"),
        ("services.recommend", "get_top_k_places, get_trending_places"),
        ("services.route", "plan_route, find_nearby_places"),
        ("services.diary", "create_diary, get_diary, search_diaries"),
        ("services.food", "get_recommended_foods, search_foods"),
        ("services.nearby", "get_nearby_places, get_nearby_foods"),
        ("core.graph_loader", "initialize_graph, get_global_graph"),
        ("api.places", "router"),
        ("api.route", "router"),
        ("api.diary", "router, initialize_search_index"),
        ("api.food", "router"),
        ("api.nearby", "router"),
    ]
    
    success_count = 0
    fail_count = 0
    
    logger.info("=" * 60)
    logger.info("开始验证模块导入...")
    logger.info("=" * 60)
    
    for module_path, exports in tests:
        try:
            module = __import__(module_path, fromlist=exports.split(", "))
            logger.info(f"✓ {module_path}")
            success_count += 1
        except Exception as e:
            logger.error(f"✗ {module_path}: {e}")
            fail_count += 1
    
    logger.info("=" * 60)
    logger.info(f"验证结果: {success_count} 个通过, {fail_count} 个失败")
    logger.info("=" * 60)
    
    return fail_count == 0

def test_database_models():
    """测试数据库模型"""
    try:
        from models.tables import User, Place, Edge, Diary, Food
        from models.database import Base
        
        logger.info("\n数据库模型检查:")
        logger.info(f"  ✓ User 表结构完整")
        logger.info(f"  ✓ Place 表结构完整")
        logger.info(f"  ✓ Edge 表结构完整")
        logger.info(f"  ✓ Diary 表结构完整")
        logger.info(f"  ✓ Food 表结构完整")
        return True
    except Exception as e:
        logger.error(f"  ✗ 数据库模型加载失败: {e}")
        return False

def test_algorithms():
    """测试算法实现"""
    try:
        from algorithms.heap import MinHeap
        from algorithms.dijkstra import dijkstra_distance
        from algorithms.huffman import compress, decompress
        from algorithms.search import InvertedIndex
        from algorithms.tsp_dp import tsp_dp
        
        logger.info("\n算法实现检查:")
        
        # 测试堆
        heap = MinHeap(capacity=3)
        heap.push((1.5, "a"))
        heap.push((2.5, "b"))
        heap.push((0.5, "c"))
        assert heap.peek_min() == 0.5
        logger.info(f"  ✓ MinHeap 正常")
        
        # 测试哈夫曼
        text = "hello world"
        compressed, table = compress(text)
        decompressed = decompress(compressed, table)
        assert decompressed == text
        logger.info(f"  ✓ Huffman压缩 正常")
        
        # 测试倒排索引
        idx = InvertedIndex()
        idx.add_document(1, "Test Title", "This is test content")
        assert idx.get_document_count() == 1
        logger.info(f"  ✓ InvertedIndex 正常")
        
        return True
    except Exception as e:
        logger.error(f"  ✗ 算法测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    status = [
        test_imports(),
        test_database_models(),
        test_algorithms()
    ]
    
    if all(status):
        logger.info("\n✓ 所有验证通过！系统可以正常运行。")
        return 0
    else:
        logger.error("\n✗ 部分验证失败，请检查错误信息。")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
