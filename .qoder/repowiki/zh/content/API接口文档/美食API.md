# 美食API

<cite>
**本文引用的文件**
- [backend/api/food.py](file://backend/api/food.py)
- [backend/services/food.py](file://backend/services/food.py)
- [backend/models/tables.py](file://backend/models/tables.py)
- [backend/schemas/dto.py](file://backend/schemas/dto.py)
- [backend/algorithms/heap.py](file://backend/algorithms/heap.py)
- [backend/main.py](file://backend/main.py)
- [backend/core/config.py](file://backend/core/config.py)
- [frontend/src/api/food.js](file://frontend/src/api/food.js)
- [backend/README.md](file://backend/README.md)
- [backend/IMPLEMENTATION_GUIDE.md](file://backend/IMPLEMENTATION_GUIDE.md)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件为“个性化旅游系统”的美食推荐API提供完整的接口文档，覆盖美食信息查询、推荐算法、评分管理、分类筛选等功能。文档详细说明基于位置和偏好的美食推荐机制、评分计算、Top-K相似度匹配等核心算法，并给出请求与响应示例、参数说明、数据验证规则、推荐准确性、性能优化策略与缓存机制建议，帮助开发者快速实现精准的美食推荐与管理功能。

## 项目结构
后端采用FastAPI + SQLAlchemy + MySQL架构，美食模块位于backend/api/food.py与backend/services/food.py，数据模型定义在backend/models/tables.py，请求/响应模式在backend/schemas/dto.py，推荐算法使用自研小顶堆实现Top-K推荐。

```mermaid
graph TB
subgraph "后端"
A["main.py<br/>应用入口"]
B["api/food.py<br/>美食路由"]
C["services/food.py<br/>业务逻辑"]
D["models/tables.py<br/>数据模型"]
E["schemas/dto.py<br/>请求/响应模式"]
F["algorithms/heap.py<br/>Top-K堆"]
end
subgraph "前端"
G["frontend/src/api/food.js<br/>前端调用封装"]
end
A --> B
B --> C
C --> D
C --> F
B --> E
G --> A
```

图表来源
- [backend/main.py:101-114](file://backend/main.py#L101-L114)
- [backend/api/food.py:18](file://backend/api/food.py#L18)
- [backend/services/food.py:1-142](file://backend/services/food.py#L1-L142)
- [backend/models/tables.py:97-113](file://backend/models/tables.py#L97-L113)
- [backend/schemas/dto.py:141-171](file://backend/schemas/dto.py#L141-L171)
- [backend/algorithms/heap.py:3-123](file://backend/algorithms/heap.py#L3-L123)
- [frontend/src/api/food.js:1-69](file://frontend/src/api/food.js#L1-L69)

章节来源
- [backend/README.md:132-137](file://backend/README.md#L132-L137)
- [backend/IMPLEMENTATION_GUIDE.md:63-82](file://backend/IMPLEMENTATION_GUIDE.md#L63-L82)

## 核心组件
- 路由层：在backend/api/food.py中定义美食相关接口，包括列表查询、关键词搜索、推荐、热门、分类、价格区间、详情、评分、增删改等。
- 服务层：在backend/services/food.py中实现搜索、推荐、热门、评分、分类与价格区间查询等业务逻辑。
- 模型层：在backend/models/tables.py中定义Food、ScenicArea等模型及外键关系。
- 模式层：在backend/schemas/dto.py中定义FoodCreate、FoodUpdate、FoodResponse、APIResponse等模式。
- 算法层：在backend/algorithms/heap.py中实现MinHeap，支撑Top-K推荐。
- 前端封装：在frontend/src/api/food.js中封装HTTP调用，便于前端调用。

章节来源
- [backend/api/food.py:21-193](file://backend/api/food.py#L21-L193)
- [backend/services/food.py:14-142](file://backend/services/food.py#L14-L142)
- [backend/models/tables.py:97-113](file://backend/models/tables.py#L97-L113)
- [backend/schemas/dto.py:141-171](file://backend/schemas/dto.py#L141-L171)
- [backend/algorithms/heap.py:3-123](file://backend/algorithms/heap.py#L3-L123)
- [frontend/src/api/food.js:3-68](file://frontend/src/api/food.js#L3-L68)

## 架构总览
美食API遵循“路由-服务-模型-算法”分层架构，请求经路由进入，调用服务层进行业务处理，服务层通过SQLAlchemy ORM访问数据库，推荐算法使用自研堆结构实现Top-K，最终统一以APIResponse封装返回。

```mermaid
sequenceDiagram
participant Client as "客户端"
participant Router as "API路由<br/>backend/api/food.py"
participant Service as "服务层<br/>backend/services/food.py"
participant DB as "数据库<br/>SQLAlchemy ORM"
participant Heap as "Top-K堆<br/>algorithms/heap.py"
Client->>Router : GET /api/v1/food/recommend
Router->>Service : get_recommended_foods(scenic_ids,k,cuisine_filter)
Service->>DB : 查询美食(按景区/菜系过滤)
Service->>Heap : 维护Top-K堆(评分)
Heap-->>Service : 返回Top-K结果
Service->>DB : 查询景区信息(补充scenic)
Service-->>Router : 返回美食列表(含评分/景区)
Router-->>Client : APIResponse(data=[])
```

图表来源
- [backend/api/food.py:46-57](file://backend/api/food.py#L46-L57)
- [backend/services/food.py:48-73](file://backend/services/food.py#L48-L73)
- [backend/algorithms/heap.py:68-122](file://backend/algorithms/heap.py#L68-L122)

## 详细组件分析

### 接口总览与参数说明
- 获取美食列表
  - 方法：GET
  - 路径：/api/v1/food
  - 查询参数：
    - page：页码，>=1
    - page_size：每页数量，1~100
    - scenic_id：可选，按景区过滤
    - cuisine：可选，菜系过滤
    - price_range：可选，价格区间过滤
  - 返回：分页结果，包含items、total、page、page_size
- 美食推荐
  - 方法：GET
  - 路径：/api/v1/food/recommend
  - 查询参数：
    - scenic_ids：景区ID列表，逗号分隔
    - k：推荐数量，1~50
    - cuisine_filter：可选，菜系过滤
  - 返回：推荐美食列表，包含评分字段
- 热门美食
  - 方法：GET
  - 路径：/api/v1/food/trending
  - 查询参数：limit：1~50
  - 返回：按评分与评价数排序的美食列表
- 关键词搜索
  - 方法：GET
  - 路径：/api/v1/food/search
  - 查询参数：
    - keyword：必填
    - cuisine_filter：可选
    - price_range_filter：可选
    - skip：偏移量，>=0
    - limit：1~100
  - 返回：搜索结果列表
- 景区美食
  - 方法：GET
  - 路径：/api/v1/food/place/{scenic_id}
  - 查询参数：skip、limit
  - 返回：该景区美食列表
- 美食详情
  - 方法：GET
  - 路径：/api/v1/food/{food_id}
  - 返回：美食详情，包含景区名称
- 美食评分
  - 方法：POST
  - 路径：/api/v1/food/{food_id}/rating
  - 查询参数：rating：0~5
  - 返回：新的平均评分与评价数
- 菜系类型
  - 方法：GET
  - 路径：/api/v1/food/cuisines
  - 返回：菜系列表
- 价格区间
  - 方法：GET
  - 路径：/api/v1/food/prices
  - 返回：价格区间列表
- 新增/更新/删除美食
  - 方法：POST/PUT/DELETE
  - 路径：/api/v1/food、/api/v1/food/{food_id}
  - 需要管理员权限（当前用户）

章节来源
- [backend/api/food.py:21-193](file://backend/api/food.py#L21-L193)
- [backend/README.md:132-137](file://backend/README.md#L132-L137)

### 推荐算法与评分机制
- 推荐算法
  - 使用MinHeap维护Top-K，时间复杂度O(n·log k)，适合大规模美食数据的高效推荐。
  - 评分公式：score = rating × (1 + rating_count / 100)，综合考虑评分与评价数。
- 评分机制
  - 评分范围0~5，服务层计算新平均分与累计评价数，原子性更新。
- 分类筛选
  - 支持按菜系、价格区间、景区ID进行过滤。
- 热门排序
  - 热门美食按评分与评价数降序排列。

```mermaid
flowchart TD
Start(["开始"]) --> Load["加载美食数据(按景区/菜系过滤)"]
Load --> Calc["计算评分 score = rating × (1 + rating_count / 100)"]
Calc --> Push["推入MinHeap(容量k)"]
Push --> Enough{"堆满且新评分>堆顶?"}
Enough --> |是| Pop["弹出堆顶"]
Pop --> Push
Enough --> |否| Next["继续遍历"]
Next --> Done{"遍历结束?"}
Done --> |否| Calc
Done --> |是| Sort["导出Top-K(降序)"]
Sort --> End(["结束"])
```

图表来源
- [backend/services/food.py:48-73](file://backend/services/food.py#L48-L73)
- [backend/algorithms/heap.py:17-48](file://backend/algorithms/heap.py#L17-L48)

章节来源
- [backend/services/food.py:48-73](file://backend/services/food.py#L48-L73)
- [backend/algorithms/heap.py:68-122](file://backend/algorithms/heap.py#L68-L122)

### 数据模型与关系
美食与景区存在一对多关系，美食包含评分、评价数、菜系、价格区间、标签等字段；景区包含经纬度、评分、热度、标签等字段，用于后续扩展基于位置的推荐。

```mermaid
erDiagram
SCENIC_AREA {
int id PK
string name
string category
string city
float lat
float lng
text description
int heat
float rating
int rating_count
json tags
}
FOOD {
int id PK
string name
int scenic_id FK
string cuisine
string price_range
float rating
int rating_count
text description
string image_url
json tags
}
SCENIC_AREA ||--o{ FOOD : "拥有"
```

图表来源
- [backend/models/tables.py:19-37](file://backend/models/tables.py#L19-L37)
- [backend/models/tables.py:97-113](file://backend/models/tables.py#L97-L113)

章节来源
- [backend/models/tables.py:97-113](file://backend/models/tables.py#L97-L113)

### 请求与响应示例
- 获取美食列表
  - 请求：GET /api/v1/food?page=1&page_size=20&scenic_id=1&cuisine=川菜
  - 响应：包含items、total、page、page_size
- 美食推荐
  - 请求：GET /api/v1/food/recommend?scenic_ids=1,2,3&k=10&cuisine_filter=粤菜
  - 响应：推荐美食列表，包含score字段
- 热门美食
  - 请求：GET /api/v1/food/trending?limit=10
  - 响应：按评分与评价数排序的美食列表
- 关键词搜索
  - 请求：GET /api/v1/food/search?keyword=火锅&cuisine_filter=川菜&price_range_filter=$$&skip=0&limit=20
  - 响应：搜索结果列表
- 景区美食
  - 请求：GET /api/v1/food/place/1?skip=0&limit=20
  - 响应：该景区美食列表
- 美食详情
  - 请求：GET /api/v1/food/1
  - 响应：美食详情，包含scenic字段
- 美食评分
  - 请求：POST /api/v1/food/1/rating?rating=4.5
  - 响应：新的rating与rating_count
- 菜系类型/价格区间
  - 请求：GET /api/v1/food/cuisines
  - 响应：菜系数组
  - 请求：GET /api/v1/food/prices
  - 响应：价格区间数组

章节来源
- [backend/api/food.py:21-193](file://backend/api/food.py#L21-L193)

### 数据验证规则
- 查询参数校验
  - page、page_size、skip、limit等数值参数范围校验
  - rating范围0~5
  - scenic_ids逗号分隔字符串解析
- 模式校验
  - FoodCreate/FoodUpdate中的字段长度、正则、JSON等约束
- 响应统一
  - APIResponse统一返回code/msg/data结构

章节来源
- [backend/api/food.py:22-104](file://backend/api/food.py#L22-L104)
- [backend/schemas/dto.py:141-171](file://backend/schemas/dto.py#L141-L171)

### 前端调用封装
前端通过frontend/src/api/food.js封装HTTP请求，便于在Vue组件中调用，如recommend、getList、search、getByPlace、rate、getPopular、getNearby、favorite、unfavorite、getFavorites等方法。

章节来源
- [frontend/src/api/food.js:3-68](file://frontend/src/api/food.js#L3-L68)

## 依赖分析
- 路由依赖服务层：/api/v1/food/* 路由调用services/food.py中的函数。
- 服务层依赖模型层：通过SQLAlchemy ORM访问Food、ScenicArea等表。
- 服务层依赖算法层：Top-K推荐使用algorithms/heap.py的MinHeap。
- 前端依赖后端：通过HTTP调用后端接口。
- 配置依赖：core/config.py提供API前缀、分页默认值等配置。

```mermaid
graph LR
Router["api/food.py"] --> Service["services/food.py"]
Service --> Model["models/tables.py"]
Service --> Heap["algorithms/heap.py"]
Front["frontend/src/api/food.js"] --> Router
Config["core/config.py"] --> Router
```

图表来源
- [backend/api/food.py:18](file://backend/api/food.py#L18)
- [backend/services/food.py:10-11](file://backend/services/food.py#L10-L11)
- [backend/algorithms/heap.py:3](file://backend/algorithms/heap.py#L3)
- [backend/core/config.py:17](file://backend/core/config.py#L17)
- [frontend/src/api/food.js:1](file://frontend/src/api/food.js#L1)

章节来源
- [backend/main.py:101-114](file://backend/main.py#L101-L114)
- [backend/core/config.py:17-25](file://backend/core/config.py#L17-L25)

## 性能考量
- 推荐复杂度：Top-K推荐O(n·log k)，适合大规模美食数据。
- 排序策略：按评分与评价数降序，兼顾质量与热度。
- 分页与限制：默认每页20条，最大100条，避免一次性返回过多数据。
- 建议优化：
  - 引入Redis缓存热门美食与推荐结果，降低数据库压力。
  - 对高频查询建立索引（如cuisine、price_range、scenic_id）。
  - 对评分更新使用批量提交减少事务开销。
  - 对搜索接口增加倒排索引或全文检索（当前服务层支持模糊匹配，可扩展）。

章节来源
- [backend/IMPLEMENTATION_GUIDE.md:159-168](file://backend/IMPLEMENTATION_GUIDE.md#L159-L168)
- [backend/README.md:175-184](file://backend/README.md#L175-L184)

## 故障排查指南
- 404错误
  - 美食不存在：评分接口在美食不存在时返回404
  - 景区不存在：新增/更新美食时若scenic_id无效返回404
- 参数校验
  - page/page_size/limit超出范围、rating不在0~5、scenic_ids格式错误
- 数据库连接
  - 健康检查接口可验证数据库连接与图数据状态
- 异常处理
  - 全局异常处理器统一返回code/msg/data结构

章节来源
- [backend/api/food.py:101-104](file://backend/api/food.py#L101-L104)
- [backend/api/food.py:147-149](file://backend/api/food.py#L147-L149)
- [backend/api/food.py:169-172](file://backend/api/food.py#L169-L172)
- [backend/main.py:132-168](file://backend/main.py#L132-L168)

## 结论
美食API提供了完善的美食信息查询、推荐、评分与管理能力，结合Top-K推荐算法与评分机制，能够满足个性化旅游场景下的美食发现需求。通过合理的参数校验、统一响应结构与可扩展的算法层，开发者可以在此基础上进一步引入缓存、全文检索与更复杂的协同过滤，持续提升推荐准确性与性能。

## 附录
- 快速开始与部署参考
  - 后端启动与API文档访问
  - 环境变量配置（数据库、Redis、JWT）
- 相关文档
  - 后端README与实现指南，包含算法复杂度与性能指标

章节来源
- [backend/README.md:57-98](file://backend/README.md#L57-L98)
- [backend/core/config.py:4-31](file://backend/core/config.py#L4-L31)
- [backend/IMPLEMENTATION_GUIDE.md:85-117](file://backend/IMPLEMENTATION_GUIDE.md#L85-L117)