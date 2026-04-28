# 接口文档

## 响应格式

所有接口返回 JSON 格式数据，通用响应结构如下：

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

## 通用约定

### 单位

| 维度 | 单位 | 说明 |
|------|------|------|
| 距离 | 米（整数） | 底层单位固定 m，前端展示 `${m}m`，不换算 km |
| 时间 | 秒（整数） | 底层单位固定 s，前端展示 `${round(s/60)}min`，`<60s` 展示 `<1min` |
| 坐标 | WGS84 | `lat` / `lon` 保留 6 位小数，与 OpenStreetMap 原始坐标一致 |

### 标识符

- 外层景区（景点 / 校园）以 `name` 为对外主键（对应 `Database/README.md` 中 Navigation 表 `name` 列，`UNIQUE`）。
- 景区内部元素复用该景区 OSM JSON（`Database/json/{id}.json`）中 `node` / `way` 的 `id` 作为主键，不另行维护。
- 路径响应里 `nodeIds` 严格为 OSM `node` 的 `id`，不会混入 `way` 或 `relation`。

### 错误码

| code | 场景 |
|------|------|
| 200 | 成功 |
| 400 | 请求参数错误（缺字段、类型不符、枚举值非法、数量越界等） |
| 404 | 资源不存在（景点名错、id 不在目标景区 OSM 数据内等） |
| 422 | 参数合法但语义上无可行解（图不连通、策略下无可达路径等） |
| 500 | 服务端内部异常 |

失败时 `data` 为 `null`，`message` 为可直接展示的人话。

## 接口详情

### 景点地图模块

#### 1. 获取景点 OSM 数据

- **接口地址**: `GET /api/spots/osm`
- **接口说明**: 根据景点名称返回该景点对应的 Overpass API 原始 JSON，供前端 Leaflet 渲染节点、道路、多边形等。
- **请求参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| name | string | 是 | 景点名称，取自 `Database/id2name.csv` 的 `name` 列 |

- **请求示例**:

```
GET /api/spots/osm?name=颐和园
```

- **响应示例**（`data` 字段为 Overpass API 0.6 原始 JSON，结构同 `Database/json/{id}.json`）:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "version": 0.6,
    "generator": "Overpass API 0.7.62.11 87bfad18",
    "osm3s": {
      "timestamp_osm_base": "2026-04-21T06:20:59Z",
      "timestamp_areas_base": "2026-04-20T23:22:42Z",
      "copyright": "The data included in this document is from www.openstreetmap.org. The data is made available under ODbL."
    },
    "elements": [
      {
        "type": "node",
        "id": 1422005500,
        "lat": 39.9969044,
        "lon": 116.2788977
      },
      {
        "type": "way",
        "id": 123456789,
        "nodes": [1422005500, 1422005527, 1422005595],
        "tags": {
          "highway": "footway"
        }
      },
      {
        "type": "relation",
        "id": 987654321,
        "members": [
          { "type": "way", "ref": 123456789, "role": "outer" }
        ],
        "tags": {
          "type": "multipolygon",
          "name": "颐和园",
          "tourism": "attraction"
        }
      }
    ]
  }
}
```

- **失败响应示例**（景点不存在）:

```json
{
  "code": 404,
  "message": "景点不存在",
  "data": null
}
```

- **备注**:
  - 前端仅以 `name` 作为查询键；后端需用 `Database/id2name.csv` 将 `name` 映射为 `id`，再读取 `Database/json/{id}.json` 原样返回。
  - 前端拿到响应后取 `res.data.data` 作为 Overpass JSON 喂给地图渲染工具 `renderOsm`。
  - 坐标系为 WGS84，对应 OpenStreetMap 原始坐标，前端使用 Leaflet + OSM 官方瓦片直接渲染，无需坐标系转换。

#### 2. 获取热门景点列表

- **接口地址**: `GET /api/spots/hot`
- **接口说明**: 返回按热度倒序排列的景点名列表，用于景点选择页"热门"区域展示。热度指标（浏览量 / 评分人数 / 复合指标等）由后端自定义，接口不暴露热度数值。
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| topK | int | 否 | 10 | 返回条目数，上限 50 |

- **请求示例**:

```
GET /api/spots/hot?topK=10
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "name": "颐和园" },
    { "name": "故宫" },
    { "name": "圆明园" }
  ]
}
```

- **备注**:
  - 数组顺序即展示顺序（热度 desc）。
  - 前端拿到 `name` 后可直接作为 `/api/spots/osm?name=` 的入参。
  - `topK` 超上限（> 50）按 400 处理。

#### 3. 获取全量景点名称列表

- **接口地址**: `GET /api/spots/all`
- **接口说明**: 返回 Navigation 表中全部景点的 `name` 与 `initial`，供景点选择页一次性拉取后在前端本地做模糊搜索与字母索引分组。
- **请求参数**: 无

- **请求示例**:

```
GET /api/spots/all
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "name": "颐和园", "initial": "Y" },
    { "name": "故宫",   "initial": "G" },
    { "name": "北京大学", "initial": "B" }
  ]
}
```

- **备注**:
  - `initial` 为景点名称拼音首字母大写，取值 `A`–`Z`，字段定义见 `Database/README.md`。
  - 顺序不保证；前端按需排序或分组。
  - 前端应在会话内缓存本接口结果，避免每次进入景点选择页重复请求。

#### 4. 获取距离最近的景点

- **接口地址**: `GET /api/spots/nearest`
- **接口说明**: 根据用户的当前经纬度坐标，在后端计算所有景点的 Haversine 距离，如果有景点与用户距离在 1000m 以内，返回最近的景点名称。如果不在附近，返回 404 错误。
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| lat | float | 是 | - | 用户当前纬度 (WGS84) |
| lon | float | 是 | - | 用户当前经度 (WGS84) |

- **请求示例**:

```
GET /api/spots/nearest?lat=39.996904&lon=116.278897
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "name": "颐和园"
  }
}
```

- **失败响应示例**（当前不在任意景区 1000m 范围内）：

```json
{
  "code": 404,
  "message": "您当前不在支持的景区中",
  "data": null
}
```

### 路径规划模块

#### 5. 室外路径规划

- **接口地址**: `POST /api/route/outdoor`
- **接口说明**: 在指定景区（`spot`）范围内，基于该景区 OSM JSON 构图，从起点出发、依次访问全部途经点、最终到达终点的最优路线。当 `waypoints` 非空时，后端对途经点顺序做 TSP 优化（起点和终点位置固定，仅重排途经点）。当 `destination === origin` 时天然构成闭环，不再需要额外参数。
- **请求头**: `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| spot | string | 是 | 外层景区 `name`，用于定位 OSM 数据源 |
| origin | number | 是 | 起点的 OSM element `id`，可为 `node` 或 `way` |
| destination | number | 是 | 终点的 OSM element `id`，可为 `node` 或 `way`；与 `origin` 相同即表示闭环 |
| waypoints | number[] | 否 | 途经点 `id` 数组，元素类型同上；长度范围 `[0, 5]` |
| strategy | enum | 是 | `distance` / `time` / `transport`，含义见下 |

