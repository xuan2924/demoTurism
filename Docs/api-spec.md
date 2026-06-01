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
| 409 | 资源状态冲突（如同一篇游记内重复绑定同一景点） |
| 404 | 资源不存在（景点名错、id 不在目标景区 OSM 数据内等） |
| 422 | 参数合法但语义上无可行解（图不连通、策略下无可达路径等） |
| 500 | 服务端内部异常 |
| 502 | 上游服务不可用（LLM 调用失败、语音识别服务异常等） |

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

### 游记文本字段

- `TravelNote.intro`、`TravelNote.outro` 和 `SpotReview.content` 在数据库中统一存为二进制信封，编码规则见 `Backend/config/README.md`。
- 接口层不暴露哈夫曼编码细节；上述字段在请求和响应中一律表现为普通 UTF-8 字符串。
- 服务端写入时负责将文本编码为二进制信封；读取时负责解码回字符串。若文本包含静态码表未覆盖字符，服务端按 UTF-8 fallback 写入，但接口层返回值不变。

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

#### 2. 获取首页景区推荐榜

- **接口地址**: `GET /api/home/recommend-ranking`
- **接口说明**: 返回当前登录用户的首页“景区推荐榜”预览区和独立“景区推荐榜”页面共用的推荐榜列表。接口仅对登录用户开放。排序规则为：先按景区 `tags` 与当前用户兴趣标签 `tag` 的命中数量倒序排序；若命中数量相同，再按 `rating_avg * rating_count` 倒序排序；若仍相同，再按 `rating_avg` 倒序排序。
- **请求头**:
  - `Authorization: <token>`
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| topK | int | 否 | 3 | 返回条目数，上限 500 |

- **请求示例**:

```
GET /api/home/recommend-ranking?topK=3
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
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
      "initial": "Y",
      "description": "皇家园林",
      "tags": ["自然风光", "摄影出片"],
      "ratingAvg": 4.9,
      "ratingCount": 12840,
      "matchingTagCount": 2
    },
    {
      "id": 169,
      "name": "北京大学",
      "initial": "B",
      "description": "校园漫游",
      "tags": ["学习参观", "城市漫游"],
      "ratingAvg": 4.8,
      "ratingCount": 6210,
      "matchingTagCount": 1
    }
  ]
}
```

- **备注**:
  - 数组顺序即推荐榜展示顺序（推荐度 desc）。
  - 首页通常请求 `topK=3`；独立推荐榜页可请求更大的 `topK` 以展示完整榜单。
  - 首页推荐榜仅在用户已登录时显示；未登录时前端不展示该模块，也不调用本接口。
  - 独立推荐榜页也复用本接口；当用户未登录、token 无效、token 已过期或已注销时返回 `401`。
  - 当前用户没有任何兴趣标签时，所有景区的 `matchingTagCount` 视为 `0`，此时榜单退化为按 `rating_avg * rating_count` 倒序排序。
  - 前端可直接使用 `id` 拼接 `/api/spots/{spot_id}/image` 作为榜单封面图地址。
  - `topK` 超上限（> 500）按 `400` 处理。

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
- **接口说明**: 返回当前登录用户在外部景点选择页使用的推荐景点列表。推荐规则为优先按景点 `tag` 与当前用户兴趣标签 `tag` 的命中数量倒序排序；若命中数量相同，则按 `rating_avg * rating_count` 倒序排序；若仍相同，再按 `rating_avg` 倒序排序，并只返回前 `topK` 条。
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
  - 当当前用户尚未设置任何兴趣标签时，所有景点的标签命中数都视为 `0`，此时按 `rating_avg * rating_count` 倒序返回前 `topK` 条。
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

#### 3.2 获取景区详情

- **接口地址**: `GET /api/spots/{spotId}/detail`
- **接口说明**: 返回单个景区详情页所需的摘要信息，供前端展示景区图片、名称、标签、评分和评论数量。地图区域仍通过 `/api/spots/osm?name=` 获取 OSM 原始数据，评论区仍通过 `/api/spots/{spotId}/reviews` 获取。
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| spotId | int | 是 | 景区主键 `id`，与 `/api/spots/all` 返回的 `id` 一致 |

- **请求示例**:

```
GET /api/spots/23/detail
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 23,
    "name": "颐和园",
    "initial": "Y",
    "description": "皇家园林",
    "tags": ["自然风光", "摄影出片"],
    "ratingAvg": 4.9,
    "ratingCount": 12840,
    "imageUrl": "/api/spots/23/image"
  }
}
```

- **失败响应示例**（景区不存在）:

```json
{
  "code": 404,
  "message": "景区不存在",
  "data": null
}
```

- **备注**:
  - 本接口只返回详情页首屏摘要，不内联 OSM 大图数据，也不内联评论列表。
  - `imageUrl` 固定返回相对路径 `/api/spots/{spotId}/image`，前端可直接拼接后端基地址后用于 `<image>` / `<img>`。
  - `tags` 来自 `Navigation.tag`，当底层数据异常或非数组时，接口层按空数组 `[]` 返回。
  - `ratingAvg` 为数值型平均分，`ratingCount` 为数值型评论数，均可直接用于前端展示。
  - 推荐的详情页数据拉取顺序为：
    - 先调本接口获取标题、封面、标签、评分；
    - 再用响应中的 `name` 调 `/api/spots/osm?name=` 渲染顶部静态地图；
    - 再调 `/api/spots/{spotId}/reviews?page=1&pageSize=10` 渲染评论区。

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

### 美食模块

#### 获取美食推荐列表

