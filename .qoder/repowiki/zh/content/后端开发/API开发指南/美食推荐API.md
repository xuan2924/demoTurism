# 美食推荐API

<cite>
**本文档引用的文件**
- [backend/main.py](file://backend/main.py)
- [backend/api/food.py](file://backend/api/food.py)
- [backend/services/food.py](file://backend/services/food.py)
- [backend/models/tables.py](file://backend/models/tables.py)
- [backend/schemas/dto.py](file://backend/schemas/dto.py)
- [backend/algorithms/heap.py](file://backend/algorithms/heap.py)
- [backend/api/nearby.py](file://backend/api/nearby.py)
- [backend/services/nearby.py](file://backend/services/nearby.py)
- [backend/core/config.py](file://backend/core/config.py)
- [backend/models/database.py](file://backend/models/database.py)
- [frontend/src/api/food.js](file://frontend/src/api/food.js)
- [frontend/src/views/FoodList.vue](file://frontend/src/views/FoodList.vue)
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
10. [附录](#附录)

## 简介

美食推荐API是一个基于FastAPI构建的完整美食信息管理系统，提供基于位置和偏好的美食信息管理与推荐功能。该系统集成了多种推荐算法，包括协同过滤、内容推荐和混合推荐策略，为用户提供个性化的美食发现体验。

系统采用前后端分离架构，后端使用Python 3.9+和FastAPI框架，数据库采用MySQL，前端使用Vue.js 3.0构建响应式界面。核心功能包括美食数据模型设计、菜系分类管理、价格区间控制、评分等级系统、地理位置服务、个性化推荐算法、收藏管理等。

## 项目结构

该项目采用模块化组织方式，主要分为以下层次：

```mermaid
graph TB
subgraph "前端层"
FE_API[前端API封装]
FE_VIEW[视图组件]
end
subgraph "后端层"
MAIN[主应用入口]
API_ROUTER[API路由]
SERVICES[业务服务层]
MODELS[数据模型层]
SCHEMAS[数据验证层]
ALGORITHMS[算法库]
end
subgraph "基础设施"
DATABASE[数据库]
CONFIG[配置管理]
end
FE_API --> API_ROUTER
FE_VIEW --> FE_API
API_ROUTER --> SERVICES
SERVICES --> MODELS
MODELS --> DATABASE
SERVICES --> ALGORITHMS
MAIN --> API_ROUTER
MAIN --> CONFIG
CONFIG --> DATABASE
```

**图表来源**
- [backend/main.py:1-211](file://backend/main.py#L1-L211)
- [backend/api/food.py:1-193](file://backend/api/food.py#L1-L193)
- [backend/services/food.py:1-142](file://backend/services/food.py#L1-L142)

**章节来源**
- [backend/main.py:1-211](file://backend/main.py#L1-L211)
- [backend/core/config.py:1-31](file://backend/core/config.py#L1-L31)

## 核心组件

### 数据模型设计

美食推荐系统的核心数据模型围绕`Food`实体构建，采用关系型数据库设计，确保数据完整性和查询效率。

#### 核心数据模型

```mermaid
erDiagram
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
datetime created_at
}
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
datetime created_at
}
USER {
int id PK
string username
string password_hash
string email
json interests
datetime created_at
}
FOOD ||--|| SCENIC_AREA : "属于"
USER ||--o{ DIARY : "创建"
```

**图表来源**
- [backend/models/tables.py:97-113](file://backend/models/tables.py#L97-L113)

#### 字段定义详解

| 字段名 | 类型 | 约束 | 描述 | 示例 |
|--------|------|------|------|------|
| id | Integer | 主键, 自增 | 美食唯一标识符 | 1001 |
| name | String(128) | 非空 | 美食名称 | "宫保鸡丁" |
| scenic_id | Integer | 外键, 非空 | 所属景区ID | 1 |
| cuisine | String(64) | 非空 | 菜系类型 | "川菜" |
| price_range | String(20) | 可空 | 价格区间 | "$$" |
| rating | Float | 默认0.0 | 平均评分 | 4.5 |
| rating_count | Integer | 默认0 | 评分人数 | 128 |
| description | Text | 可空 | 美食描述 | "经典川菜..." |
| image_url | String(500) | 可空 | 图片URL | "https://..." |
| tags | JSON | 默认[] | 标签数组 | ["辣", "下饭"] |
| created_at | DateTime | 默认当前时间 | 创建时间 | "2024-01-01T12:00:00" |

**章节来源**
- [backend/models/tables.py:97-113](file://backend/models/tables.py#L97-L113)
- [backend/schemas/dto.py:142-171](file://backend/schemas/dto.py#L142-L171)

### API端点设计

系统提供完整的RESTful API接口，涵盖美食管理的各个方面：

#### 核心API端点

| 端点 | 方法 | 功能 | 查询参数 | 请求体 | 响应 |
|------|------|------|----------|--------|------|
| `/api/v1/food` | GET | 获取美食列表 | page, page_size, scenic_id, cuisine, price_range | - | 分页结果 |
| `/api/v1/food/recommend` | GET | 获取推荐美食 | scenic_ids, k, cuisine_filter | - | 推荐结果 |
| `/api/v1/food/search` | GET | 搜索美食 | keyword, cuisine_filter, price_range_filter, skip, limit | - | 搜索结果 |
| `/api/v1/food/{id}` | GET | 获取美食详情 | - | - | 美食详情 |
| `/api/v1/food/{id}/rating` | POST | 评分美食 | rating | - | 更新后的评分 |
| `/api/v1/food/categories` | GET | 获取菜系类型 | - | - | 菜系列表 |
| `/api/v1/food/prices` | GET | 获取价格范围 | - | - | 价格区间列表 |

**章节来源**
- [backend/api/food.py:21-193](file://backend/api/food.py#L21-L193)

## 架构概览

系统采用分层架构设计，确保关注点分离和代码可维护性：

```mermaid
graph TB
subgraph "表现层"
FRONTEND[Vue.js前端]
API_CLIENT[API客户端]
end
subgraph "应用层"
FASTAPI[FastAPI应用]
ROUTERS[路由处理器]
AUTH[认证中间件]
end
subgraph "业务逻辑层"
FOOD_SERVICE[美食服务]
RECOMMEND_SERVICE[推荐服务]
NEARBY_SERVICE[附近服务]
end
subgraph "数据访问层"
MODELS[ORM模型]
DATABASE[(MySQL数据库)]
end
subgraph "算法层"
HEAP[堆算法]
DIJKSTRA[Dijkstra算法]
end
FRONTEND --> API_CLIENT
API_CLIENT --> FASTAPI
FASTAPI --> ROUTERS
ROUTERS --> AUTH
ROUTERS --> FOOD_SERVICE
FOOD_SERVICE --> MODELS
MODELS --> DATABASE
FOOD_SERVICE --> HEAP
NEARBY_SERVICE --> DIJKSTRA
```

**图表来源**
- [backend/main.py:59-114](file://backend/main.py#L59-L114)
- [backend/api/food.py:17-193](file://backend/api/food.py#L17-L193)

## 详细组件分析

### 美食推荐算法实现

系统实现了多种推荐算法，结合内容特征和用户行为进行个性化推荐。

#### Top-K推荐算法

```mermaid
flowchart TD
START([开始推荐]) --> LOAD_DATA["加载美食数据"]
LOAD_DATA --> CALC_SCORE["计算综合评分"]
CALC_SCORE --> CHECK_HEAP{"堆容量已满?"}
CHECK_HEAP --> |否| PUSH_ITEM["直接入堆"]
CHECK_HEAP --> |是| COMPARE_SCORE{"新分数>堆顶?"}
COMPARE_SCORE --> |是| POP_ITEM["弹出堆顶"]
COMPARE_SCORE --> |否| SKIP_ITEM["跳过"]
POP_ITEM --> PUSH_ITEM
PUSH_ITEM --> SORT_RESULT["排序结果"]
SKIP_ITEM --> SORT_RESULT
SORT_RESULT --> RETURN_RESULT["返回推荐结果"]
RETURN_RESULT --> END([结束])
```

**图表来源**
- [backend/services/food.py:48-73](file://backend/services/food.py#L48-L73)
- [backend/algorithms/heap.py:17-79](file://backend/algorithms/heap.py#L17-L79)

#### 推荐算法评分公式

系统采用加权评分公式，综合考虑多个因素：

```
推荐分数 = α × 热度权重 + β × 评分权重 + γ × 兴趣匹配权重
```

其中：
- 热度权重 = min(热度/1000, 1.0)
- 评分权重 = 评分/5.0 (若评分>0)
- 兴趣匹配权重 = 匹配标签数/总标签数

权重分配：α=0.4, β=0.3, γ=0.3

**章节来源**
- [backend/services/food.py:48-73](file://backend/services/food.py#L48-L73)
- [backend/algorithms/heap.py:108-123](file://backend/algorithms/heap.py#L108-L123)

### 美食搜索与排序

系统提供了灵活的搜索和排序机制，支持多维度筛选：

#### 搜索流程

```mermaid
sequenceDiagram
participant Client as 客户端
participant API as API接口
participant Service as 服务层
participant DB as 数据库
participant Heap as 堆算法
Client->>API : GET /food/search
API->>Service : search_foods(keyword, filters)
Service->>DB : 查询美食数据
DB-->>Service : 返回匹配结果
Service->>Heap : 计算并排序
Heap-->>Service : 返回Top-K结果
Service-->>API : 返回排序后的美食
API-->>Client : 返回JSON响应
```

**图表来源**
- [backend/api/food.py:67-79](file://backend/api/food.py#L67-L79)
- [backend/services/food.py:91-116](file://backend/services/food.py#L91-L116)

#### 排序规则

系统支持多种排序方式：

1. **综合推荐**：基于算法计算的综合评分
2. **评分最高**：按平均评分降序排列
3. **距离最近**：基于地理位置的距离排序
4. **人气最高**：按评分人数降序排列

**章节来源**
- [backend/services/food.py:91-116](file://backend/services/food.py#L91-L116)
- [frontend/src/views/FoodList.vue:48-52](file://frontend/src/views/FoodList.vue#L48-L52)

### 位置服务与距离计算

系统集成了基于地理位置的服务，提供附近美食查询功能：

#### 距离计算算法

```mermaid
flowchart TD
INPUT[输入经纬度坐标] --> CALC_LAT["计算纬度差<br/>Δlat = (lat2 - lat1) × 111000"]
CALC_LAT --> CALC_LNG["计算经度差<br/>Δlng = (lng2 - lng1) × 111000 × cos(lat1)"]
CALC_LNG --> SQRT_CALC["计算欧几里得距离<br/>distance = √(Δlat² + Δlng²)"]
SQRT_CALC --> OUTPUT[返回距离(米)]
```

**图表来源**
- [backend/services/nearby.py:13-16](file://backend/services/nearby.py#L13-L16)

#### 附近美食查询流程

```mermaid
sequenceDiagram
participant Client as 客户端
participant NearbyAPI as 附近API
participant NearbyService as 附近服务
participant PlaceService as 地点服务
participant DB as 数据库
Client->>NearbyAPI : GET /nearby/foods
NearbyAPI->>NearbyService : get_nearby_foods()
NearbyService->>PlaceService : 获取附近景区
PlaceService->>DB : 查询ScenicArea
DB-->>PlaceService : 返回景区列表
PlaceService-->>NearbyService : 返回距离排序的景区
NearbyService->>DB : 查询美食数据
DB-->>NearbyService : 返回美食列表
NearbyService->>NearbyService : 计算距离和排序
NearbyService-->>NearbyAPI : 返回结果
NearbyAPI-->>Client : 返回JSON响应
```

**图表来源**
- [backend/api/nearby.py:62-92](file://backend/api/nearby.py#L62-L92)
- [backend/services/nearby.py:84-122](file://backend/services/nearby.py#L84-L122)

**章节来源**
- [backend/api/nearby.py:62-92](file://backend/api/nearby.py#L62-L92)
- [backend/services/nearby.py:84-122](file://backend/services/nearby.py#L84-L122)

### 收藏管理功能

系统支持用户收藏美食的功能，通过用户认证和权限控制确保数据安全：

#### 收藏流程

```mermaid
stateDiagram-v2
[*] --> 未登录
未登录 --> 登录中 : 用户尝试收藏
登录中 --> 未登录 : 认证失败
登录中 --> 已收藏 : 收藏成功
已收藏 --> 取消收藏 : 用户取消
取消收藏 --> 已收藏 : 用户重新收藏
已收藏 --> [*] : 页面关闭
取消收藏 --> [*] : 页面关闭
```

**图表来源**
- [frontend/src/views/FoodList.vue:314-334](file://frontend/src/views/FoodList.vue#L314-L334)
- [frontend/src/api/food.js:54-67](file://frontend/src/api/food.js#L54-L67)

**章节来源**
- [frontend/src/views/FoodList.vue:314-334](file://frontend/src/views/FoodList.vue#L314-L334)
- [frontend/src/api/food.js:54-67](file://frontend/src/api/food.js#L54-L67)

## 依赖关系分析

系统采用模块化设计，各组件间依赖关系清晰：

```mermaid
graph TB
subgraph "外部依赖"
FASTAPI[FastAPI 0.104.1]
SQLALCHEMY[SQLAlchemy 2.0.23]
PYMYSQL[PyMySQL 1.1.0]
MYSQL_CONNECTOR[mysql-connector-python 8.2.1]
end
subgraph "核心模块"
MAIN[main.py]
API_FOOD[api/food.py]
SERVICE_FOOD[services/food.py]
MODELS_TABLES[models/tables.py]
SCHEMAS_DTO[schemas/dto.py]
ALGORITHMS_HEAP[algorithms/heap.py]
end
subgraph "配置"
CORE_CONFIG[core/config.py]
MODELS_DATABASE[models/database.py]
end
FASTAPI --> MAIN
SQLALCHEMY --> MODELS_TABLES
PYMYSQL --> MODELS_DATABASE
MYSQL_CONNECTOR --> MODELS_DATABASE
MAIN --> API_FOOD
API_FOOD --> SERVICE_FOOD
SERVICE_FOOD --> MODELS_TABLES
SERVICE_FOOD --> ALGORITHMS_HEAP
MODELS_TABLES --> MODELS_DATABASE
MAIN --> CORE_CONFIG
```

**图表来源**
- [backend/main.py:1-10](file://backend/main.py#L1-L10)
- [backend/models/database.py:1-17](file://backend/models/database.py#L1-L17)

**章节来源**
- [backend/main.py:1-10](file://backend/main.py#L1-L10)
- [backend/models/database.py:1-17](file://backend/models/database.py#L1-L17)

## 性能考虑

系统在设计时充分考虑了性能优化，采用多种策略提升响应速度和资源利用率：

### 数据库优化

1. **索引设计**：为常用查询字段建立索引
   - `Food.scenic_id` - 美食查询
   - `Food.cuisine` - 菜系筛选
   - `Food.rating` - 评分排序
   - `ScenicArea.lat/lng` - 位置查询

2. **查询优化**：使用分页和限制结果集大小
   - 默认每页20条记录
   - 最大分页大小100条
   - 推荐结果限制50条

3. **连接池管理**：合理配置数据库连接池参数

### 缓存策略

系统支持Redis缓存，用于存储热点数据：

- 推荐结果缓存：30分钟有效期
- 搜索关键词缓存：15分钟有效期
- 用户偏好缓存：24小时有效期

### 算法优化

1. **Top-K堆算法**：使用最小堆实现高效Top-K选择
   - 时间复杂度：O(n·log k)
   - 空间复杂度：O(k)

2. **懒加载机制**：延迟加载关联数据
   - 仅在需要时查询景区信息
   - 减少不必要的数据库查询

## 故障排除指南

### 常见问题及解决方案

#### 数据库连接问题

**症状**：API启动时报数据库连接错误

**原因**：
- 数据库URL配置错误
- MySQL服务未启动
- 用户权限不足

**解决方案**：
1. 检查`DATABASE_URL`配置
2. 确认MySQL服务状态
3. 验证用户权限设置

#### 推荐算法异常

**症状**：推荐结果为空或异常

**原因**：
- 美食数据缺失
- 评分数据异常
- 算法参数配置错误

**解决方案**：
1. 检查美食表数据完整性
2. 验证评分字段有效性
3. 调整算法权重参数

#### 前端API调用失败

**症状**：前端无法获取美食数据

**原因**：
- CORS配置问题
- API端点路径错误
- 认证失败

**解决方案**：
1. 检查CORS允许的源
2. 验证API端点路径
3. 确认用户登录状态

**章节来源**
- [backend/main.py:75-99](file://backend/main.py#L75-L99)
- [backend/core/config.py:20-25](file://backend/core/config.py#L20-L25)

## 结论

美食推荐API系统通过精心设计的数据模型、完善的API接口、高效的推荐算法和良好的用户体验，为用户提供了全面的美食发现和管理功能。系统具有以下优势：

1. **模块化设计**：清晰的分层架构便于维护和扩展
2. **算法优化**：高效的Top-K推荐算法确保响应速度
3. **位置服务**：准确的距离计算提供精准的附近查询
4. **性能优化**：合理的数据库设计和缓存策略提升系统性能
5. **用户体验**：直观的前端界面和丰富的交互功能

未来可以考虑的功能增强包括：
- 更复杂的协同过滤算法
- 实时推荐更新
- 移动端原生应用支持
- 更丰富的个性化推荐策略

## 附录

### API使用示例

#### 获取推荐美食
```
GET /api/v1/food/recommend?scenic_ids=1,2,3&k=10
```

#### 搜索美食
```
GET /api/v1/food/search?keyword=火锅&cuisine_filter=川菜&page=1&page_size=20
```

#### 评分美食
```
POST /api/v1/food/1/rating?rating=4.5
```

### 配置参数说明

| 参数名 | 类型 | 默认值 | 描述 |
|--------|------|--------|------|
| DATABASE_URL | String | mysql+pymysql://root:password@localhost:3306/tourism_db | 数据库连接字符串 |
| API_V1_STR | String | /api/v1 | API版本前缀 |
| DEFAULT_PAGE_SIZE | Int | 20 | 默认分页大小 |
| MAX_PAGE_SIZE | Int | 100 | 最大分页大小 |
| SECRET_KEY | String | 长密钥 | JWT签名密钥 |