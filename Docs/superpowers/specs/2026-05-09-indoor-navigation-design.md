# 室内导航功能设计

日期：2026-05-09

## 背景

当前项目已经完成室外导航主链路：前端可选择景点、选择起终点和途经点、调用 `/api/route/outdoor`，并在 H5/App 端用 Leaflet 渲染 OSM 地图和路线。室内导航页 `frontend/src/pages/navigation/indoor.vue` 目前仍是静态稿，尚未接入真实室内数据、路径算法和地图联动。

现有室内数据位于 `Data/indoor/indoor.json`，结构为：

- `nodes`：31 个室内点位，包含 `id`、`name`、`type`、`floor`、`longitude`、`latitude`、`connected_edges`。
- `edges`：35 条连边，包含 `id`、`start_node`、`end_node`、`distance`、`walk_speed`、`bike_speed`、`ebike_speed`。
- 当前楼层包括 `1L`、`2L`、`3L`。
- 跨楼层边通过电梯节点连接，例如 `1L电梯 -> 2L电梯`、`2L电梯 -> 3L电梯`、`1L电梯 -> 3L电梯`。

## 目标

第一版实现可联调、可演示、可继续扩展的室内导航：

1. 后端读取室内数据并计算路径。
2. 前端在 H5/App 端用 Leaflet 渲染室内点、边和路线。
3. 支持起点、终点和最多 5 个途经点。
4. 后端优化途经点访问顺序。
5. 支持楼层切换和跨楼层路线提示。
6. 小程序端保留降级展示，不强行接入 Leaflet。

## 非目标

第一版不实现以下能力：

- 室内实时定位。
- 多份真实建筑数据导入后台管理。
- 语音导航和 AI 自然语言路线修改。
- 完整无障碍路线策略，如只走直梯、避开扶梯等。
- 小程序端等价 Leaflet 地图体验。

## 总体方案

采用方案 A：复用室外导航模型，新增室内数据适配层。

后端新增室内图读取、建图和导航模块。接口结构尽量贴近 `/api/route/outdoor`，返回 `totalDistance`、`totalDuration`、`order`、`segments` 和 `steps`，让前端能复用现有导航页的数据处理方式。

前端将室内页从静态稿升级为真实数据页。页面保留室内/室外切换、楼层切换、路线输入面板和路线结果列表。地图区域在 H5/App 端渲染 Leaflet 室内图层，小程序端显示简化占位和路线列表。

接口按多建筑结构设计，但第一版只接入当前 `Data/indoor/indoor.json`，使用默认建筑。

## 后端设计

### 数据模型

后端读取 `Data/indoor/indoor.json` 后归一化为：

```json
{
  "buildingId": "default",
  "buildingName": "默认室内建筑",
  "floors": ["1L", "2L", "3L"],
  "nodes": [],
  "edges": []
}
```

节点保留原始字段，并在返回给前端时使用统一命名：

- `id`
- `name`
- `type`
- `floor`
- `lat`
- `lon`
- `connectedEdgeIds`

边保留：

- `id`
- `startNode`
- `endNode`
- `distance`
- `walkSpeed`
- `bikeSpeed`
- `ebikeSpeed`

### 接口

新增接口：

`GET /api/indoor/buildings`

返回可用室内建筑列表。第一版只返回一个默认建筑。

```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": "default",
      "name": "默认室内建筑",
      "floors": ["1L", "2L", "3L"]
    }
  ]
}
```

`GET /api/indoor/buildings/{buildingId}/map`

返回该建筑的室内地图数据，供前端渲染点线和选择列表。

`POST /api/route/indoor`

请求体：

```json
{
  "buildingId": "default",
  "origin": 1,
  "destination": 20,
  "waypoints": [5, 12],
  "strategy": "distance"
}
```

第一版 `strategy` 支持：

- `distance`：按总距离最短。
- `time`：按步行耗时最短。
- `transport`：暂时兼容为 `time`，接口可接收但前端不主动强调交通工具策略。