- **策略枚举说明**:

| strategy | 含义 |
|----------|------|
| distance | 最短距离策略，单纯求距离最短 |
| time | 最短时间策略，考虑道路拥挤度后求时间最短 |
| transport | 交通工具最短时间策略，允许混合步行 / 自行车 / 电瓶车，由后端自动选择最优组合。本接口不接受用户指定单一交通工具 |

- **请求示例**:

```json
POST /api/route/outdoor
{
  "spot": "颐和园",
  "origin": 1422005500,
  "destination": 987654321,
  "waypoints": [1422005533, 1422005550],
  "strategy": "transport"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "totalDistance": 12840,
    "totalDuration": 5420,
    "order": [1422005500, 1422005550, 1422005533, 987654321],
    "segments": [
      {
        "distance": 3200,
        "duration": 1600,
        "vehicle": "walk",
        "nodeIds": [1422005500, 1422005501, 1422005510, 1422005550]
      },
      {
        "distance": 4820,
        "duration": 1900,
        "vehicle": "shuttle",
        "nodeIds": [1422005550, 1422005560, 1422005571, 1422005533]
      },
      {
        "distance": 4820,
        "duration": 1920,
        "vehicle": "walk",
        "nodeIds": [1422005533, 1422005540, 1422005545, 987654321]
      }
    ]
  }
}
```

- **响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| totalDistance | int | 全程距离，单位米 |
| totalDuration | int | 全程时间，单位秒 |
| order | number[] | 后端 TSP 优化后的完整访问顺序 `id` 数组；首元素恒为请求 `origin`、末元素恒为请求 `destination`；长度 = `waypoints.length + 2`；闭环时首末相等 |
| segments | object[] | 相邻 `order` 点之间的几何段，`segments.length === order.length - 1`；`segments[i]` 对应 `order[i] → order[i+1]` |
| segments[].distance | int | 本段距离，单位米 |
| segments[].duration | int | 本段时间，单位秒 |
| segments[].vehicle | enum | `walk` / `bike` / `shuttle`；`strategy !== 'transport'` 时固定返回 `walk` |
| segments[].nodeIds | number[] | 本段沿途经过的 OSM node `id` 列表，**严格为 node**；首尾分别是本段起止点对应的代表 node（当 `order[i]` / `order[i+1]` 为 way 时，取该 way 上与路网相接的代表 node） |

- **前端渲染约定**:
  - 遍历 `order` 分类放置 marker：
    - `order[0]` → 绿色起点 marker；
    - `order[order.length - 1]` → 红色终点 marker；与 `order[0]` 相等（闭环）时合并为同一 marker；
    - `order[1..order.length - 2]` → 蓝色途经点 marker；
    - `segments[].nodeIds` 中未出现在 `order` 里的 node 为"非途经点"，不描 marker，仅用于 polyline 连线。
  - `order[i]` 若为 `way`，前端需在已缓存的 OSM JSON 中展开其 `nodes` 取几何中心作为 marker 坐标；若为 `node` 直接取 `lat` / `lon`。
  - 每段 polyline 的坐标由 `segments[i].nodeIds` 逐个在 OSM JSON 中查 node 坐标得到。

- **失败响应示例**:

```json
{
  "code": 422,
  "message": "无可行路径",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `strategy` 非法、`waypoints.length > 5`、字段缺失或类型错误 |
| 404 | `spot` 不存在，或 `origin` / `destination` / `waypoints` 中任一 `id` 未出现在该 `spot` 的 OSM 数据中 |
| 422 | 参数合法但图上无可行路径（如起终点所在子图不连通） |
| 500 | 服务端构图 / 算路异常 |
