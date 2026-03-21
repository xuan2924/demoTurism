from typing import List, Tuple, Dict
from algorithms.dijkstra import find_shortest_path
from algorithms.graph import Graph
import math

def tsp_dp(graph: Graph, start: int, destinations: List[int], return_to_start: bool = False) -> Tuple[List[int], float]:
    """
    使用动态规划解决TSP问题（旅行商问题）
    返回最优路径和总距离
    
    Args:
        graph: 图结构
        start: 起始节点
        destinations: 必须访问的节点列表
        return_to_start: 是否需要返回起点
    
    Returns:
        (path, total_distance): 最优路径和总距离
    """
    if not destinations:
        return [start], 0.0
    
    # 预计算所有节点对之间的最短距离
    all_nodes = [start] + destinations
    n = len(all_nodes)
    node_to_idx = {node: i for i, node in enumerate(all_nodes)}
    
    # 距离矩阵
    dist_matrix = [[0.0] * n for _ in range(n)]
    
    for i in range(n):
        for j in range(n):
            if i != j:
                path, distance = find_shortest_path(graph, all_nodes[i], all_nodes[j], "distance")
                dist_matrix[i][j] = distance
    
    # DP状态: dp[mask][i] = 访问mask中的节点，最后到达节点i的最短距离
    # mask是位掩码，表示访问过的节点集合
    dp = {}
    parent = {}  # 用于路径重建
    
    # 初始化：从起点到各个目的地
    for i in range(1, n):  # 跳过起点（索引0）
        mask = 1 << i
        dp[(mask, i)] = dist_matrix[0][i]
        parent[(mask, i)] = 0
    
    # DP状态转移
    for mask in range(1 << n):
        for i in range(n):
            if i == 0 or not (mask & (1 << i)):
                continue  # 跳过起点或未访问的节点
            
            if (mask, i) not in dp:
                continue
            
            current_dist = dp[(mask, i)]
            
            # 尝试从节点i访问未访问的节点j
            for j in range(1, n):
                if mask & (1 << j):
                    continue  # 节点j已访问
                
                new_mask = mask | (1 << j)
                new_dist = current_dist + dist_matrix[i][j]
                
                if (new_mask, j) not in dp or new_dist < dp[(new_mask, j)]:
                    dp[(new_mask, j)] = new_dist
                    parent[(new_mask, j)] = i
    
    # 找到最优解
    full_mask = (1 << n) - 1  # 所有节点都访问过
    if not return_to_start:
        # 不需要返回起点，找到访问所有目的地的最优终点
        min_dist = math.inf
        end_node = -1
        
        for i in range(1, n):
            if (full_mask, i) in dp and dp[(full_mask, i)] < min_dist:
                min_dist = dp[(full_mask, i)]
                end_node = i
    else:
        # 需要返回起点，计算完整的回路
        min_dist = math.inf
        end_node = -1
        
        for i in range(1, n):
            if (full_mask, i) in dp:
                total_dist = dp[(full_mask, i)] + dist_matrix[i][0]  # 返回起点
                if total_dist < min_dist:
                    min_dist = total_dist
                    end_node = i
    
    if end_node == -1:
        return [start], math.inf  # 无解
    
    # 重建路径
    path_indices = []
    current_mask = full_mask
    current_node = end_node
    
    # 回溯路径
    while current_node != 0:
        path_indices.append(current_node)
        prev_node = parent.get((current_mask, current_node), 0)
        current_mask = current_mask ^ (1 << current_node)
        current_node = prev_node
    
    path_indices.append(0)  # 添加起点
    path_indices.reverse()  # 反转得到正确顺序
    
    if return_to_start:
        path_indices.append(0)  # 返回起点
    
    # 转换为实际节点ID
    path = [all_nodes[i] for i in path_indices]
    
    return path, min_dist

def solve_tsp_with_constraints(graph: Graph, start: int, destinations: List[int], 
                             max_distance: float = None, return_to_start: bool = False) -> Tuple[List[int], float, bool]:
    """
    带约束条件的TSP求解
    
    Args:
        graph: 图结构
        start: 起始节点
        destinations: 必须访问的节点列表
        max_distance: 最大允许距离限制
        return_to_start: 是否需要返回起点
    
    Returns:
        (path, total_distance, feasible): 路径、总距离、是否满足约束
    """
    path, distance = tsp_dp(graph, start, destinations, return_to_start)
    
    feasible = True
    if max_distance is not None and distance > max_distance:
        feasible = False
    
    return path, distance, feasible

def greedy_tsp(graph: Graph, start: int, destinations: List[int], return_to_start: bool = False) -> Tuple[List[int], float]:
    """
    贪心算法求解TSP（近似解，速度快）
    """
    if not destinations:
        return [start], 0.0
    
    path = [start]
    remaining = destinations.copy()
    current = start
    total_distance = 0.0
    
    while remaining:
        # 找到距离当前节点最近的未访问节点
        nearest_node = None
        nearest_distance = math.inf
        
        for node in remaining:
            _, distance = find_shortest_path(graph, current, node, "distance")
            if distance < nearest_distance:
                nearest_distance = distance
                nearest_node = node
        
        if nearest_node is None:
            break
        
        # 添加到路径
        path.append(nearest_node)
        total_distance += nearest_distance
        remaining.remove(nearest_node)
        current = nearest_node
    
    # 如果需要返回起点
    if return_to_start:
        _, return_distance = find_shortest_path(graph, current, start, "distance")
        path.append(start)
        total_distance += return_distance
    
    return path, total_distance