响应体：

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "totalDistance": 120,
    "totalDuration": 120,
    "order": [1, 5, 12, 20],
    "segments": [
      {
        "distance": 40,
        "duration": 40,
        "vehicle": "walk",
        "nodeIds": [1, 2, 4, 5],
        "steps": [
          {
            "type": "walk",
            "fromFloor": "1L",
            "toFloor": "1L",
            "nodeIds": [1, 2, 4, 5],
            "distance": 40,
            "duration": 40
          }
        ]
      }
    ]
  }
}
```

跨楼层步骤使用 `type: "elevator"`：

```json
{
  "type": "elevator",
  "fromFloor": "1L",
  "toFloor": "3L",
  "nodeIds": [0, 20],
  "distance": 0,
  "duration": 1
}
```

### 算法

建图规则：

- 每个 `node.id` 是图节点。
- 每条 `edge` 默认建立双向边。
- `distance` 直接使用 JSON 中的米数。
- `time` 使用 `distance / walk_speed`，当 `walk_speed <= 0` 时该边不可步行。
- 跨楼层边由端点楼层不同识别，不依赖距离阈值。

寻路规则：

- 单段路径使用 Dijkstra。
- 有途经点时，关键点为 `origin + waypoints + destination`。
- 对关键点两两预计算最短路。
- 枚举最多 5 个途经点的排列，选择总代价最小顺序。
- `order` 返回原始选择点的优化访问顺序。
- `segments[*].nodeIds` 返回真实路径节点序列。
- `steps` 按连续同楼层步行段和跨楼层电梯段拆分。

### 错误处理

后端统一使用现有响应 envelope：

- `400`：参数非法、途经点超过 5 个、strategy 非法。
- `404`：建筑不存在，或点位不属于该建筑。
- `422`：参数合法但无可行路径。
- `500`：室内数据读取失败或内部异常。

## 前端设计

### 页面结构

`frontend/src/pages/navigation/indoor.vue` 负责室内导航主页面：

- 顶部地图区域。
- `NavigationSceneSwitch` 切换室内/室外。
- 楼层切换控件，楼层来自接口返回。
- 底部规划面板：建筑名、起点、终点、途经点、策略。
- 路线汇总和路线列表。
- 底部导航 dock。

H5/App：

- 使用 Leaflet 渲染室内点、边、路线。
- 支持按当前楼层过滤显示。
- 当前楼层只显示该楼层相关路径，避免穿层直线。

小程序：

- 不加载 Leaflet。
- 显示 `.map-texture` 或简化室内占位。
- 保留路线输入、楼层切换和路线列表。

### 前端模块

新增 `frontend/src/utils/indoor-api.ts`：

- `requestIndoorBuildings()`
- `requestIndoorMap(buildingId)`
- `requestIndoorRoute(request)`
- `validateIndoorRouteRequest(request)`

新增 `frontend/src/utils/indoor-render.ts`：

- 建立节点、边索引。
- 渲染当前楼层普通边。
- 渲染当前楼层节点 marker。
- 渲染当前楼层路径高亮。
- 渲染起点、终点、途经点 marker。
- 根据可见图层执行 `fitBounds`。

新增或复用选择页：

- 优先新增 `pages/navigation/indoor-select.vue`，避免把 OSM 内部点选择和室内点选择混在一起。
- 支持搜索点名。
- 支持按楼层和类型分组。
- 支持历史选择。
- 回传 `{ id, name, role, index }`，保持和室外选择页一致。

### 交互

进入室内页：

1. 拉取建筑列表。
2. 选中默认建筑。
3. 拉取室内地图数据。
4. 默认楼层取第一个楼层，或取起点所在楼层。
5. 渲染室内地图。

选点：

- 点起点、终点或途经点进入室内点选择页。
- 选择后更新对应 `RoutePoint`。
- 起终点齐全后自动防抖请求路线。

路线结果：

- 总览展示距离和预计时间。
- 路线列表按 `segments` 和 `steps` 展示。
- 同楼层步行段显示 `A -> B · 20m · <1min`。
- 跨楼层段显示 `乘电梯 1L -> 3L`。
- 点击路线分段时切换到该分段相关楼层。

楼层切换：

- 用户可手动切换楼层。
- 地图只显示当前楼层的节点、边和路径片段。
- 跨楼层电梯节点在相关楼层都显示。

## 测试计划

后端测试：

- 加载默认室内建筑成功。
- 获取室内地图返回 floors、nodes、edges。
- 同楼层最短距离路径。
- 跨楼层路径经过电梯节点。
- 途经点访问顺序被优化。
- 起点等于终点。
- 非法 strategy 返回 `400`。
- 途经点超过 5 个返回 `400`。
- 点位不存在返回 `404`。
- 图不连通返回 `422`。

前端纯函数测试：

- 室内节点索引构建。
- 室内边按楼层过滤。
- 路线按楼层拆分。
- 跨楼层 step 文案生成。
- 请求校验函数覆盖空 buildingId、空 origin、空 destination、途经点超限。

联调验证：

- H5 端进入室内页后能看到默认建筑室内图。
- 楼层切换时点线正确过滤。
- 起点、终点、途经点选择后能得到路线。
- 路线高亮能跟随楼层切换。
- 跨楼层路线列表显示电梯提示。
- 小程序端不因 Leaflet 依赖报错。

## 实施顺序

1. 后端新增室内数据加载和算法测试。
2. 实现室内图构建、Dijkstra 和途经点优化。
3. 新增 `/api/indoor/buildings`、`/api/indoor/buildings/{buildingId}/map`、`/api/route/indoor`。
4. 前端新增 indoor API 和纯函数测试。
5. 前端新增室内选择页。
6. 改造室内导航页接入真实数据。
7. 实现 Leaflet 室内渲染和楼层过滤。
8. 执行后端测试、前端构建和 H5 联调。

## 待确认事项

第一版采用默认建筑名“默认室内建筑”。后续如果需要在 UI 中展示真实建筑名称，可以在 `Data/indoor` 增加建筑元数据文件，或将 `indoor.json` 扩展为包含 `building` 字段的结构。
