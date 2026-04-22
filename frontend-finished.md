1. 沿用 `uni.setStorageSync('selectedSpot', name)` 保存选中景点；并在 `Frontend/src/pages/navigation/outdoor.vue` 与 `Frontend/src/pages/navigation/indoor.vue` 中加入 `selectedSpotName` 变量，用于读取该景点名供后续逻辑使用。
2. 室外导航页（`Frontend/src/pages/navigation/outdoor.vue`）地图占位已替换为真实 Leaflet 地图，使用 OpenStreetMap 官方瓦片（`https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png`），通过 uni-app 条件编译仅在 H5 与 App 端生效，小程序端继续保留原 `.map-texture` 占位符。
3. 当 `selectedSpotName` 为空时，地图自动居中天安门（`39.9055, 116.3976`，zoom 15）；当 `selectedSpotName` 非空时，前端通过 `GET /api/spots/osm?name=...` 向后端请求该景点的 Overpass OSM JSON。
4. 新增 `Frontend/src/utils/osm-render.ts`，将 Overpass JSON 的 node / way / relation(multipolygon) 渲染为 Leaflet 的 `circleMarker` / `polyline` / `polygon`，并按 `highway` / `building` / `waterway` / `leisure` / `tourism` 等 tag 做简单分色，带 `name` 的要素附 `tooltip`。
5. 渲染后调用 `map.fitBounds(group.getBounds(), { padding: [24, 24], maxZoom: 18 })`，使整个景点范围显示在地图视窗中间，且略小于窗口边界。请求失败或数据无效时自动回退到天安门默认视图。
6. 后端接口契约已写入 `Docs/api-spec.md`，本次不涉及后端实现。