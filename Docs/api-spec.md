# 接口文档

## 响应格式

除返回媒体文件的接口外，所有接口返回 JSON 格式数据，通用响应结构如下：

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

媒体文件接口在成功时直接返回文件二进制内容；失败时仍返回统一的 JSON 错误结构。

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
| 401 | 未登录、令牌无效或令牌已过期 |
| 404 | 资源不存在（景点名错、id 不在目标景区 OSM 数据内等） |
| 422 | 参数合法但语义上无可行解（图不连通、策略下无可达路径等） |
| 500 | 服务端内部异常 |

失败时 `data` 为 `null`，`message` 为可直接展示的人话。

### 身份认证

- 除登录/注册等公开接口外，需要用户身份的接口统一通过请求头 `Authorization` 传递登录成功后返回的 `token`。
- 当前约定 `Authorization` 请求头的值直接为 token 原文，不额外拼接 `Bearer ` 前缀。
- 服务端校验 token 是否存在、是否过期、是否已被主动注销；校验失败返回 `401`。

### 用户兴趣标签

当前用户兴趣标签字段名为 `tag`，对外表现为字符串数组；当用户尚未设置任何兴趣标签时，接口统一返回空数组 `[]`。

兴趣标签候选值固定为以下 15 个：

- `自然风光`
- `人文历史`
- `城市漫游`
- `休闲放松`
- `亲子出游`
- `美食探店`
- `购物逛街`
- `运动健身`
- `观光打卡`
- `摄影出片`
- `学习参观`
- `娱乐体验`
- `社交聚会`
- `深度探索`
- `轻松随行`

相关接口统一遵循以下约束：

- `tag` / `tags` 数组中的每一项都必须来自上述候选值。
- 同一用户的兴趣标签集合内不允许重复值。
- 标签顺序有意义，前端应按接口返回顺序展示。
- 用户可以没有任何兴趣标签；当标签被全部删除后，响应中的 `tag` 返回 `[]`。

## 接口详情

### 首页模块

#### 1. 获取首页景点热门榜

- **接口地址**: `GET /api/home/hot-ranking`
- **接口说明**: 返回首页“景点热门榜”和“查看更多”页共用的热门榜列表，按热门程度倒序排列。当前排序规则为：先按 `rating_avg * rating_count` 倒序排序；若相同，再按 `rating_avg` 倒序排序。
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| topK | int | 否 | 3 | 返回条目数，上限 500 |

- **请求示例**:

```
GET /api/home/hot-ranking?topK=3
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 23,
      "name": "颐和园",
      "ratingAvg": 4.9,
      "ratingCount": 12840,
      "description": "皇家园林"
    },
    {
      "id": 169,
      "name": "北京大学",
      "ratingAvg": 4.8,
      "ratingCount": 6210,
      "description": "校园漫游"
    }
  ]
}
```

- **备注**:
  - 数组顺序即榜单展示顺序（热门程度 desc）。
  - 首页通常请求 `topK=3`；“查看更多”页可请求更大的 `topK` 以展示完整榜单。
  - 前端可直接使用 `id` 拼接 `/api/spots/{spot_id}/image` 作为榜单封面图地址。
  - `description` 用于榜单卡片或详情扩展展示；若前端当前版面有限，可只展示部分字段。
  - `topK` 超上限（> 500）按 400 处理。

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
- **接口说明**: 返回按热门程度倒序排列的景点名列表，用于景点选择页“热门景点”区域展示。当前热门排序规则明确为：先按 `rating_avg * rating_count` 倒序排序；若相同，再按 `rating_avg` 倒序排序。接口不暴露参与排序的数值字段。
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
  - 数组顺序即展示顺序（热门程度 desc）。
  - 当前后端实际排序键为 `rating_avg * rating_count`，并以 `rating_avg` 作为同分兜底排序键。
  - 前端拿到 `name` 后可直接作为 `/api/spots/osm?name=` 的入参。
  - `topK` 超上限（> 50）按 400 处理。

#### 2.1 获取推荐景点列表

- **接口地址**: `GET /api/spots/recommend`
- **接口说明**: 返回当前登录用户在外部景点选择页使用的推荐景点列表。推荐规则为优先按景点 `tag` 与当前用户兴趣标签 `tag` 的命中数量倒序排序；若命中数量相同，则按 `rating_avg` 倒序排序，并只返回前 `topK` 条。
- **请求头**:
  - `Authorization: <token>`
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| topK | int | 否 | 10 | 返回条目数，上限 50 |

- **请求示例**:

```
GET /api/spots/recommend?topK=10
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "name": "颐和园" },
    { "name": "北京大学" },
    { "name": "圆明园" }
  ]
}
```

- **备注**:
  - 仅登录用户可调用；未传 `Authorization`、token 无效、token 已过期或已注销时返回 `401`。
  - 当当前用户尚未设置任何兴趣标签时，所有景点的标签命中数都视为 `0`，此时按 `rating_avg` 倒序返回前 `topK` 条。
  - 前端“推荐景点”区域仅在用户已登录时展示；未登录时不展示该区域，也不调用本接口。
  - `topK` 超出上限（> 50）按 `400` 处理。

#### 3. 获取全量景点名称列表

- **接口地址**: `GET /api/spots/all`
- **接口说明**: 返回 Navigation 表中全部景点的 `name` 与 `initial`，供景点选择页一次性拉取后在前端本地做模糊搜索与字母索引分组。
- **请求参数**: 无

- **请求示例**:

```
GET /api/spots/all
```

- **补充说明（2026-04-30）**:
  - `/api/spots/all` 现在返回 `id`、`name`、`initial` 三个字段。
  - 其中 `id` 为 Navigation 表主键，前端个人页可用它将用户 `visitedSpots` 的打卡 ID 映射为真实景区名。
  - 最新返回示例：

```json
{
  "code": 200,
  "message": "success",
  "data": [
    { "id": 1, "name": "颐和园", "initial": "Y" },
    { "id": 3, "name": "故宫", "initial": "G" },
    { "id": 169, "name": "北京大学", "initial": "B" }
  ]
}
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

#### 3.1 获取景点图片

- **接口地址**: `GET /api/spots/{spot_id}/image`
- **接口说明**: 根据景点主键 `id` 返回对应图片文件，供前端直接作为 `<image>` / `<img>` 的 `src` 使用。当前图片目录统一为 `Database/img`，文件命名规则固定为 `{spot_id}.jpg`。
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| spot_id | int | 是 | 景点主键 `id`，与 `/api/spots/all` 返回的 `id` 一致 |

- **请求示例**:

```
GET /api/spots/23/image
```

- **成功响应**:
  - `200 OK`
  - `Content-Type: image/jpeg`
  - 响应体为 JPEG 图片二进制内容

- **失败响应示例**（图片不存在）:

```json
{
  "code": 404,
  "message": "图片不存在",
  "data": null
}
```

- **备注**:
  - 本接口是媒体文件接口，成功时不返回 JSON 包装，而是直接返回图片内容。
  - 前端可先调用 `/api/spots/all` 获取景点 `id`，再拼接 `/api/spots/{spot_id}/image` 作为图片地址。
  - 当前仅支持 `.jpg` 文件，不再自动匹配 `.jpeg`、`.png`、`.webp` 等其他扩展名。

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

### 用户认证模块

#### 6. 用户注册

- **接口地址**: `POST /api/auth/register`
- **接口说明**: 使用手机号和密码创建新用户；注册成功后服务端立即创建登录令牌并返回，前端无需再单独调用登录接口。
- **请求头**: `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| phone | string | 是 | 用户手机号，固定 11 位数字，作为唯一登录标识 |
| password | string | 是 | 登录密码明文；由后端负责校验强度并加密存储 |

- **请求示例**:

```json
POST /api/auth/register
{
  "phone": "13800138000",
  "password": "abc123456"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "token": "4b4fe9c1-3612-4f0b-9559-8a8d7e0b7fd4",
    "expiredAt": "2026-05-07T13:00:00Z",
    "userInfo": {
      "id": 10001,
      "phone": "13800138000",
      "nickname": "用户13800138000",
      "tag": [],
      "visitedSpots": [],
      "lastLoginAt": "2026-04-30T13:00:00Z"
    }
  }
}
```

- **失败响应示例**（手机号已注册）:

```json
{
  "code": 400,
  "message": "手机号已注册",
  "data": null
}
```

- **备注**:
  - `nickname` 由后端自动初始化，默认值可按产品需要调整；前端注册页不提交该字段。
  - `tag` 与 `visitedSpots` 在注册时由后端初始化为空数组，后续由资料维护或业务行为补充。
  - 注册成功即视为已登录；前端应立即持久化 `token`，后续请求走统一鉴权头。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `phone` / `password` 缺失、格式非法，或手机号已注册 |
| 500 | 用户创建或令牌签发失败 |

#### 7. 用户登录

