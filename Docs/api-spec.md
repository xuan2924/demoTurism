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