- **接口地址**: `GET /api/food/recommend`
- **接口说明**: 返回指定景点附近的美食推荐列表，基于 Top-K 最小堆算法排序。
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| spotName | string | 否 | null | 景点或学校名称，不传则返回全部 |
| cuisine | string | 否 | "all" | 菜系筛选，`"all"` 表示全部 |
| sortBy | enum | 否 | "popularity" | 排序方式：`popularity` / `rating` / `distance` |
| topK | int | 否 | 10 | 返回条目数，范围 `[1, 50]` |

- **请求示例**:

```
GET /api/food/recommend?spotName=颐和园&cuisine=all&sortBy=popularity&topK=10
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "spotName": "颐和园",
    "cuisine": "all",
    "sortBy": "popularity",
    "topK": 10,
    "total": 5,
    "items": [
      {
        "name": "烤鸭",
        "cuisine": "京菜",
        "restaurant": "全聚德",
        "window": "一楼大厅",
        "popularity": 95,
        "rating": 4.8,
        "distance": 500
      }
    ],
    "algorithm": "top-k-min-heap"
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `topK` 超出 `[1, 50]` 范围 |

#### 搜索美食

- **接口地址**: `GET /api/food/search`
- **接口说明**: 基于 n-gram 倒排索引的全文美食搜索，支持按名称、菜系、饭店、窗口关键词搜索。
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| keyword | string | 是 | - | 搜索关键词（美食名称、菜系、饭店或窗口），最少 1 字符 |
| spotName | string | 否 | null | 景点或学校名称 |
| cuisine | string | 否 | "all" | 菜系筛选，`"all"` 表示全部 |
| sortBy | enum | 否 | "popularity" | 排序方式：`popularity` / `rating` / `distance` |
| topK | int | 否 | 10 | 返回条目数，范围 `[1, 50]` |

- **请求示例**:

```
GET /api/food/search?keyword=烤鸭&spotName=颐和园&topK=5
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "keyword": "烤鸭",
    "spotName": "颐和园",
    "cuisine": "all",
    "sortBy": "popularity",
    "topK": 5,
    "total": 2,
    "items": [
      {
        "name": "烤鸭",
        "cuisine": "京菜",
        "restaurant": "全聚德",
        "window": "一楼大厅",
        "popularity": 95,
        "rating": 4.8,
        "distance": 500
      }
    ],
    "algorithm": "ngram-inverted-index + top-k-min-heap"
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `keyword` 为空，或 `topK` 超出 `[1, 50]` 范围 |

#### 获取菜系列表

- **接口地址**: `GET /api/food/cuisines`
- **接口说明**: 返回指定景点下可用的菜系列表，供前端筛选器使用。
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| spotName | string | 否 | null | 景点或学校名称，不传则返回全部菜系 |

- **请求示例**:

```
GET /api/food/cuisines?spotName=颐和园
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "spotName": "颐和园",
    "items": ["京菜", "川菜", "小吃"]
  }
}
```

### 室内地图模块

#### 获取室内建筑列表

- **接口地址**: `GET /api/indoor/buildings`
- **接口说明**: 返回所有可用的室内建筑列表，供前端室内导航选择使用。
- **请求参数**: 无

- **请求示例**:

```
GET /api/indoor/buildings
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": "default",
      "name": "主楼",
      "floors": ["F1", "F2", "F3"]
    }
  ]
}
```

#### 获取室内建筑地图

- **接口地址**: `GET /api/indoor/buildings/{building_id}/map`
- **接口说明**: 返回指定室内建筑的地图数据，包含楼层、房间、通道等信息，供前端渲染室内地图。
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| building_id | string | 是 | 建筑 ID，取自 `/api/indoor/buildings` 返回的 `id` |

- **请求示例**:

```
GET /api/indoor/buildings/default/map
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": "default",
    "name": "主楼",
    "floors": [
      {
        "id": "F1",
        "nodes": [],
        "ways": []
      }
    ]
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 404 | `building_id` 不存在 |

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

#### 室内路径规划

- **接口地址**: `POST /api/route/indoor`
- **接口说明**: 在指定室内建筑范围内，基于室内地图数据构图，从起点到终点（可含途经点）的最优路线。建筑 ID 和点位 ID 来自 `/api/indoor/buildings/{building_id}/map` 返回的室内地图数据。
- **请求头**: `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| buildingId | string | 否 | `"default"` | 室内建筑 ID，取自 `/api/indoor/buildings` |
| origin | int | 是 | - | 起点的室内节点 ID |
| destination | int | 是 | - | 终点的室内节点 ID |
| waypoints | int[] | 否 | `[]` | 途经点 ID 数组，长度范围 `[0, 5]` |
| strategy | enum | 否 | `"distance"` | `distance` / `time` / `transport` |

- **请求示例**:

```json
POST /api/route/indoor
{
  "buildingId": "default",
  "origin": 1001,
  "destination": 1050,
  "waypoints": [1020, 1035],
  "strategy": "distance"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "totalDistance": 320,
    "totalDuration": 180,
    "order": [1001, 1020, 1035, 1050],
    "segments": [
      {
        "distance": 100,
        "duration": 60,
        "nodeIds": [1001, 1010, 1020]
      },
      {
        "distance": 120,
        "duration": 60,
        "nodeIds": [1020, 1025, 1035]
      },
      {
        "distance": 100,
        "duration": 60,
        "nodeIds": [1035, 1040, 1050]
      }
    ]
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `strategy` 不支持、`waypoints.length > 5`、字段缺失或类型错误 |
| 404 | `buildingId` 不存在，或 `origin` / `destination` / `waypoints` 中任一 ID 未出现在该建筑的室内地图数据中 |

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

#### 更新当前用户资料

- **接口地址**: `PATCH /api/auth/me/profile`
- **接口说明**: 更新当前登录用户的昵称和手机号。手机号变更时需校验是否已被其他用户注册。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| nickname | string | 是 | 用户昵称，长度 `[1, 16]`，前后空格会被去除 |
| phone | string | 是 | 手机号，固定 11 位数字 |

- **请求示例**:

```json
PATCH /api/auth/me/profile
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "nickname": "旅行达人",
  "phone": "13900139000"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10001,
    "phone": "13900139000",
    "nickname": "旅行达人",
    "tag": ["自然风光", "摄影出片"],
    "visitedSpots": [23, 169],
    "lastLoginAt": "2026-04-30T13:10:00Z"
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `nickname` 为空、`phone` 格式非法，或手机号已被其他用户注册 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 更新用户资料失败 |