- **接口地址**: `POST /api/auth/login`
- **接口说明**: 使用手机号和密码登录；登录成功后返回新的登录令牌与用户信息。
- **请求头**: `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| phone | string | 是 | 用户手机号，固定 11 位数字 |
| password | string | 是 | 登录密码明文 |

- **请求示例**:

```json
POST /api/auth/login
{
  "phone": "13800138000",
  "password": "abc123456"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "token": "828f2a4d-ec3d-4b59-aaef-623437ad58fb",
    "expiredAt": "2026-05-07T13:10:00Z",
    "userInfo": {
      "id": 10001,
      "phone": "13800138000",
      "nickname": "用户13800138000",
      "tag": ["自然风光", "摄影出片"],
      "visitedSpots": [23, 169],
      "lastLoginAt": "2026-04-30T13:10:00Z"
    }
  }
}
```

- **失败响应示例**（账号或密码错误）:

```json
{
  "code": 401,
  "message": "手机号或密码错误",
  "data": null
}
```

- **备注**:
  - 是否允许同一账号多端同时在线由后端策略决定；无论策略如何，本接口都只返回当前新签发的 token。
  - 登录成功后服务端应更新 `User.last_login_at`。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `phone` / `password` 缺失或格式非法 |
| 401 | 手机号不存在，或密码校验失败 |
| 500 | 令牌签发失败 |

#### 8. 获取当前登录用户信息

- **接口地址**: `GET /api/auth/me`
- **接口说明**: 根据请求头中的 token 返回当前登录用户信息，用于应用启动后恢复会话、刷新个人中心展示等场景。
- **请求头**:
  - `Authorization: <token>`
- **请求参数**: 无

- **请求示例**:

```
GET /api/auth/me
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10001,
    "phone": "13800138000",
    "nickname": "用户13800138000",
    "tag": ["自然风光", "摄影出片"],
    "visitedSpots": [23, 169],
    "lastLoginAt": "2026-04-30T13:10:00Z"
  }
}
```

- **失败响应示例**（token 无效或已过期）:

```json
{
  "code": 401,
  "message": "无效的令牌或已经过期的令牌",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 查询用户信息失败 |

#### 9. 退出登录

- **接口地址**: `POST /api/auth/logout`
- **接口说明**: 将当前 token 标记为失效；退出成功后该 token 不可继续访问需要登录的接口。
- **请求头**:
  - `Authorization: <token>`
- **请求参数**: 无

- **请求示例**:

```
POST /api/auth/logout
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": null
}
```

- **失败响应示例**（token 无效或已过期）:

```json
{
  "code": 401,
  "message": "无效的令牌或已经过期的令牌",
  "data": null
}
```

- **备注**:
  - 服务端应记录 `Token.revoked_at`，而不是仅由前端删除本地 token。
  - 前端在收到成功响应后，应清理本地登录态并跳转登录页。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 注销失败 |

#### 10. 添加当前用户兴趣标签

- **接口地址**: `POST /api/auth/me/tags`
- **接口说明**: 为当前登录用户追加一个或多个兴趣标签，用于“我的-兴趣管理”场景。接口按“增量添加”语义处理，不会覆盖用户已有标签。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| tags | string[] | 是 | 待添加的兴趣标签数组，长度范围 `[1, 15]`，每项必须命中“用户兴趣标签”章节中的候选值 |

- **请求示例**:

```json
POST /api/auth/me/tags
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "tags": ["自然风光", "摄影出片"]
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10001,
    "phone": "13800138000",
    "nickname": "用户13800138000",
    "tag": ["自然风光", "摄影出片", "城市漫游"],
    "visitedSpots": [23, 169],
    "lastLoginAt": "2026-04-30T13:10:00Z"
  }
}
```

- **补充约定**:
  - 该接口为增量添加，不会清空已有 `tag`。
  - 若请求中的某个标签已存在于当前用户的 `tag` 中，则忽略该项，不视为报错。
  - 新增成功后返回最新完整用户信息，前端应直接用返回值覆盖本地缓存中的 `userInfo`。
  - 推荐后端保留“已有标签顺序不变，新标签按请求顺序追加”的顺序语义。

- **失败响应示例**（存在非法标签值）:

```json
{
  "code": 400,
  "message": "兴趣标签不合法",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | 未传 `tags`、`tags` 不是数组、数组为空、数组元素类型错误，或存在不在候选集内的标签 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 更新用户兴趣标签失败 |

#### 11. 删除当前用户兴趣标签

- **接口地址**: `DELETE /api/auth/me/tags`
- **接口说明**: 从当前登录用户的兴趣标签集合中删除一个或多个标签，用于“我的-兴趣管理”场景。接口按“增量删除”语义处理，不会影响请求中未出现的标签。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| tags | string[] | 是 | 待删除的兴趣标签数组，长度范围 `[1, 15]`，每项必须命中“用户兴趣标签”章节中的候选值 |

- **请求示例**:

```json
DELETE /api/auth/me/tags
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "tags": ["摄影出片"]
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10001,
    "phone": "13800138000",
    "nickname": "用户13800138000",
    "tag": ["自然风光", "城市漫游"],
    "visitedSpots": [23, 169],
    "lastLoginAt": "2026-04-30T13:10:00Z"
  }
}
```

- **补充约定**:
  - 若请求中的某个标签当前并不存在于用户 `tag` 中，则忽略该项，不视为报错。
  - 删除后若用户标签被清空，响应中的 `tag` 返回 `[]`。
  - 删除成功后返回最新完整用户信息，前端应直接用返回值覆盖本地缓存中的 `userInfo`。

- **失败响应示例**（存在非法标签值）:

```json
{
  "code": 400,
  "message": "兴趣标签不合法",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | 未传 `tags`、`tags` 不是数组、数组为空、数组元素类型错误，或存在不在候选集内的标签 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 更新用户兴趣标签失败 |

#### 12. 当前登录用户打卡

- **接口地址**: `POST /api/auth/me/checkins`
- **接口说明**: 个人页“打卡”按钮调用该接口。前端先获取用户当前位置，再复用 `/api/spots/nearest` 的景区识别语义；后端收到经纬度后会再次校验用户当前是否位于支持的景区中，校验通过后将对应景区写入当前用户的 `visitedSpots`。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| lat | float | 是 | 用户当前位置纬度，WGS84 |
| lon | float | 是 | 用户当前位置经度，WGS84 |

- **请求示例**:

```json
POST /api/auth/me/checkins
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "lat": 31.2849,
  "lon": 121.5021
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "spotId": 169,
    "spotName": "同济大学",
    "alreadyCheckedIn": false,
    "userInfo": {
      "id": 10001,
      "phone": "13800138000",
      "nickname": "用户13800138000",
      "tag": ["自然风光", "摄影出片"],
      "visitedSpots": [23, 169],
      "lastLoginAt": "2026-04-30T13:10:00Z"
    }
  }
}
```

- **补充约定**:
  - 当用户已在当前景区打过卡时，接口仍返回 `200`，并将 `alreadyCheckedIn` 标记为 `true`，不重复写入 `visitedSpots`。
  - 当用户首次在当前景区打卡成功时，接口返回最新完整 `userInfo`，前端应直接覆盖本地缓存中的 `userInfo`。
  - `spotId` 为 Navigation 表主键，可直接复用于前端个人页的景区名称映射。

- **失败响应示例**（用户当前不在支持的景区中）:

```json
{
  "code": 404,
  "message": "您当前不在支持的景区中",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | 未传 `lat` / `lon`，或参数类型不合法 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 404 | 用户当前不在支持的景区中，或景区识别成功但未能映射到系统景区主键 |
| 500 | 更新用户打卡记录失败 |

#### 13. 删除当前登录用户打卡记录

- **接口地址**: `DELETE /api/auth/me/checkins/{spotId}`
- **接口说明**: 个人页打卡足迹列表中的“删除”按钮调用该接口。接口按单条景区打卡记录删除，删除成功后返回最新完整 `userInfo`。
- **请求头**:
  - `Authorization: <token>`
- **路径参数**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| spotId | int | 是 | 要删除的景区主键，即 `visitedSpots` 中的单个景区 ID |

- **请求示例**:

```http
DELETE /api/auth/me/checkins/169
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "spotId": 169,
    "removed": true,
    "userInfo": {
      "id": 10001,
      "phone": "13800138000",
      "nickname": "用户13800138000",
      "tag": ["自然风光", "摄影出片"],
      "visitedSpots": [23],
      "lastLoginAt": "2026-04-30T13:10:00Z"
    }
  }
}
```

- **补充约定**:
  - 当 `spotId` 当前存在于用户 `visitedSpots` 中时，接口删除该项并返回 `removed: true`。
  - 当 `spotId` 当前已不存在于用户 `visitedSpots` 中时，接口仍返回 `200`，并返回 `removed: false`，不视为错误。
  - 前端应直接使用返回的 `userInfo` 覆盖本地缓存中的用户信息。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `spotId` 非正整数 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 更新用户打卡记录失败 |
