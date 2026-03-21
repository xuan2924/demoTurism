from typing import List, Tuple, Dict, Set
from algorithms.dijkstra import find_shortest_path
from algorithms.graph import Graph
import math

def tsp_dp(
    graph: Graph,
    start: int,
    destinations: List[int],
    return_to_start: bool = False,
    strategy: str = "distance"
) -> Tuple[List[int], float]:
    """
    使用动态规划解决TSP问题（旅行商问题）
    
    解决多点游览的最优路线问题。对于小规模数据（<15个目标点），
    使用状压DP求最优解；对于大规模数据，使用贪心近似。
    
    参数：
        graph: 图结构
        start: 起始节点
        destinations: 必须访问的节点列表
        return_to_start: 是否需要返回起点
        strategy: "distance" 或 "time" 优化策略
    
    返回：
        (path, total_cost): 最优路径和总成本
    """
    if not destinations:
        return [start], 0.0
    
    # 如果只有一个目标，使用Dijkstra
    if len(destinations) == 1:
        path, cost = find_shortest_path(graph, start, destinations[0], strategy)
        if return_to_start and path:
            return_path, return_cost = find_shortest_path(graph, destinations[0], start, strategy)
            if return_path:
                path = path + return_path[1:]  # 避免重复计数起点
                cost += return_cost
        return path, cost
    
    # 对于小规模问题，使用状压DP
    if len(destinations) <= 12:
        return _tsp_dp_bitmask(graph, start, destinations, return_to_start, strategy)
    else:
        # 对于大规模问题，使用贪心近似
        return _tsp_greedy(graph, start, destinations, return_to_start, strategy)

def _tsp_dp_bitmask(
    graph: Graph,
    start: int,
    destinations: List[int],
    return_to_start: bool = False,
    strategy: str = "distance"
) -> Tuple[List[int], float]:
    """
    使用状压DP求解TSP的最优解
    
    动态规划状态：dp[mask][i] = 访问了mask中的所有节点，当前在节点i的最小成本
    时间复杂度：O(n^2 * 2^n)
    """
    n = len(destinations)
    INF = float('inf')
    
    # 预计算所有节点对之间的最短距离
    nodes = [start] + destinations
    node_to_idx = {node: i for i, node in enumerate(nodes)}
    
    distances = [[INF] * len(nodes) for _ in range(len(nodes))]
    
    for i, from_node in enumerate(nodes):
        for j, to_node in enumerate(nodes):
            if i == j:
                distances[i][j] = 0
            else:
                path, cost = find_shortest_path(graph, from_node, to_node, strategy)
                distances[i][j] = cost
    
    # dp[mask][i] = 访问了mask中的节点，当前在节点i的最小成本
    dp = [[INF] * len(nodes) for _ in range(1 << n)]
    parent = [[-1] * len(nodes) for _ in range(1 << n)]
    
    # 初始状态：从起点开始，先访问第一个目标
    dp[0][0] = 0
    
    # 填充DP表
    for mask in range(1 << n):
        for u in range(len(nodes)):
            if dp[mask][u] == INF:
                continue
            
            # 尝试访问未访问过的节点
            for v_idx in range(n):
                if mask & (1 << v_idx):
                    continue
                
                v = node_to_idx[destinations[v_idx]]
                new_mask = mask | (1 << v_idx)
                new_cost = dp[mask][u] + distances[u][v]
                
                if new_cost < dp[new_mask][v]:
                    dp[new_mask][v] = new_cost
                    parent[new_mask][v] = u
    
    # 找到最优解
    full_mask = (1 << n) - 1
    min_cost = INF
    last_node = -1
    
    for i in range(len(nodes)):
        if dp[full_mask][i] < min_cost:
            min_cost = dp[full_mask][i]
            last_node = i
    
    # 是否需要返回起点
    if return_to_start and last_node != 0:
        return_cost = distances[last_node][0]
        min_cost += return_cost
    
    # 重建路径
    path = _reconstruct_tsp_path(nodes, parent, full_mask if not return_to_start else full_mask, last_node)
    
    if return_to_start and last_node != 0:
        path.append(start)
    
    return path, min_cost

def _tsp_greedy(
    graph: Graph,
    start: int,
    destinations: List[int],
    return_to_start: bool = False,
    strategy: str = "distance"
) -> Tuple[List[int], float]:
    """
    使用贪心算法求TSP的近似解
    
    从当前位置，总是选择最近的未访问节点。时间复杂度O(n^2)。
    """
    unvisited = set(destinations)
    current = start
    total_cost = 0.0
    path = [current]
    
    while unvisited:
        # 找到最近的未访问节点
        nearest = None
        nearest_cost = float('inf')
        nearest_path = None
        
        for target in unvisited:
            target_path, cost = find_shortest_path(graph, current, target, strategy)
            if cost < nearest_cost:
                nearest = target
                nearest_cost = cost
                nearest_path = target_path
        
        if nearest is None:
            break
        
        # 添加到路径中（避免重复）
        if nearest_path:
            path.extend(nearest_path[1:])
        total_cost += nearest_cost
        current = nearest
        unvisited.remove(nearest)
    
    # 是否需要返回起点
    if return_to_start and current != start:
        return_path, return_cost = find_shortest_path(graph, current, start, strategy)
        if return_path:
            path.extend(return_path[1:])
            total_cost += return_cost
    
    return path, total_cost

def _reconstruct_tsp_path(
    nodes: List[int],
    parent: List[List[int]],
    final_mask: int,
    final_node: int
) -> List[int]:
    """
    从DP表重建TSP的最优路径
    """
    path = []
    current_mask = final_mask
    current_node = final_node
    
    while current_mask > 0 or current_node == 0:
        path.append(nodes[current_node])
        
        if current_mask == 0:
            break
        
        prev_node = parent[current_mask][current_node]
        if prev_node == -1:
            break
        
        # 找到上一个mask（移除最后访问的bit）
        for bit in range(len(nodes) - 1):
            if (current_mask & (1 << bit)) and nodes[bit + 1] == nodes[current_node]:
                current_mask ^= (1 << bit)
                break
        
        current_node = prev_node
    
    return path[::-1]

def find_optimal_tour(
    graph: Graph,
    locations: List[int],
    return_to_start: bool = True,
    strategy: str = "distance"
):
    """
    查找最优游览路线
    
    参数：
        graph: 图结构
        locations: 要访问的地点列表
        return_to_start: 是否需要返回起点
        strategy: 优化策略
    
    返回：
        (ordered_locations, total_cost)
    """
    if not locations:
        return [], 0.0
    
    start = locations[0]
    destinations = locations[1:]
    
    return tsp_dp(graph, start, destinations, return_to_start, strategy)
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