#### 修改密码

- **接口地址**: `PATCH /api/auth/me/password`
- **接口说明**: 修改当前登录用户的密码。需先验证当前密码。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| currentPassword | string | 是 | 当前密码明文，长度 `[6, 64]` |
| newPassword | string | 是 | 新密码明文，长度 `[6, 64]` |

- **请求示例**:

```json
PATCH /api/auth/me/password
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "currentPassword": "abc123456",
  "newPassword": "newpass789"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "密码修改成功",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `currentPassword` 或 `newPassword` 缺失、长度不合规，或当前密码错误 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 修改密码失败 |

#### 注销账号

- **接口地址**: `DELETE /api/auth/me`
- **接口说明**: 注销当前登录用户的账号。需验证密码确认操作。注销后该用户的所有数据（游记、行程、打卡记录等）将被删除，token 同时失效。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| password | string | 是 | 当前密码明文，长度 `[6, 64]`，用于确认操作 |

- **请求示例**:

```json
DELETE /api/auth/me
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "password": "abc123456"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "账号已注销",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `password` 缺失、长度不合规，或密码错误 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 注销账号失败 |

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

### 游记模块

本模块与 `Database/README.md` 中的 `TravelNote` / `SpotReview` 结构保持一致，统一遵循以下规则：

- 一篇游记对应一条 `TravelNote`，整篇攻略正文由 `intro + reviews[] + outro` 组成。
- 每个 `reviews[i]` 都必须由用户手动指定 `spotId`；服务端不会根据文本、图片、轨迹或定位自动抓取、自动匹配景点。
- 一篇游记可绑定任意多个景点段落；同一篇游记内同一个 `spotId` 只允许出现一次。
- 景点公共点评区直接复用 `SpotReview` 作为内容源；整篇游记详情按 `displayOrder` 顺序串联展示。
- 游记点赞使用独立关系表维护；列表和详情对外统一返回 `likeCount` 与 `likedByMe`。
- 本期不提供服务端草稿箱能力；`POST /api/auth/me/travel-notes` 成功即视为正式发布，不存在 `/drafts`、`saveDraft`、`publishDraft` 等接口。
- 删除游记为真删除：删除 `TravelNote` 后同时级联删除其全部 `SpotReview`，不会进入回收站。

#### 14. 上传游记图片

