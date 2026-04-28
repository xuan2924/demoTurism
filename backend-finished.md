# Backend 交付说明

本文档仅列“后端已完成模块/能力清单”，便于联调与验收。详细请求/响应字段见 `Docs/api-spec.md`。

## 技术栈

- **框架**: FastAPI
- **数据库**: MySQL，SQLAlchemy 2.x 异步 ORM（驱动 `aiomysql`）
- **图与路径**: OSM JSON → 内存图（邻接表）→ Dijkstra；OSM JSON 来自 `Database/json/{id}.json`；图构建结果 `lru_cache(maxsize=3)`
- **依赖清单**: 见 `Backend/requirements.txt`（fastapi/uvicorn[standard]/sqlalchemy/aiomysql/redis/passlib[bcrypt]/pytest/pytest-asyncio/httpx）

## 已完成模块清单（按文件）

- **应用入口**
  - `Backend/main.py`：创建 `FastAPI` 应用；注册异常处理；启用 CORS；挂载 spots/route 路由；`GET /` 返回 `{"message":"Hello World"}`。

- **路由：景点/景区**
  - `Backend/routers/spots.py`：
    - `GET /api/spots/osm?name=...`：按 `name` 查 `Navigation.id`，读取 `Database/json/{id}.json`，并用 `success_response` 包一层返回
    - `GET /api/spots/hot?topK=...`：热门景点（1–50）
    - `GET /api/spots/all`：全量景点 `name + initial`
    - `GET /api/spots/nearest?lat=...&lon=...`：根据经纬度查询离用户最近的景点

- **路由：户外路径规划**
  - `Backend/routers/router.py`：
    - `POST /api/route/outdoor`：`spot + origin/destination + waypoints(≤5) + strategy(distance|time|transport)`，返回总距离/时长与分段路径（`success_response` 包一层）

- **CRUD（数据库/文件访问）**
  - `Backend/crud/navigation.py`：
    - `load_navigation_id_by_name(name, db)`：name → id
    - `load_navigation_json_by_id(id)`：读取 `Database/json/{id}.json`，并确保返回为 `dict`
    - `get_hot_spots(db, top_k)`：热门景点 name 列表
    - `get_all_spots(db)`：全部景点（name, initial）
    - `get_nearest_spot(lat, lon, db)`：获取离给定经纬度最近的景点

- **核心算法**
  - `Backend/algorithm/graph.py`：
    - 从 OSM JSON 建图（node→点，way→按相邻 node 连边）
    - 边权：`weight` 为 Haversine 距离（米）
    - 时间：`time` 为秒（按 1.2m/s 计算，并随机上下浮动 20%，取整）
    - 方向：处理 `oneway`（`yes` / `-1` / 默认双向）
    - 缓存：`get_navigation_graph(id)` 使用 `functools.lru_cache(maxsize=3)` 缓存建图结果
  - `Backend/algorithm/navigation.py`：
    - Dijkstra（以 `edge.weight` 或 `edge.time` 为代价）
    - 支持途经点（≤5）；先对关键点集合（origin/waypoints/destination，≤7 个）各跑 1 次 Dijkstra 预计算，再在矩阵上枚举顺序取最优（最多 120 次查表）
    - `strategy=distance|time`：分别按距离/时间最短规划；`strategy=transport` 当前占位（未实现，暂按 `use_time=False` 走通流程）
    - 若起点/终点/途经点是“孤立点”（无出边，不在路网连通图内），会 **snap 到最近的有出边的路网节点**；返回值中不包含孤立点，保证 `segments[*].nodeIds` 相邻点之间都有真实边
    - 入参 `origin/destination/waypoints` 支持传 **node 或 way 的 id**：若是 way，会先映射成该 way 内首个存在于图中的 node，再进入 snap/寻路流程
    - 返回值约定：
      - `order`：保留 **请求体中的原始 id**（可能是 way id）
      - `segments[*].nodeIds`：严格为图上寻路得到的 **node id 列表**（首尾为代表/snap 后的 node）

- **数据模型**
  - `Backend/model/navigation.py`：`Navigation` ORM（id/name/initial/rating/tag/description 与约束）

- **数据库会话与配置**
  - `Backend/config/db_config.py`：异步引擎与 `get_db()` 会话依赖
  - `Backend/config/cache_config.py`：缓存相关配置（如有）

- **统一响应与异常**
  - `Backend/utils/response.py`：统一成功响应结构
  - `Backend/utils/exception_handlers.py`：全局异常处理注册
  - `Backend/utils/exception.py`：异常处理（含 `RequestValidationError` → 400 的统一返回壳）

- **鉴权/安全（基础）**
  - `Backend/utils/security.py`：密码 hash/verify（passlib bcrypt）
  - `Backend/utils/auth.py`：获取当前用户的依赖函数（当前文件内 import 路径未统一到 `Backend.*`，需以实际集成情况为准）

## 单元测试（pytest）

- **用例文件**
  - `Backend/test/test_navigation.py`：算法单测
  - `Backend/test/test_api.py`：接口层单测（含 400/404 响应壳校验）
- **覆盖点**
  - 路径：distance/time、闭环、途经点最优顺序、返回结构、非法 strategy
  - 接口：参数校验失败返回 400 且 `{code,message,data}` 壳；spot 不存在返回 404 壳
- **执行命令**：`python -m pytest Backend/test -q`
- **执行结果**：`28 passed in 1.13s`（conda env: trip / Python 3.14.4）

## 本地运行/测试（最短命令）

- **安装依赖**：`pip install -r Backend/requirements.txt`
- **启动服务**：`python -m uvicorn Backend.main:app --reload`
- **运行测试**：`python -m pytest Backend/test -q`

> 备注：接口契约以 `Docs/api-spec.md` 为准。
