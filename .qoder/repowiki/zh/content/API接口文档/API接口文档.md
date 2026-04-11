# API接口文档

<cite>
**本文档引用的文件**
- [backend/main.py](file://backend/main.py)
- [backend/api/auth.py](file://backend/api/auth.py)
- [backend/api/places.py](file://backend/api/places.py)
- [backend/api/route.py](file://backend/api/route.py)
- [backend/api/diary.py](file://backend/api/diary.py)
- [backend/api/food.py](file://backend/api/food.py)
- [backend/api/nearby.py](file://backend/api/nearby.py)
- [backend/schemas/dto.py](file://backend/schemas/dto.py)
- [backend/core/config.py](file://backend/core/config.py)
- [backend/models/tables.py](file://backend/models/tables.py)
- [backend/core/auth.py](file://backend/core/auth.py)
- [backend/algorithms/dijkstra.py](file://backend/algorithms/dijkstra.py)
- [backend/services/recommend.py](file://backend/services/recommend.py)
- [backend/test_route_api.py](file://backend/test_route_api.py)
- [frontend/src/api/auth.js](file://frontend/src/api/auth.js)
- [frontend/src/api/http.js](file://frontend/src/api/http.js)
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
本文件为个性化旅游系统的完整API接口文档，涵盖认证、景点管理、路线规划、日记管理、美食推荐、附近查询等模块。文档详细描述了RESTful API的端点规范、请求参数、响应格式、状态码说明，并包含JWT认证机制、参数验证规则、错误处理策略以及具体的请求示例，便于开发者进行API测试和集成开发。

## 项目结构
后端采用FastAPI框架，API路由通过主应用统一注册，各功能模块独立定义路由前缀。数据模型基于SQLAlchemy，使用Pydantic进行数据验证与序列化。核心配置集中于配置类，JWT认证由专门模块实现。

```mermaid
graph TB
subgraph "后端应用"
Main["main.py<br/>应用入口与路由注册"]
AuthAPI["api/auth.py<br/>认证API"]
PlacesAPI["api/places.py<br/>景点管理API"]
RouteAPI["api/route.py<br/>路线规划API"]
DiaryAPI["api/diary.py<br/>日记管理API"]
FoodAPI["api/food.py<br/>美食推荐API"]
NearbyAPI["api/nearby.py<br/>附近查询API"]
Schemas["schemas/dto.py<br/>数据传输对象"]
Models["models/tables.py<br/>数据模型"]
Config["core/config.py<br/>配置"]
AuthCore["core/auth.py<br/>认证核心"]
Dijkstra["algorithms/dijkstra.py<br/>最短路径算法"]
Recommend["services/recommend.py<br/>推荐服务"]
end
Main --> AuthAPI
Main --> PlacesAPI
Main --> RouteAPI
Main --> DiaryAPI
Main --> FoodAPI
Main --> NearbyAPI
AuthAPI --> AuthCore
AuthAPI --> Schemas
AuthAPI --> Models
AuthAPI --> Config
PlacesAPI --> Schemas
PlacesAPI --> Models
PlacesAPI --> Recommend
PlacesAPI --> Dijkstra
RouteAPI --> Schemas
RouteAPI --> Models
RouteAPI --> Dijkstra
RouteAPI --> Recommend
DiaryAPI --> Schemas
DiaryAPI --> Models
DiaryAPI --> Config
FoodAPI --> Schemas
FoodAPI --> Models
FoodAPI --> Config
NearbyAPI --> Schemas
NearbyAPI --> Models
NearbyAPI --> Dijkstra
Recommend --> Dijkstra
```

**图表来源**
- [backend/main.py:101-114](file://backend/main.py#L101-L114)
- [backend/api/auth.py:18](file://backend/api/auth.py#L18)
- [backend/api/places.py:27](file://backend/api/places.py#L27)
- [backend/api/route.py:18](file://backend/api/route.py#L18)
- [backend/api/diary.py:18](file://backend/api/diary.py#L18)
- [backend/api/food.py:18](file://backend/api/food.py#L18)
- [backend/api/nearby.py:19](file://backend/api/nearby.py#L19)

**章节来源**
- [backend/main.py:59-64](file://backend/main.py#L59-L64)
- [backend/main.py:101-114](file://backend/main.py#L101-L114)

## 核心组件
- API版本前缀：`/api/v1`
- 全局异常处理：统一返回包含code、msg、data的标准响应格式
- CORS配置：允许指定源访问
- 健康检查：数据库连接与图数据状态检查
- API信息：返回项目名称、版本、特性列表与算法信息

**章节来源**
- [backend/core/config.py:17](file://backend/core/config.py#L17)
- [backend/main.py:75-99](file://backend/main.py#L75-L99)
- [backend/main.py:131-199](file://backend/main.py#L131-L199)

## 架构概览
系统采用分层架构：表现层（FastAPI路由）、服务层（业务逻辑）、数据访问层（SQLAlchemy ORM）、算法层（图算法）。JWT认证贯穿用户相关接口，参数验证通过Pydantic DTO完成，响应统一标准化。

```mermaid
sequenceDiagram
participant Client as "客户端"
participant API as "FastAPI路由"
participant Service as "业务服务"
participant DB as "数据库"
participant Graph as "图数据"
Client->>API : 发送HTTP请求
API->>API : 参数验证(Pydantic)
API->>Service : 调用业务逻辑
Service->>DB : 执行数据库操作
Service->>Graph : 访问图数据(如需要)
DB-->>Service : 返回查询结果
Graph-->>Service : 返回图算法结果
Service-->>API : 返回处理结果
API-->>Client : 标准化响应(code,msg,data)
```

**图表来源**
- [backend/api/places.py:67-107](file://backend/api/places.py#L67-L107)
- [backend/api/route.py:20-60](file://backend/api/route.py#L20-L60)
- [backend/api/diary.py:25-45](file://backend/api/diary.py#L25-L45)

## 详细组件分析

### 认证接口
- 路由前缀：`/api/v1/auth`
- 支持功能：登录、注册、获取当前用户信息、更新个人资料、登出、刷新令牌
- 认证机制：JWT Bearer Token，依赖HTTP安全头
- 参数验证：Pydantic DTO校验用户名、邮箱、密码、兴趣标签等字段
- 错误处理：HTTP 401未授权、400参数错误、422业务逻辑错误、500服务器错误

接口定义
- POST `/auth/login`
  - 功能：用户登录，返回访问令牌与用户信息
  - 请求体：UserLogin(username, password)
  - 响应体：Token(token, expires_in, user)
  - 状态码：200 成功；401 未授权；400 参数错误
  - 示例请求：[backend/test_route_api.py:10-21](file://backend/test_route_api.py#L10-L21)
  - 示例响应：[backend/api/auth.py:49-79](file://backend/api/auth.py#L49-L79)

- POST `/auth/register`
  - 功能：用户注册，检查用户名与邮箱唯一性
  - 请求体：UserCreate(username, email, password, interests)
  - 响应体：UserResponse(id, username, email, interests, created_at)
  - 状态码：201 成功；400 已存在
  - 示例请求：[frontend/src/api/auth.js:9-12](file://frontend/src/api/auth.js#L9-L12)

- GET `/auth/me`
  - 功能：获取当前登录用户信息
  - 请求头：Authorization: Bearer <token>
  - 响应体：UserResponse
  - 状态码：200 成功；401 未授权

- PUT `/auth/profile`
  - 功能：更新用户资料，检查唯一性约束
  - 请求体：UserUpdate(username?, email?, interests?)
  - 响应体：UserResponse
  - 状态码：200 成功；400 冲突；401 未授权

- POST `/auth/logout`
  - 功能：登出提示（客户端清理token）
  - 响应体：标准响应
  - 状态码：200

- POST `/auth/refresh`
  - 功能：刷新访问令牌
  - 响应体：Token
  - 状态码：200 成功；401 未授权

JWT认证流程
```mermaid
sequenceDiagram
participant Client as "客户端"
participant Auth as "认证接口"
participant JWT as "JWT服务"
participant DB as "用户表"
Client->>Auth : POST /auth/login
Auth->>DB : 校验用户名与密码
DB-->>Auth : 返回用户信息
Auth->>JWT : 生成访问令牌
JWT-->>Auth : 返回token
Auth-->>Client : {code,msg,data : {token,expires_in,user}}
Client->>Protected : 带Authorization头访问受保护接口
Protected->>JWT : 验证token
JWT-->>Protected : 返回payload
Protected-->>Client : 正常响应
```

**图表来源**
- [backend/api/auth.py:49-79](file://backend/api/auth.py#L49-L79)
- [backend/core/auth.py:29-47](file://backend/core/auth.py#L29-L47)

**章节来源**
- [backend/api/auth.py:18-194](file://backend/api/auth.py#L18-L194)
- [backend/core/auth.py:1-83](file://backend/core/auth.py#L1-83)
- [backend/schemas/dto.py:6-34](file://backend/schemas/dto.py#L6-L34)

### 景点管理接口
- 路由前缀：`/api/v1/places`
- 支持功能：个性化推荐、热门景点、搜索、分类、附近景点、详情、列表等
- 参数验证：Query参数范围与模式匹配，DTO字段长度与格式校验
- 错误处理：404 不存在、422 业务逻辑错误、500 服务器错误

接口定义
- GET `/places/recommend`
  - 功能：基于用户兴趣与热度的Top-K推荐
  - 查询参数：k(1-50)
  - 响应体：Place/Scenic列表及综合评分
  - 状态码：200 成功；500 服务器错误

- GET `/places/trending`
  - 功能：按热度排序的热门景点
  - 查询参数：limit(1-50)
  - 响应体：Scenic列表
  - 状态码：200 成功；500 服务器错误

- GET `/places/search`
  - 功能：全文搜索景点（支持按相关性/评分/热度排序）
  - 查询参数：q(>=1), sort_by(relevance|rating|heat), page(>=1), page_size(1-100)
  - 响应体：分页结果(items,total,page,page_size)
  - 状态码：200 成功；500 服务器错误

- GET `/places/categories`
  - 功能：获取景点分类列表
  - 响应体：分类数组
  - 状态码：200 成功；500 服务器错误

- GET `/places/popular`
  - 功能：热门景点
  - 查询参数：limit(1-50)
  - 响应体：Place列表
  - 状态码：200 成功；500 服务器错误

- GET `/places/scenic/{scenic_id}/children`
  - 功能：获取景区内地点
  - 路径参数：scenic_id
  - 响应体：Place列表
  - 状态码：200 成功；500 服务器错误

- GET `/places/nearby`
  - 功能：基于图数据的附近景点查询
  - 查询参数：node_id, radius(>=0), limit(1-50)
  - 响应体：Place列表及距离
  - 状态码：200 成功；404 不存在；500 服务器错误

- GET `/places/`
  - 功能：分页获取景点列表
  - 查询参数：page(>=1), page_size(1-100), category, type(building|facility)
  - 响应体：分页结果(items,total,page,page_size)
  - 状态码：200 成功；500 服务器错误

- GET `/places/{place_id}`
  - 功能：获取景点详情并增加热度
  - 路径参数：place_id
  - 响应体：Place详情
  - 状态码：200 成功；404 不存在；500 服务器错误

推荐算法流程
```mermaid
flowchart TD
Start(["开始"]) --> LoadUser["加载用户兴趣"]
LoadUser --> LoadScenics["加载所有ScenicArea"]
LoadScenics --> Score["计算综合评分<br/>权重:热度(0.4)+评分(0.3)+兴趣匹配(0.3)"]
Score --> TopK["Top-K堆选择(O(n·log k))"]
TopK --> Format["格式化输出"]
Format --> End(["结束"])
```

**图表来源**
- [backend/api/places.py:67-107](file://backend/api/places.py#L67-L107)
- [backend/services/recommend.py:10-56](file://backend/services/recommend.py#L10-L56)

**章节来源**
- [backend/api/places.py:27-444](file://backend/api/places.py#L27-L444)
- [backend/schemas/dto.py:35-95](file://backend/schemas/dto.py#L35-L95)
- [backend/services/recommend.py:1-157](file://backend/services/recommend.py#L1-L157)

### 路线规划接口
- 路由前缀：`/api/v1/route`
- 支持功能：单目标/多目标路线规划、最短路径计算、附近地点查询、室内导航
- 算法支持：Dijkstra（距离/时间/多模式）、TSP（动态规划）

接口定义
- POST `/route/plan`
  - 功能：规划路线（单目标/TSP/多工具）
  - 请求体：RoutePlanRequest(start_node, end_nodes[], strategy, vehicle, return_to_start)
  - 响应体：RouteResponse(path,total_distance,total_time,segments)
  - 状态码：200 成功；400 参数错误；500 服务器错误

- GET `/route/nearby`
  - 功能：查询附近地点
  - 查询参数：place_id, radius(>=1), limit(1-50)
  - 响应体：地点列表
  - 状态码：200 成功；500 服务器错误

- GET `/route/indoor/{building_id}`
  - 功能：室内导航（同一建筑跨楼层）
  - 路径参数：building_id
  - 查询参数：start_id, end_id
  - 响应体：导航结果
  - 状态码：200 成功；404 不存在；500 服务器错误

- GET `/route/shortest`
  - 功能：两点间最短路径
  - 查询参数：start, end, strategy(distance|time), vehicle(walk|bike|cart)
  - 响应体：RouteResponse
  - 状态码：200 成功；404 不存在；422 无法到达；500 服务器错误

最短路径计算流程
```mermaid
sequenceDiagram
participant Client as "客户端"
participant Route as "route/shortest"
participant Graph as "图数据"
participant Algo as "Dijkstra算法"
Client->>Route : GET /route/shortest?start&end&strategy&vehicle
Route->>Graph : 获取全局图
Route->>Algo : find_shortest_path(graph,start,end,strategy,vehicle)
Algo-->>Route : (path,cost)
Route->>Route : 组装RouteResponse
Route-->>Client : 标准响应
```

**图表来源**
- [backend/api/route.py:124-178](file://backend/api/route.py#L124-L178)
- [backend/algorithms/dijkstra.py:171-207](file://backend/algorithms/dijkstra.py#L171-L207)

**章节来源**
- [backend/api/route.py:18-211](file://backend/api/route.py#L18-L211)
- [backend/schemas/dto.py:172-192](file://backend/schemas/dto.py#L172-L192)
- [backend/algorithms/dijkstra.py:1-253](file://backend/algorithms/dijkstra.py#L1-L253)

### 日记管理接口
- 路由前缀：`/api/v1/diary`
- 支持功能：创建、读取、更新、删除、全文搜索、趋势、用户/景区日记查询、评分
- 权限控制：除公开读取外，均需登录并校验所有权

接口定义
- POST `/diary/`
  - 功能：创建日记，可关联景区
  - 请求体：DiaryCreate(title,content,scenic_id?,media_urls?)
  - 响应体：日记ID等
  - 状态码：201 成功；400 参数错误；404 景区不存在；401 未登录

- GET `/diary/{diary_id}`
  - 功能：获取日记详情
  - 路径参数：diary_id
  - 响应体：日记详情
  - 状态码：200 成功；404 不存在

- PUT `/diary/{diary_id}`
  - 功能：更新日记，校验所有权与景区存在性
  - 请求体：DiaryUpdate(title?,content?,scenic_id?,media_urls?)
  - 响应体：更新后的日记
  - 状态码：200 成功；403 无权限；404 不存在

- DELETE `/diary/{diary_id}`
  - 功能：删除日记
  - 路径参数：diary_id
  - 响应体：删除结果
  - 状态码：200 成功；403 无权限；404 不存在

- GET `/diary/search`
  - 功能：全文搜索日记
  - 查询参数：query, use_heat, limit(1-100)
  - 响应体：搜索结果
  - 状态码：200 成功

- GET `/diary/trending`
  - 功能：热门日记
  - 查询参数：limit(1-50)
  - 响应体：日记列表
  - 状态码：200 成功

- GET `/diary/user/{user_id}`
  - 功能：用户日记列表
  - 查询参数：user_id, skip(>=0), limit(1-100)
  - 响应体：分页结果
  - 状态码：200 成功

- GET `/diary/scenic/{scenic_id}`
  - 功能：景区日记列表
  - 查询参数：scenic_id, skip, limit
  - 响应体：分页结果
  - 状态码：200 成功

- POST `/diary/{diary_id}/rate`
  - 功能：为日记评分
  - 查询参数：rating(0-5)
  - 响应体：评分结果
  - 状态码：200 成功；404 不存在

**章节来源**
- [backend/api/diary.py:18-182](file://backend/api/diary.py#L18-L182)
- [backend/schemas/dto.py:114-140](file://backend/schemas/dto.py#L114-L140)

### 美食推荐接口
- 路由前缀：`/api/v1/food`
- 支持功能：美食列表、推荐、热门、搜索、按景区筛选、评分、分类与价格范围、详情、CRUD

接口定义
- GET `/food/`
  - 功能：分页获取美食列表
  - 查询参数：page(>=1), page_size(1-100), scenic_id, cuisine, price_range
  - 响应体：分页结果(items,total,page,page_size)
  - 状态码：200 成功

- GET `/food/recommend`
  - 功能：基于景区ID列表的美食推荐
  - 查询参数：scenic_ids(逗号分隔), k(1-50), cuisine_filter
  - 响应体：推荐结果
  - 状态码：200 成功

- GET `/food/trending`
  - 功能：热门美食
  - 查询参数：limit(1-50)
  - 响应体：美食列表
  - 状态码：200 成功

- GET `/food/search`
  - 功能：搜索美食
  - 查询参数：keyword, cuisine_filter, price_range_filter, skip(>=0), limit(1-100)
  - 响应体：美食列表
  - 状态码：200 成功

- GET `/food/scenic/{scenic_id}`
  - 功能：景区美食列表
  - 查询参数：scenic_id, skip, limit
  - 响应体：美食列表
  - 状态码：200 成功

- POST `/food/{food_id}/rate`
  - 功能：为美食评分
  - 查询参数：rating(0-5)
  - 响应体：评分结果
  - 状态码：200 成功；404 不存在

- GET `/food/categories`
  - 功能：获取菜系类型
  - 响应体：菜系列表
  - 状态码：200 成功

- GET `/food/prices`
  - 功能：获取价格范围
  - 响应体：价格范围列表
  - 状态码：200 成功

- GET `/food/{food_id}`
  - 功能：美食详情
  - 路径参数：food_id
  - 响应体：美食详情及关联景区
  - 状态码：200 成功；404 不存在

- POST `/food/`
  - 功能：创建美食（需登录）
  - 请求体：FoodCreate(name, scenic_id, cuisine, price_range?, description?, image_url?, tags?)
  - 响应体：创建结果
  - 状态码：200 成功；404 景区不存在；401 未登录

- PUT `/food/{food_id}`
  - 功能：更新美食
  - 请求体：FoodUpdate(name?, scenic_id?, cuisine?, price_range?, description?, image_url?, tags?)
  - 响应体：更新结果
  - 状态码：200 成功；404 不存在

- DELETE `/food/{food_id}`
  - 功能：删除美食
  - 路径参数：food_id
  - 响应体：删除结果
  - 状态码：200 成功；404 不存在

**章节来源**
- [backend/api/food.py:18-193](file://backend/api/food.py#L18-L193)
- [backend/schemas/dto.py:141-171](file://backend/schemas/dto.py#L141-L171)

### 附近查询接口
- 路由前缀：`/api/v1/nearby`
- 支持功能：附近景点、美食、日记、按关键字与位置组合搜索、区域查询、附近景点聚合、设施类型、应急设施、服务设施

接口定义
- GET `/nearby/places`
  - 功能：按经纬度与半径查找附近景点
  - 查询参数：latitude(-90~90), longitude(-180~180), radius_meters(>=1), place_type, limit(1-100)
  - 响应体：地点列表
  - 状态码：200 成功；500 服务器错误

- GET `/nearby/foods`
  - 功能：附近美食
  - 查询参数：latitude, longitude, radius_meters(>=1), cuisine_filter, limit(1-100)
  - 响应体：美食列表
  - 状态码：200 成功；500 服务器错误

- GET `/nearby/diaries`
  - 功能：附近日记
  - 查询参数：latitude, longitude, radius_meters(>=1), limit(1-100)
  - 响应体：日记列表
  - 状态码：200 成功；500 服务器错误

- GET `/nearby/search`
  - 功能：在特定位置范围内搜索景点
  - 查询参数：latitude, longitude, keyword, radius_meters(>=1), limit(1-100)
  - 响应体：搜索结果
  - 状态码：200 成功；500 服务器错误

- GET `/nearby/area`
  - 功能：获取某个区域内的所有景点
  - 查询参数：min_lat, max_lat, min_lng, max_lng, place_type, limit(1-100)
  - 响应体：景点列表
  - 状态码：200 成功；500 服务器错误

- GET `/nearby/scenic`
  - 功能：按节点ID获取附近景点（按热度与距离聚合）
  - 查询参数：node_id, radius_m(>=0), limit(1-20)
  - 响应体：景点列表（含距离与步行时间）
  - 状态码：200 成功；404 不存在；500 服务器错误

- GET `/nearby/facilities/types`
  - 功能：获取设施类型列表
  - 响应体：类型数组
  - 状态码：200 成功

- GET `/nearby/emergency`
  - 功能：获取附近应急设施
  - 查询参数：node_id, radius_m(>=0)
  - 响应体：设施列表（含距离与步行时间）
  - 状态码：200 成功；404 不存在；500 服务器错误

- GET `/nearby/services`
  - 功能：获取附近服务设施
  - 查询参数：node_id, radius_m(>=0), service_type
  - 响应体：设施列表（含距离与步行时间）
  - 状态码：200 成功；404 不存在；500 服务器错误

**章节来源**
- [backend/api/nearby.py:19-372](file://backend/api/nearby.py#L19-L372)

## 依赖关系分析
- 路由注册：主应用统一include各模块router，前缀为`/api/v1`
- 认证依赖：HTTP Bearer认证，JWT令牌验证，用户信息获取
- 数据模型：User、ScenicArea、Place、Edge、Diary、Food
- 算法依赖：Dijkstra最短路径、Top-K推荐堆结构
- 配置依赖：JWT密钥、算法、过期时间、API前缀、CORS白名单

```mermaid
graph TB
AuthAPI["认证API"] --> AuthCore["认证核心"]
AuthAPI --> Config["配置"]
PlacesAPI --> Recommend["推荐服务"]
PlacesAPI --> Dijkstra["Dijkstra算法"]
RouteAPI --> Dijkstra
DiaryAPI --> Config
FoodAPI --> Config
NearbyAPI --> Dijkstra
```

**图表来源**
- [backend/main.py:109-114](file://backend/main.py#L109-L114)
- [backend/api/auth.py:11-16](file://backend/api/auth.py#L11-L16)
- [backend/api/places.py:19-22](file://backend/api/places.py#L19-L22)
- [backend/api/route.py:11-14](file://backend/api/route.py#L11-L14)
- [backend/api/nearby.py:11-16](file://backend/api/nearby.py#L11-L16)

**章节来源**
- [backend/models/tables.py:6-113](file://backend/models/tables.py#L6-L113)
- [backend/core/config.py:4-31](file://backend/core/config.py#L4-L31)

## 性能考虑
- 推荐算法：使用堆结构实现Top-K不完全排序，时间复杂度O(n·log k)，适合大规模景点数据
- 路线规划：Dijkstra算法在稀疏图上效率较高，支持按距离/时间/多模式策略
- 分页查询：统一的分页参数限制，避免大结果集导致的性能问题
- 缓存策略：Redis配置预留，可用于热点数据缓存（如热门景点、推荐结果）
- 并发处理：FastAPI异步I/O模型，适合高并发请求

## 故障排除指南
- 400 参数错误：检查请求参数范围与格式（如Query参数范围、DTO字段长度）
- 401 未授权：确认JWT Bearer Token是否正确传递，Token是否过期
- 403 权限不足：检查资源所有权（如日记/美食的用户限制）
- 404 资源不存在：确认ID有效性（如景点、日记、美食、节点ID）
- 422 业务逻辑错误：关注服务层抛出的具体业务异常
- 500 服务器内部错误：查看后端日志定位具体异常
- 503 服务不可用：健康检查失败，检查数据库连接与图数据初始化

**章节来源**
- [backend/main.py:75-99](file://backend/main.py#L75-L99)
- [backend/api/places.py:409-443](file://backend/api/places.py#L409-L443)
- [backend/api/route.py:134-178](file://backend/api/route.py#L134-L178)

## 结论
本API文档全面覆盖了个性化旅游系统的核心功能模块，提供了清晰的端点规范、参数验证规则、响应格式与错误处理策略。通过JWT认证与统一的异常处理机制，系统具备良好的安全性与稳定性。建议在生产环境中进一步完善Redis缓存、监控告警与API限流策略，以提升整体性能与可靠性。

## 附录
- 前端HTTP封装：统一设置BASE_URL为`/api/v1`，自动添加Authorization头，统一对响应进行处理
- 测试脚本：提供路线规划API的简单测试示例，便于快速验证接口可用性

**章节来源**
- [frontend/src/api/http.js:7-86](file://frontend/src/api/http.js#L7-L86)
- [backend/test_route_api.py:1-84](file://backend/test_route_api.py#L1-L84)