- **接口地址**: `POST /api/travel-notes/images`
- **接口说明**: 上传游记封面图或景点段落图片，服务端统一转为 `.jpg` 保存，返回可直接写入 `coverImage` 或 `reviews[].images[]` 的图片 URL。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: multipart/form-data`
- **表单字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| file | binary | 是 | 图片文件本体 |
| usage | string | 否 | 图片用途，枚举值：`cover` / `review`；仅用于服务端分类存储，不影响最终 URL 语义 |

- **请求示例**:

```http
POST /api/travel-notes/images
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
Content-Type: multipart/form-data
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "url": "/comment-img/20260506182000-10001-1.jpg"
  }
}
```

- **补充约定**:
  - 上传后的图片物理文件统一保存到 `Database/comment-img` 目录。
  - 文件名统一为 `{timestamp}-{userId}-{order}.jpg`，其中 `timestamp` 为服务端生成的上传时间戳，`userId` 为当前登录用户 id，`order` 为同一用户同一时间戳下的顺序号。
  - 服务端需将上传图片统一转为 `.jpg` 后再落盘；无论原始文件扩展名为何，接口返回值中的文件后缀都固定为 `.jpg`。
  - `coverImage` 与 `reviews[].images[]` 对外统一使用 URL 字符串；数据库中的 `TravelNote.cover_image` 和 `SpotReview.images` 仅保存这些 URL，URL 指向的底层文件即 `Database/comment-img` 中对应图片。
  - 本接口只负责上传图片，不创建游记、不做景点绑定。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | 未上传文件、文件类型不支持、`usage` 非法 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 图片上传失败 |

#### 15. 发布游记

- **接口地址**: `POST /api/auth/me/travel-notes`
- **接口说明**: 创建并立即发布一篇完整游记。一次请求同时写入一条 `TravelNote` 和多条 `SpotReview`。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | string | 是 | 游记标题，最大 100 字符 |
| coverImage | string | 是 | 封面图 URL，通常来自 `/api/travel-notes/images`，最大 255 字符 |
| intro | string | 是 | 整篇游记导语 |
| outro | string | 是 | 整篇游记结语 |
| reviews | object[] | 是 | 景点段落数组，长度 `>= 1`，按阅读顺序传入 |

`reviews[]` 元素字段如下：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| spotId | int | 是 | 手动选择的景点 id，取自 `/api/spots/all` |
| navigationId | int | 否 | 导航景区 ID，用于行程生成的游记关联 |
| internalPointId | int | 否 | 景区内部点位 ID，用于行程生成的游记关联 |
| internalPointName | string | 否 | 内部点位名称，最大 100 字符；当 `internalPointId` 非空时必填 |
| score | int | 是 | 当前景点段落评分，范围 `[1, 5]` |
| content | string | 是 | 当前景点段落正文 |
| images | string[] | 否 | 当前景点段落图片 URL 数组，可为空数组，最多 9 张 |
| displayOrder | int | 是 | 当前段落在整篇游记中的顺序，从 `1` 开始递增 |

- **请求示例**:

```json
POST /api/auth/me/travel-notes
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "title": "北京一日慢行：从校门到长城再到院落",
  "coverImage": "/comment-img/20260506182000-10001-1.jpg",
  "intro": "这篇攻略按真实行走顺序写，从早晨的校门开始，中午转去山脊，傍晚再把节奏收回院落。",
  "outro": "整条路线不长，但节奏完整，适合第一次来北京想把层次走出来的人。",
  "reviews": [
    {
      "spotId": 101,
      "score": 4,
      "content": "第一段只写校门这一站，适合把路线开场和当天节奏先交代清楚。",
      "images": [
        "/comment-img/20260506182001-10001-1.jpg"
      ],
      "displayOrder": 1
    },
    {
      "spotId": 102,
      "score": 5,
      "content": "第二段单独写长城，把坡度、风和远景拆出来写，不和别的景点混段。",
      "images": [
        "/comment-img/20260506182002-10001-1.jpg",
        "/comment-img/20260506182002-10001-2.jpg"
      ],
      "displayOrder": 2
    }
  ]
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 3001,
    "author": {
      "userId": 10001,
      "nickname": "用户13800138000"
    },
    "title": "北京一日慢行：从校门到长城再到院落",
    "coverImage": "/comment-img/20260506182000-10001-1.jpg",
    "intro": "这篇攻略按真实行走顺序写，从早晨的校门开始，中午转去山脊，傍晚再把节奏收回院落。",
    "outro": "整条路线不长，但节奏完整，适合第一次来北京想把层次走出来的人。",
    "createdAt": "2026-05-06T18:20:00Z",
    "likeCount": 0,
    "likedByMe": false,
    "reviews": [
      {
        "id": 9001,
        "spotId": 101,
        "spotName": "北京邮电大学",
        "score": 4,
        "content": "第一段只写校门这一站，适合把路线开场和当天节奏先交代清楚。",
        "images": [
          "/comment-img/20260506182001-10001-1.jpg"
        ],
        "displayOrder": 1,
        "createdAt": "2026-05-06T18:20:00Z",
        "updatedAt": "2026-05-06T18:20:00Z"
      },
      {
        "id": 9002,
        "spotId": 102,
        "spotName": "八达岭长城",
        "score": 5,
        "content": "第二段单独写长城，把坡度、风和远景拆出来写，不和别的景点混段。",
        "images": [
          "/comment-img/20260506182002-10001-1.jpg",
          "/comment-img/20260506182002-10001-2.jpg"
        ],
        "displayOrder": 2,
        "createdAt": "2026-05-06T18:20:00Z",
        "updatedAt": "2026-05-06T18:20:00Z"
      }
    ]
  }
}
```

- **补充约定**:
  - `reviews[]` 的景点完全由用户手动绑定；服务端不会从 `title`、`intro`、`outro`、`content` 或图片内容中推断 `spotId`。
  - `reviews[]` 中的 `displayOrder` 必须唯一，且建议按 `1..n` 连续传入；服务端按该顺序创建 `SpotReview` 并作为整篇攻略的唯一拼接顺序。
  - 同一篇游记内若出现重复 `spotId`，服务端返回 `409`，对应数据库唯一约束 `uk_note_spot (travel_note_id, spot_id)`。
  - 成功发布后，该游记同时可从“个人主页游记列表”查看整篇内容，也可从相关景点公共点评区查看拆分后的单段点评。

- **失败响应示例**（同一篇游记重复绑定同一景点）:

```json
{
  "code": 409,
  "message": "同一篇游记内同一景点只能添加一次",
  "data": null
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | 缺少必填字段、`reviews` 为空、`score` 越界、`displayOrder` 非正整数或重复 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 404 | `reviews[].spotId` 中存在不存在的景点 id |
| 409 | 同一篇游记内重复绑定同一 `spotId` |
| 500 | 游记发布失败 |

#### AI 生成游记点评内容

- **接口地址**: `POST /api/auth/me/travel-notes/ai-review-content`
- **接口说明**: 调用 AI 为游记中的景点点评段落生成文案内容。传入游记标题、导语和各景点段落的基本信息，AI 为每个段落生成点评正文。用于游记编辑时的 AI 辅助写作。
- **请求头**:
  - `Authorization: <token>`
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | string | 否 | 游记标题，最大 100 字符 |
| intro | string | 否 | 游记导语，最大 2000 字符 |
| reviews | object[] | 是 | 需要生成内容的景点段落列表，长度 `[1, 30]` |

`reviews[]` 元素字段：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| localId | string | 是 | 前端本地段落标识，最大 120 字符，用于匹配返回结果 |
| spotId | int | 是 | 景点 ID |
| spotName | string | 是 | 景点名称，最大 100 字符 |
| internalPointName | string | 否 | 内部点位名称，最大 100 字符 |
| displayOrder | int | 是 | 段落顺序，从 `1` 开始 |

- **请求示例**:

```json
POST /api/auth/me/travel-notes/ai-review-content
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "title": "北京一日慢行",
  "intro": "从校门到长城再到院落",
  "reviews": [
    {
      "localId": "review-1",
      "spotId": 101,
      "spotName": "北京邮电大学",
      "displayOrder": 1
    },
    {
      "localId": "review-2",
      "spotId": 102,
      "spotName": "八达岭长城",
      "displayOrder": 2
    }
  ]
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "reviews": [
      {
        "localId": "review-1",
        "spotId": 101,
        "content": "清晨的校门安静而庄重，梧桐树荫下几位晨练的老人缓缓走过……"
      },
      {
        "localId": "review-2",
        "spotId": 102,
        "content": "站在城墙上远眺，山脊线在雾气中若隐若现……"
      }
    ]
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `reviews` 为空、`localId` 重复、`displayOrder` 重复，或字段校验失败 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 502 | AI 文案服务未配置或调用失败 |

#### 16. 获取公开游记列表

- **接口地址**: `GET /api/travel-notes`
- **接口说明**: 返回公开游记摘要列表，用于发现页“日记广场 / 日记 Feed 流”展示。该接口允许匿名访问；若请求头中携带有效 token，则会额外返回当前用户对应的 `likedByMe` 状态，并按个性化推荐规则排序。
- **请求头**:
  - `Authorization: <token>`（可选）
- **查询参数**:

| 参数名 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | int | 否 | 页码，默认 `1` |
| pageSize | int | 否 | 每页数量，默认 `20`，最大 `50` |

- **请求示例**:

```http
GET /api/travel-notes?page=1&pageSize=20
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "page": 1,
    "pageSize": 20,
    "total": 6,
    "items": [
      {
        "id": 1006,
        "title": "西安老城从塔下走回城里",
        "coverImage": "https://example.com/xian.jpg",
        "spotCount": 1,
        "likeCount": 8,
        "likedByMe": true,
        "createdAt": "2026-05-05T10:30:00Z",
        "author": {
          "userId": 3,
          "nickname": "旅行测试三号"
        }
      }
    ]
  }
}
```

- **补充约定**:
  - 已登录时，排序规则为：先按当前用户 `tag` 与游记作者 `tag` 的匹配数量倒序；若匹配数量相同，再按 `likeCount` 倒序；若仍相同，再按 `createdAt desc, id desc` 稳定排序。
  - 未登录时，排序规则为：按 `likeCount` 倒序；若点赞数相同，再按 `createdAt desc, id desc` 稳定排序。
  - 客户端首次加载和向下滚动加载均应使用 `pageSize=20`。
  - 客户端下拉刷新应重新请求 `page=1&pageSize=20`，将未出现在当前本地列表中的条目前插到列表顶部，并用响应中的重叠条目更新本地点赞态等摘要字段。
  - 本接口返回摘要，不返回 `intro`、`outro` 或 `reviews`。
  - 未携带 `Authorization` 时，`likedByMe` 固定返回 `false`。
  - 发现页点击某一项后，应再调用 `GET /api/travel-notes/{noteId}` 获取整篇详情。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `page` / `pageSize` 非法，或 `pageSize > 50` |
| 401 | 传入了无效、过期或已注销的 `Authorization` token |
| 500 | 查询公开游记列表失败 |

#### 17. 获取当前登录用户游记列表

- **接口地址**: `GET /api/auth/me/travel-notes`
- **接口说明**: 返回当前登录用户已发布的游记摘要列表，用于个人主页游记列表展示。
- **请求头**:
  - `Authorization: <token>`
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| page | int | 否 | 1 | 页码，从 `1` 开始 |
| pageSize | int | 否 | 10 | 每页数量，上限 `50` |

- **请求示例**:

```http
GET /api/auth/me/travel-notes?page=1&pageSize=10
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "page": 1,
    "pageSize": 10,
    "total": 2,
    "items": [
      {
        "id": 3001,
        "title": "北京一日慢行：从校门到长城再到院落",
        "coverImage": "/comment-img/20260506182000-10001-1.jpg",
        "spotCount": 2,
        "likeCount": 5,
        "likedByMe": true,
        "createdAt": "2026-05-06T18:20:00Z"
      },
      {
        "id": 2998,
        "title": "苏州园林半日线：先走水边再看厅堂",
        "coverImage": "/comment-img/20260505101200-10001-1.jpg",
        "spotCount": 3,
        "likeCount": 2,
        "likedByMe": false,
        "createdAt": "2026-05-05T10:12:00Z"
      }
    ]
  }
}
```

- **补充约定**:
  - 列表按 `createdAt desc` 排序，对应数据库索引 `idx_travel_note_user_created (user_id, created_at)`。
  - 本接口返回摘要，不返回 `intro`、`outro` 或 `reviews`；前端点击某一项后，应再调用游记详情接口获取完整连贯正文。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `page` / `pageSize` 非法，或 `pageSize > 50` |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 查询游记列表失败 |

#### 获取当前用户点赞的游记列表

- **接口地址**: `GET /api/auth/me/liked-travel-notes`
- **接口说明**: 返回当前登录用户点赞过的游记摘要列表，用于个人主页"我的点赞"展示。
- **请求头**:
  - `Authorization: <token>`
- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| page | int | 否 | 1 | 页码，从 `1` 开始 |
| pageSize | int | 否 | 10 | 每页数量，上限 `50` |

- **请求示例**:

```http
GET /api/auth/me/liked-travel-notes?page=1&pageSize=10
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "page": 1,
    "pageSize": 10,
    "total": 3,
    "items": [
      {
        "id": 3001,
        "title": "北京一日慢行：从校门到长城再到院落",
        "coverImage": "/comment-img/20260506182000-10001-1.jpg",
        "spotCount": 2,
        "likeCount": 5,
        "likedByMe": true,
        "createdAt": "2026-05-06T18:20:00Z",
        "author": {
          "userId": 10001,
          "nickname": "用户13800138000"
        }
      }
    ]
  }
}
```

- **补充约定**:
  - 列表按点赞时间倒序排列。
  - 本接口返回摘要，不返回 `intro`、`outro` 或 `reviews`。
  - 响应中 `likedByMe` 固定为 `true`。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `page` / `pageSize` 非法，或 `pageSize > 50` |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 500 | 查询点赞游记列表失败 |

#### 18. 获取游记详情

- **接口地址**: `GET /api/travel-notes/{noteId}`
- **接口说明**: 返回单篇游记的完整攻略内容。个人主页查看整文、景点公共点评区回跳整文，都使用本接口。该接口允许匿名访问；若请求头中携带有效 token，则会额外返回当前用户对应的 `likedByMe` 状态。
- **请求头**:
  - `Authorization: <token>`（可选）
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| noteId | int | 是 | 游记 id |

- **请求示例**:

```http
GET /api/travel-notes/3001
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 3001,
    "author": {
      "userId": 10001,
      "nickname": "用户13800138000"
    },
    "title": "北京一日慢行：从校门到长城再到院落",
    "coverImage": "/comment-img/20260506182000-10001-1.jpg",
    "intro": "这篇攻略按真实行走顺序写，从早晨的校门开始，中午转去山脊，傍晚再把节奏收回院落。",
    "outro": "整条路线不长，但节奏完整，适合第一次来北京想把层次走出来的人。",
    "createdAt": "2026-05-06T18:20:00Z",
    "likeCount": 5,
    "likedByMe": true,
    "reviews": [
      {
        "id": 9001,
        "spotId": 101,
        "spotName": "北京邮电大学",
        "score": 4,
        "content": "第一段只写校门这一站，适合把路线开场和当天节奏先交代清楚。",
        "images": [
          "/comment-img/20260506182001-10001-1.jpg"
        ],
        "displayOrder": 1,
        "createdAt": "2026-05-06T18:20:00Z",
        "updatedAt": "2026-05-06T18:20:00Z"
      },
      {
        "id": 9002,
        "spotId": 102,
        "spotName": "八达岭长城",
        "score": 5,
        "content": "第二段单独写长城，把坡度、风和远景拆出来写，不和别的景点混段。",
        "images": [
          "/comment-img/20260506182002-10001-1.jpg",
          "/comment-img/20260506182002-10001-2.jpg"
        ],
        "displayOrder": 2,
        "createdAt": "2026-05-06T18:20:00Z",
        "updatedAt": "2026-05-06T18:20:00Z"
      }
    ]
  }
}
```

- **补充约定**:
  - 服务端需按 `reviews[].displayOrder asc` 返回段落，保证整篇游记在个人主页和公共跳转页都保持同一阅读顺序。
  - `reviews[]` 中每一段都只对应一个景点，因此前端可以直接按段渲染“景点标题 + 评分 + 文本 + 图片”。
  - 未携带 `Authorization` 时，`likedByMe` 固定返回 `false`。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `noteId` 非正整数 |
| 401 | 传入了无效、过期或已注销的 `Authorization` token |
| 404 | `noteId` 不存在 |
| 500 | 查询游记详情失败 |

#### 19. 点赞游记

- **接口地址**: `POST /api/travel-notes/{noteId}/likes`
- **接口说明**: 为指定游记点赞。接口幂等；若当前用户已经点过赞，再次调用仍返回成功和当前最新点赞状态。
- **请求头**:
  - `Authorization: <token>`
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| noteId | int | 是 | 游记 id |

- **请求示例**:

```http
POST /api/travel-notes/3001/likes
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "noteId": 3001,
    "likeCount": 6,
    "likedByMe": true
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `noteId` 非正整数 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 404 | `noteId` 不存在 |
| 500 | 点赞失败 |

