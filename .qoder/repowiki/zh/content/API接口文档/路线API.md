# 路线API

<cite>
**本文档引用的文件**
- [backend/api/route.py](file://backend/api/route.py)
- [backend/services/route.py](file://backend/services/route.py)
- [backend/algorithms/dijkstra.py](file://backend/algorithms/dijkstra.py)
- [backend/algorithms/graph.py](file://backend/algorithms/graph.py)
- [backend/algorithms/tsp_dp.py](file://backend/algorithms/tsp_dp.py)
- [backend/schemas/dto.py](file://backend/schemas/dto.py)
- [backend/models/tables.py](file://backend/models/tables.py)
- [backend/core/graph_loader.py](file://backend/core/graph_loader.py)
- [backend/main.py](file://backend/main.py)
- [backend/test_route_api.py](file://backend/test_route_api.py)
- [frontend/src/api/route.js](file://frontend/src/api/route.js)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构概览](#架构概览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)

## 简介

个性化旅游系统的路线规划API提供了智能化的导航和路径规划功能。该系统基于Dijkstra算法和旅行商问题(TSP)动态规划，支持多种交通方式和优化策略，能够为用户提供从单点导航到多点游览的完整路线解决方案。

系统的核心特性包括：
- **最短路径计算**：支持基于距离和时间的Dijkstra算法
- **多点游览规划**：使用TSP动态规划解决最优游览路线
- **导航路线生成**：提供详细的路线段信息和时间估算
- **交通方式选择**：支持步行、骑行、手推车等多种交通方式
- **室内导航**：在同一建筑内的点位导航功能

## 项目结构

路线规划模块采用分层架构设计，主要包含以下层次：

```mermaid
graph TB
subgraph "API层"
A[route.py - 路由定义]
end
subgraph "服务层"
B[route.py - 业务逻辑]
end
subgraph "算法层"
C[dijkstra.py - Dijkstra算法]
D[tsp_dp.py - TSP动态规划]
E[graph.py - 图数据结构]
end
subgraph "模型层"
F[tables.py - 数据模型]
G[schemas/dto.py - 数据传输对象]
end
subgraph "基础设施"
H[graph_loader.py - 图加载器]
I[main.py - 应用入口]
end
A --> B
B --> C
B --> D
B --> E
C --> E
D --> E
B --> F
B --> G
H --> E
I --> A
I --> H
```

**图表来源**
- [backend/api/route.py:1-211](file://backend/api/route.py#L1-L211)
- [backend/services/route.py:1-354](file://backend/services/route.py#L1-L354)
- [backend/algorithms/dijkstra.py:1-253](file://backend/algorithms/dijkstra.py#L1-L253)
- [backend/algorithms/tsp_dp.py:1-235](file://backend/algorithms/tsp_dp.py#L1-L235)

**章节来源**
- [backend/api/route.py:1-211](file://backend/api/route.py#L1-L211)
- [backend/services/route.py:1-354](file://backend/services/route.py#L1-L354)
- [backend/main.py:101-115](file://backend/main.py#L101-L115)

## 核心组件

### API路由定义

路线API通过FastAPI框架提供RESTful接口，主要包含以下端点：

| 端点 | 方法 | 描述 | 请求参数 |
|------|------|------|----------|
| `/route/plan` | POST | 路线规划主接口 | RoutePlanRequest |
| `/route/shortest` | GET | 最短路径查询 | start, end, strategy, vehicle |
| `/route/nearby` | GET | 附近地点查询 | place_id, radius, limit |
| `/route/indoor/{building_id}` | GET | 室内导航 | start_id, end_id |

### 数据传输对象

系统使用Pydantic模型定义API请求和响应格式：

```mermaid
classDiagram
class RoutePlanRequest {
+int start_node
+int[] end_nodes
+string strategy
+string vehicle
+bool return_to_start
}
class RouteSegment {
+int from_node
+int to
+float distance
+float time
+string road_type
}
class RouteResponse {
+int[] path
+float total_distance
+float total_time
+RouteSegment[] segments
}
class APIResponse {
+int code
+string msg
+Any data
}
RoutePlanRequest --> RouteResponse : "返回"
RouteResponse --> RouteSegment : "包含"
APIResponse --> RouteResponse : "封装"
```

**图表来源**
- [backend/schemas/dto.py:173-197](file://backend/schemas/dto.py#L173-L197)

**章节来源**
- [backend/schemas/dto.py:173-197](file://backend/schemas/dto.py#L173-L197)
- [backend/api/route.py:20-60](file://backend/api/route.py#L20-L60)

## 架构概览

系统采用分层架构，各层职责清晰分离：

```mermaid
sequenceDiagram
participant Client as 客户端
participant API as API层
participant Service as 服务层
participant Algo as 算法层
participant DB as 数据库
Client->>API : POST /route/plan
API->>Service : plan_route()
Service->>Algo : find_shortest_path()/tsp_dp()
Algo->>DB : 查询图数据
DB-->>Algo : 返回节点/边信息
Algo-->>Service : 返回路径和成本
Service-->>API : 返回路由详情
API-->>Client : APIResponse格式
Note over Client,DB : 异步处理，支持并发请求
```

**图表来源**
- [backend/api/route.py:34-48](file://backend/api/route.py#L34-L48)
- [backend/services/route.py:14-68](file://backend/services/route.py#L14-L68)

### 图数据结构

系统使用邻接表实现图数据结构，支持加权有向图：

```mermaid
classDiagram
class Graph {
-Dict~int,Node~ _nodes
-Dict~int,Edge[]~ _adj
+add_node(Node) void
+add_edge(int,int,Edge) void
+add_bidirectional_edge(int,int,Edge) void
+get_neighbors(int) Edge[]
+get_nodes() Dict~int,Node~
+calculate_distance(int,int) float
}
class Node {
+int id
+string name
+float lat
+float lng
+string node_type
+string category
+int heat
+float rating
+string[] tags
}
class Edge {
+int to
+float distance
+float ideal_speed
+float congestion
+string road_type
+get_time_cost(string) float
}
Graph --> Node : "包含"
Graph --> Edge : "包含"
Edge --> Node : "指向"
```

**图表来源**
- [backend/algorithms/graph.py:41-122](file://backend/algorithms/graph.py#L41-L122)

**章节来源**
- [backend/algorithms/graph.py:41-122](file://backend/algorithms/graph.py#L41-L122)
- [backend/models/tables.py:40-73](file://backend/models/tables.py#L40-L73)

## 详细组件分析

### Dijkstra算法实现

Dijkstra算法是系统的核心路径查找算法，支持三种优化策略：

#### 基于距离的Dijkstra算法

```mermaid
flowchart TD
Start([开始]) --> Init["初始化距离数组<br/>设置起点距离为0"]
Init --> HeapInit["初始化优先队列<br/>插入(0, start)"]
HeapInit --> Loop{"队列是否为空？"}
Loop --> |否| Pop["弹出最小元素<br/>(current_dist, current_node)"]
Pop --> Visited{"是否已访问？"}
Visited --> |是| Loop
Visited --> |否| Relax["松弛操作<br/>更新邻居节点距离"]
Relax --> Push["将邻居节点加入队列"]
Push --> Loop
Loop --> |是| End([结束])
```

**图表来源**
- [backend/algorithms/dijkstra.py:31-69](file://backend/algorithms/dijkstra.py#L31-L69)

#### 基于时间的Dijkstra算法

该算法考虑交通拥堵和不同交通工具的速度特征：

| 交通工具 | 速度倍数 | 适用场景 |
|----------|----------|----------|
| walk | 1.0 | 步行 |
| bike | 3.0 | 自行车 |
| cart | 2.0 | 手推车 |

时间成本计算公式：`time = distance / (ideal_speed × speed_multiplier × congestion)`

**章节来源**
- [backend/algorithms/dijkstra.py:71-110](file://backend/algorithms/dijkstra.py#L71-L110)
- [backend/algorithms/graph.py:13-22](file://backend/algorithms/graph.py#L13-L22)

### TSP动态规划算法

对于多点游览场景，系统使用动态规划解决旅行商问题：

#### 状压DP实现

```mermaid
flowchart TD
Start([输入: 起点, 目标集合]) --> Precompute["预计算所有节点对最短距离"]
Precompute --> DPInit["初始化DP表<br/>dp[0][start] = 0"]
DPInit --> MaskLoop["遍历所有子集(mask)"]
MaskLoop --> NodeLoop["遍历当前状态节点(u)"]
NodeLoop --> Unvisited["寻找未访问节点(v)"]
Unvisited --> Update["更新DP状态<br/>dp[new_mask][v] = min(dp[mask][u] + dist[u][v])"]
Update --> NextMask["mask++"]
NextMask --> NodeLoop
NodeLoop --> NextMask
NextMask --> MaskLoop
MaskLoop --> Reconstruct["重建最优路径"]
Reconstruct --> End([输出: 最优路径和总成本])
```

**图表来源**
- [backend/algorithms/tsp_dp.py:49-126](file://backend/algorithms/tsp_dp.py#L49-L126)

#### 性能优化策略

- **小规模问题**：使用状压DP求最优解，时间复杂度O(n²2ⁿ)
- **大规模问题**：使用贪心算法近似求解，时间复杂度O(n³)
- **预计算优化**：预先计算节点对间的最短距离

**章节来源**
- [backend/algorithms/tsp_dp.py:6-48](file://backend/algorithms/tsp_dp.py#L6-L48)
- [backend/algorithms/tsp_dp.py:128-175](file://backend/algorithms/tsp_dp.py#L128-L175)

### 路线规划服务

服务层负责协调算法执行和数据处理：

```mermaid
sequenceDiagram
participant Service as 路线服务
participant Graph as 图实例
participant DB as 数据库
participant Algo as 算法模块
Service->>Graph : 获取全局图
Service->>Algo : 根据策略调用算法
Algo->>DB : 查询节点/边信息
DB-->>Algo : 返回数据
Algo-->>Service : 返回路径和成本
Service->>DB : 构建路由段详情
DB-->>Service : 返回地点信息
Service-->>Service : 计算总距离和时间
Service-->>Client : 返回完整路由信息
```

**图表来源**
- [backend/services/route.py:14-68](file://backend/services/route.py#L14-L68)
- [backend/services/route.py:154-211](file://backend/services/route.py#L154-L211)

**章节来源**
- [backend/services/route.py:14-152](file://backend/services/route.py#L14-L152)
- [backend/services/route.py:233-354](file://backend/services/route.py#L233-L354)

## 依赖关系分析

系统各模块间的依赖关系如下：

```mermaid
graph TB
subgraph "外部依赖"
A[FastAPI]
B[SQLAlchemy]
C[NumPy]
end
subgraph "核心模块"
D[API层]
E[服务层]
F[算法层]
G[模型层]
H[基础设施]
end
subgraph "算法依赖"
I[Dijkstra算法]
J[TSP动态规划]
K[图数据结构]
L[最小堆]
end
A --> D
B --> G
C --> F
D --> E
E --> F
F --> K
F --> L
G --> H
H --> K
I --> K
I --> L
J --> I
J --> K
```

**图表来源**
- [backend/main.py:101-115](file://backend/main.py#L101-L115)
- [backend/api/route.py:5-13](file://backend/api/route.py#L5-L13)

### 错误处理机制

系统实现了多层次的错误处理：

```mermaid
flowchart TD
Request[API请求] --> Validation{参数验证}
Validation --> |失败| ParamError[参数错误]
Validation --> |成功| Process[业务处理]
Process --> GraphCheck{图数据检查}
GraphCheck --> |未初始化| GraphError[图数据未初始化]
GraphCheck --> |正常| Algorithm[算法执行]
Algorithm --> Success{执行成功？}
Success --> |是| Response[返回成功响应]
Success --> |否| AlgorithmError[算法执行失败]
ParamError --> ErrorHandler[统一错误处理]
GraphError --> ErrorHandler
AlgorithmError --> ErrorHandler
ErrorHandler --> Client[客户端错误响应]
```

**图表来源**
- [backend/api/route.py:50-60](file://backend/api/route.py#L50-L60)
- [backend/api/route.py:134-138](file://backend/api/route.py#L134-L138)

**章节来源**
- [backend/api/route.py:50-60](file://backend/api/route.py#L50-L60)
- [backend/api/route.py:134-178](file://backend/api/route.py#L134-L178)

## 性能考虑

### 算法复杂度分析

| 算法 | 时间复杂度 | 空间复杂度 | 适用场景 |
|------|------------|------------|----------|
| Dijkstra(距离) | O((V+E)log V) | O(V+E) | 单源最短路径 |
| Dijkstra(时间) | O((V+E)log V) | O(V+E) | 考虑交通状况 |
| TSP(状压DP) | O(n²2ⁿ) | O(n2ⁿ) | 小规模多点优化 |
| TSP(贪心) | O(n³) | O(1) | 大规模多点近似 |

### 实时性优化

- **图数据缓存**：启动时将图数据加载到内存，避免重复查询
- **预计算距离**：TSP场景下预计算节点对间距离
- **异步处理**：支持并发请求处理
- **连接池管理**：数据库连接复用

### 数据精度控制

- **坐标精度**：经纬度存储为浮点数，精度满足导航需求
- **距离计算**：使用欧几里得距离近似，简化计算
- **时间估算**：考虑理想速度、拥堵系数和交通工具倍数

## 故障排除指南

### 常见错误及解决方案

| 错误类型 | 错误码 | 可能原因 | 解决方案 |
|----------|--------|----------|----------|
| 图数据未初始化 | 503 | 系统启动时图加载失败 | 检查数据库连接和数据完整性 |
| 节点不存在 | 404 | 起点或终点ID无效 | 验证节点ID的有效性 |
| 路径不可达 | 422 | 起点和终点不连通 | 检查图的连通性和边权重 |
| 参数错误 | 400 | 请求参数格式不正确 | 检查请求参数的类型和范围 |
| 服务器错误 | 500 | 算法执行异常 | 查看服务器日志获取详细信息 |

### 调试建议

1. **启用详细日志**：检查算法执行过程和中间结果
2. **验证数据完整性**：确保图数据的完整性和一致性
3. **测试边界条件**：验证极端情况下的系统行为
4. **监控资源使用**：关注内存和CPU使用情况

**章节来源**
- [backend/api/route.py:134-178](file://backend/api/route.py#L134-L178)
- [backend/main.py:75-99](file://backend/main.py#L75-L99)

## 结论

个性化旅游系统的路线规划API提供了完整的智能导航解决方案。通过精心设计的分层架构和高效的算法实现，系统能够在保证准确性的同时提供良好的性能表现。

### 主要优势

- **算法先进性**：基于成熟的Dijkstra和TSP算法，确保路径质量
- **扩展性强**：模块化设计便于功能扩展和维护
- **性能优化**：多级缓存和预计算提升响应速度
- **错误处理完善**：全面的异常处理和错误恢复机制

### 发展方向

- **实时交通数据集成**：接入实时路况数据提升时间估算准确性
- **多模态导航**：支持公共交通、共享单车等更多交通方式
- **个性化推荐**：结合用户偏好提供定制化路线建议
- **移动端优化**：针对移动设备优化用户体验和性能

该API为开发者提供了实现高效智能路线规划功能的完整基础，能够满足个性化旅游系统的各种导航需求。