#### 20. 取消点赞游记

- **接口地址**: `DELETE /api/travel-notes/{noteId}/likes`
- **接口说明**: 取消对指定游记的点赞。接口幂等；若当前用户原本未点赞，再次调用仍返回成功和当前最新点赞状态。
- **请求头**:
  - `Authorization: <token>`
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| noteId | int | 是 | 游记 id |

- **请求示例**:

```http
DELETE /api/travel-notes/3001/likes
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "noteId": 3001,
    "likeCount": 5,
    "likedByMe": false
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `noteId` 非正整数 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 404 | `noteId` 不存在 |
| 500 | 取消点赞失败 |

#### 21. 获取景点公共点评区列表

- **接口地址**: `GET /api/spots/{spotId}/reviews`
- **接口说明**: 返回某个景点公共点评区内的游记拆分段落列表。每一项都对应某篇游记里该景点的唯一段落，并携带回跳整篇攻略所需信息。
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| spotId | int | 是 | 景点 id |

- **请求参数**:

| 参数名 | 类型 | 必填 | 默认值 | 说明 |
|--------|------|------|--------|------|
| page | int | 否 | 1 | 页码，从 `1` 开始 |
| pageSize | int | 否 | 10 | 每页数量，上限 `50` |

- **请求示例**:

```http
GET /api/spots/102/reviews?page=1&pageSize=10
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "spotId": 102,
    "page": 1,
    "pageSize": 10,
    "total": 1,
    "items": [
      {
        "id": 9002,
        "travelNoteId": 3001,
        "travelNoteTitle": "北京一日慢行：从校门到长城再到院落",
        "travelNoteCoverImage": "/comment-img/20260506182000-10001-1.jpg",
        "author": {
          "userId": 10001,
          "nickname": "用户13800138000"
        },
        "score": 5,
        "content": "第二段单独写长城，把坡度、风和远景拆出来写，不和别的景点混段。",
        "images": [
          "/comment-img/20260506182002-10001-1.jpg",
          "/comment-img/20260506182002-10001-2.jpg"
        ],
        "displayOrder": 2,
        "createdAt": "2026-05-06T18:20:00Z"
      }
    ]
  }
}
```

- **补充约定**:
  - 该接口的数据源就是 `SpotReview`；同一 `travelNoteId + spotId` 在数据库中唯一，因此同一篇游记在某景点公共点评区至多出现一次。
  - 前端点击公共点评区某一项时，应使用返回的 `travelNoteId` 跳转 `/api/travel-notes/{noteId}` 对应整篇攻略页；如需在整篇内定位具体段落，可结合返回的 `id` 或 `displayOrder` 在前端本地滚动定位。
  - 列表按 `createdAt desc` 排序，对应数据库索引 `idx_spot_review_spot_created (spot_id, created_at)`。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `spotId`、`page` 或 `pageSize` 非法，或 `pageSize > 50` |
| 404 | `spotId` 不存在 |
| 500 | 查询景点公共点评区失败 |

#### 22. 删除当前登录用户游记

- **接口地址**: `DELETE /api/auth/me/travel-notes/{noteId}`
- **接口说明**: 删除当前登录用户自己发布的一篇游记。删除为真删除，会同时删除该游记下全部景点段落。
- **请求头**:
  - `Authorization: <token>`
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| noteId | int | 是 | 要删除的游记 id |

- **请求示例**:

```http
DELETE /api/auth/me/travel-notes/3001
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 3001,
    "deleted": true
  }
}
```

- **补充约定**:
  - 服务端删除 `TravelNote` 后，应依赖外键级联一并删除其全部 `SpotReview`。
  - 删除成功后，个人主页游记列表和对应景点公共点评区都不应再出现该游记内容。
  - 本接口不提供软删除、撤销删除或回收站语义。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `noteId` 非正整数 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 404 | `noteId` 不存在，或该游记不属于当前用户 |
| 500 | 删除游记失败 |

### 行程模块

本模块用于保存景区/校园内部参观点顺序，和实时导航解耦。`Trip.spotId` 绑定外层 `Navigation.id`，`TripStop.internalPointId` 保存该景区 OSM 内部点位 ID。

#### 23. 创建我的行程

- **接口地址**: `POST /api/auth/me/trips`
- **请求头**: `Authorization: <token>`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| title | string | 是 | 行程标题，最大 100 字符 |
| spotId | number | 否 | 外层景区/校园 ID；当使用 `segments` 时可省略，自动取第一段 |
| spotName | string | 否 | 外层景区/校园名称；当使用 `segments` 时可省略 |
| source | string | 是 | `navigation` 或 `manual` |
| strategy | string | 否 | `distance` / `time` / `transport` |
| totalDistance | number | 否 | 路线总距离，单位米 |
| totalDuration | number | 否 | 路线总耗时，单位秒 |
| stops | object[] | 否 | 单景区模式的内部参观点；与 `segments` 二选一 |
| segments | object[] | 否 | 多景区段模式；与 `stops` 二选一 |

**单景区模式**：提供顶层 `spotId` + `spotName` + `stops[]`，自动创建一个 `displayOrder=1` 的段。

**多景区段模式**：提供 `segments[]`，每段包含独立的 `spotId`、`spotName`、`displayOrder` 和 `stops[]`。

`stops[]` 字段：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| internalPointId | int | 是 | 内部点位 OSM 元素 ID |
| internalPointName | string | 是 | 内部点位名称，最大 100 字符 |
| displayOrder | int | 是 | 站点顺序，从 `1` 开始 |

`segments[]` 字段：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| spotId | int | 是 | 景区 ID |
| spotName | string | 是 | 景区名称，最大 100 字符 |
| displayOrder | int | 是 | 段顺序，从 `1` 开始，不可重复 |
| stops | object[] | 否 | 该段内的参观点列表 |

- **请求示例**（多景区段模式）:

```json
POST /api/auth/me/trips
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "title": "北京两日游",
  "source": "manual",
  "segments": [
    {
      "spotId": 23,
      "spotName": "颐和园",
      "displayOrder": 1,
      "stops": [
        { "internalPointId": 1001, "internalPointName": "东宫门", "displayOrder": 1 },
        { "internalPointId": 1002, "internalPointName": "长廊", "displayOrder": 2 }
      ]
    },
    {
      "spotId": 169,
      "spotName": "北京大学",
      "displayOrder": 2,
      "stops": [
        { "internalPointId": 2001, "internalPointName": "西门", "displayOrder": 1 }
      ]
    }
  ]
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | 缺少必填字段、`stops` 和 `segments` 均未提供、`displayOrder` 重复、行程点重复 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 404 | `spotId` 或 `internalPointId` 不存在 |

#### 24. 查询我的行程列表

- **接口地址**: `GET /api/auth/me/trips?page=1&pageSize=10`
- **请求头**: `Authorization: <token>`
- **返回**: 分页行程摘要，包含 `stopCount`、`checkedInCount`、`status`、`source`、`strategy`、`totalDistance`、`totalDuration`。

#### 25. 查询行程详情

- **接口地址**: `GET /api/auth/me/trips/{tripId}`
- **请求头**: `Authorization: <token>`
- **返回**: 行程基础信息和按 `displayOrder` 排序的 `stops`。

#### 更新我的行程

- **接口地址**: `PATCH /api/auth/me/trips/{tripId}`
- **接口说明**: 更新已有行程的全部内容（标题、景区段、站点等）。请求体与创建行程相同，采用全量替换语义。
- **请求头**: `Authorization: <token>`
- **路径参数**:

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| tripId | int | 是 | 行程 ID |

- **请求体**: 与 `POST /api/auth/me/trips` 相同（参见第 23 节）。

- **请求示例**:

```json
PATCH /api/auth/me/trips/1001
Authorization: 828f2a4d-ec3d-4b59-aaef-623437ad58fb
{
  "title": "北京两日游（更新版）",
  "source": "manual",
  "segments": [
    {
      "spotId": 23,
      "spotName": "颐和园",
      "displayOrder": 1,
      "stops": [
        { "internalPointId": 1001, "internalPointName": "东宫门", "displayOrder": 1 },
        { "internalPointId": 1003, "internalPointName": "佛香阁", "displayOrder": 2 },
        { "internalPointId": 1002, "internalPointName": "长廊", "displayOrder": 3 }
      ]
    }
  ]
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | 缺少必填字段、`stops` 和 `segments` 均未提供、`displayOrder` 重复、行程点重复 |
| 401 | 未传 `Authorization`、token 无效、token 已过期或已注销 |
| 404 | 行程不存在、`spotId` 或 `internalPointId` 不存在 |

#### 26. 更新行程点打卡状态

- **接口地址**: `PATCH /api/auth/me/trips/{tripId}/stops/{stopId}`
- **请求头**: `Authorization: <token>`
- **请求体**:

```json
{ "checkedIn": true }
```

#### 27. 删除我的行程

- **接口地址**: `DELETE /api/auth/me/trips/{tripId}`
- **请求头**: `Authorization: <token>`

### AI 行程规划模块

本模块提供受限的 AI 行程规划能力：只接受行程规划类请求，拒绝回答其他问题；生成结果中的景区和小景点必须严格来自现有数据库。

#### 28. AI 行程规划

- **接口地址**: `POST /api/agent/plan`
- **请求头**: `Authorization: <token>`（可选）
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| message | string | 是 | 用户的行程规划需求描述（1-500 字符） |

- **返回字段**:

| 字段 | 类型 | 说明 |
|------|------|------|
| isTripPlan | boolean | 是否为行程规划请求。非规划类请求返回 `false` |
| message | string | 给用户的回复文本 |
| draft | object\|null | 行程草稿，仅当 `isTripPlan=true` 时有值 |

`draft` 结构：

| 字段 | 类型 | 说明 |
|------|------|------|
| title | string | 行程标题 |
| summary | string | 简短行程说明 |
| segments | object[] | 行程段列表 |

`draft.segments[]` 结构：

| 字段 | 类型 | 说明 |
|------|------|------|
| spotId | number | 景区 ID（来自 Navigation 表） |
| spotName | string | 景区名称 |
| displayOrder | number | 段排序，从 1 开始 |
| stops | object[] | 小景点列表 |

`draft.segments[].stops[]` 结构：

| 字段 | 类型 | 说明 |
|------|------|------|
| internalPointId | number | 小景点 OSM 元素 ID |
| internalPointName | string | 小景点名称 |
| displayOrder | number | 段内排序，从 1 开始 |

- **服务端校验**：
  - 景区 ID 必须存在于 Navigation 表
  - 小景点 ID 必须存在于对应景区的 `Database/json/{spot_id}.json`
  - 不合法的实体会被自动跳过并返回警告

- **错误码**：

| code | 场景 |
|------|------|
| 422 | 请求体校验失败（message 为空或超过 500 字符） |
| 502 | 行程规划服务异常（LLM 调用失败等） |

#### 29. 语音转文字

- **接口地址**: `POST /api/agent/transcribe`
- **接口说明**: 将用户录制的语音音频转换为文字。支持常见音频格式，音频时长上限 15 秒。用于 AI 助手语音输入场景。
- **请求头**:
  - `Authorization: <token>`（可选）
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| audioBase64 | string | 是 | 音频文件的 Base64 编码 |
| mimeType | string | 是 | 音频 MIME 类型，最大 120 字符（如 `audio/wav`、`audio/mp3`） |
| durationMs | int | 是 | 音频时长，单位毫秒，范围 `(0, 15000]` |

- **请求示例**:

```json
POST /api/agent/transcribe
{
  "audioBase64": "UklGRi...",
  "mimeType": "audio/wav",
  "durationMs": 5000
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "text": "我想去颐和园和故宫，帮我规划一下路线"
  }
}
```

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `audioBase64` 为空、`mimeType` 为空或超长、`durationMs` 超出范围 |
| 502 | 语音识别服务未配置或调用失败 |

#### 30. AI 导航意图解析

- **接口地址**: `POST /api/agent/navigate`
- **接口说明**: 解析用户的自然语言导航请求，提取出发地、目的地和途经点，返回结构化的导航意图。用于语音或文字输入导航场景。当未提供 `currentSpotName` 时，AI 会根据消息内容推断景区。
- **请求头**:
  - `Authorization: <token>`（可选）
  - `Content-Type: application/json`
- **请求体字段**:

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| message | string | 是 | 用户的导航需求描述，最大 240 字符 |
| currentSpotName | string | 否 | 当前所在景区名称，用于限定导航范围 |

- **请求示例**:

```json
POST /api/agent/navigate
{
  "message": "从东宫门出发，经过长廊，到佛香阁",
  "currentSpotName": "颐和园"
}
```

- **响应示例**:

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "spotId": 23,
    "spotName": "颐和园",
    "origin": {
      "id": 1001,
      "name": "东宫门"
    },
    "destination": {
      "id": 1005,
      "name": "佛香阁"
    },
    "waypoints": [
      {
        "id": 1002,
        "name": "长廊"
      }
    ]
  }
}
```

- **响应字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| spotId | int | 识别出的景区 ID |
| spotName | string | 识别出的景区名称 |
| origin | object\|null | 出发地，含 `id`（OSM 元素 ID）和 `name`；未识别时为 `null` |
| destination | object | 目的地，含 `id` 和 `name` |
| waypoints | object[] | 途经点列表，每项含 `id` 和 `name`；无途经点时为空数组 |

- **备注**:
  - 返回的 `origin`、`destination`、`waypoints` 中的 `id` 均为该景区 OSM 数据中的元素 ID，可直接用于 `/api/route/outdoor` 接口。
  - 当 `origin` 为 `null` 时，前端可提示用户先定位当前位置或手动选择出发点。

- **错误码**:

| code | 触发条件 |
|------|----------|
| 400 | `message` 为空或超过 240 字符 |
| 502 | 导航识别服务未配置或调用失败 |
