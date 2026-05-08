# 景区详情页 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:executing-plans` or equivalent step-by-step execution. Keep `Docs/codex/current-state.md` and `Docs/codex/handoff-log.md` updated after each meaningful cycle.

**Goal:** 按用户草图构建景区详情页：顶部固定景区区域地图且禁止自由拖动，下方展示景区图片、名称、标签、评分/评论数，并提供可滚动评论区。

**Architecture:** 后端新增一个只读景区详情聚合接口，复用现有 `Navigation` 表、景点图片接口、OSM 接口和景点公共点评区接口。前端新增 `pages/spot/detail` 路由，页面只负责数据编排；地图、摘要卡、评论流拆成 focused components；数据加载放入 `utils/spot-api.ts` 和 `composables/useSpotDetail.ts`。

**Tech Stack:** FastAPI + SQLAlchemy async + pytest/httpx；uni-app + Vue 3 Composition API + `<script setup lang="ts">` + Leaflet（H5/APP）+ Vite build verification。

---

## State

- task: `scenic spot detail page`
- state: `planned`
- owner: `Codex`
- updated_at: `2026-05-08`

## Scope

- 写入 `Docs/api-spec.md` 的景区详情接口文档。
- 后端新增 `GET /api/spots/{spotId}/detail`。
- 后端测试覆盖成功、404、参数非法/非正数场景。
- 前端新增景区详情页 UI，与草图结构一致但采用更完整的移动端视觉设计。
- 前端复用现有 `GET /api/spots/osm?name=...` 渲染地图，地图区域禁用拖拽、滚轮缩放、双击缩放、键盘操作。
- 前端复用现有 `GET /api/spots/{spotId}/reviews` 加载评论，评论区支持分页加载。
- 从热门榜/推荐榜卡片进入景区详情页。

## Non-goals

- 不改数据库结构，不新增景区字段。
- 不实现真实地图瓦片离线缓存。
- 不改游记发布、点赞、删除等既有流程。
- 不把景点选择页的 picker 行为改成详情入口；该页面仍服务导航/游记选择场景。
- 不新增前端测试框架；本轮前端验证以 TypeScript/Vite 构建和必要手动 H5 检查为准。

## Current Facts And Constraints

- 仓库未发现本地 `AGENTS.md` 文件；本计划遵守用户在会话中提供的全局工作流。
- 可复用文档结构：`Docs/codex/plans/`、`Docs/codex/current-state.md`、`Docs/codex/handoff-log.md`。
- `Navigation` 表已有 `id`、`name`、`initial`、`rating_avg`、`rating_count`、`tag`、`description`。
- `Backend/routers/spots.py` 已有 `/osm`、`/hot`、`/recommend`、`/all`、`/{spot_id}/image`、`/nearest`。
- `Backend/routers/travel_notes.py` 已有 `GET /api/spots/{spot_id}/reviews`，可直接作为详情页评论区数据源。
- `Frontend/src/utils/spot-api.ts` 已有 `getSpotImageUrl`、热门/推荐榜接口类型，适合扩展详情和评论 API。
- `Frontend/src/utils/osm-api.ts` + `osm-render.ts` 已能拉取并渲染 OSM；详情页地图应封装成只读地图组件，避免复制导航页大段路径规划逻辑。
- 当前前端工程没有 `test` 脚本；可运行验证命令为 `npm run build:h5`。
- 本项目后续 Python 相关命令统一使用 `trip` conda 环境执行，即优先采用 `conda run -n trip python ...` / `conda run -n trip pytest ...`。

## API Contract

### New endpoint

`GET /api/spots/{spotId}/detail`

Path params:

| name | type | required | note |
| --- | --- | --- | --- |
| `spotId` | int | yes | `Navigation.id`，必须为正整数 |

Response:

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

Errors:

| code | trigger |
| --- | --- |
| 400 | `spotId` 非正整数或类型非法 |
| 404 | 景区不存在 |
| 500 | 查询失败 |

Frontend companion calls:

- `GET /api/spots/osm?name={data.name}` for static region map.
- `GET /api/spots/{spotId}/reviews?page=1&pageSize=10` for public comments.
- `GET /api/spots/{spotId}/image` for cover image, also returned as relative `imageUrl` for convenience.

## Component Map

- `Frontend/src/pages/spot/detail.vue`
  - Responsibility: route-level composition, route param parsing, orchestrating `useSpotDetail`, back navigation, load-more trigger.
  - Inputs: query `spotId`; optional `name` fallback only for display while loading.
  - Emits: none.

- `Frontend/src/composables/useSpotDetail.ts`
  - Responsibility: load spot detail, OSM, and paged reviews; expose readonly state and explicit actions.
  - State: `spot`, `reviews`, `isLoading`, `mapLoading`, `reviewLoading`, `errorMessage`, `hasMoreReviews`.
  - Actions: `loadDetail(spotId)`, `loadNextReviews()`, `reload()`.

- `Frontend/src/components/spot/SpotStaticMap.vue`
  - Responsibility: render the top map area for one spot and keep it static/non-draggable.
  - Props: `spotName: string`, `osm: OverpassJson | null`, `loading: boolean`, `errorMessage?: string`.
  - Behavior: H5/APP uses Leaflet with all map interactions disabled; non-H5 uses styled texture fallback.

- `Frontend/src/components/spot/SpotSummaryCard.vue`
  - Responsibility: render scenic image, name, tags, score and rating count as the “景区图片 + 详情摘要” section from sketch.
  - Props: `spot: SpotDetail`.
  - Emits: `preview-image` when cover clicked.

- `Frontend/src/components/spot/SpotReviewFeed.vue`
  - Responsibility: render scrollable public review stream and empty/loading/load-more states.
  - Props: `items: SpotReviewItem[]`, `loading: boolean`, `hasMore: boolean`.
  - Emits: `load-more`, `open-note`.

- `Frontend/src/components/spot/SpotReviewCard.vue`
  - Responsibility: render one user avatar/name/score/content/images block from sketch.
  - Props: `review: SpotReviewItem`.
  - Emits: `open-note`, `preview-image`.

## Files To Touch

API docs:

- Modify: `Docs/api-spec.md`

Backend:

- Modify: `Backend/crud/navigation.py`
- Modify: `Backend/routers/spots.py`
- Modify: `Backend/test/test_spots_api.py`

Frontend:

- Modify: `Frontend/src/pages.json`
- Modify: `Frontend/src/utils/spot-api.ts`
- Create: `Frontend/src/composables/useSpotDetail.ts`
- Create: `Frontend/src/pages/spot/detail.vue`
- Create: `Frontend/src/components/spot/SpotStaticMap.vue`
- Create: `Frontend/src/components/spot/SpotSummaryCard.vue`
- Create: `Frontend/src/components/spot/SpotReviewFeed.vue`
- Create: `Frontend/src/components/spot/SpotReviewCard.vue`
- Modify: `Frontend/src/components/hot-ranking/HotRankingCard.vue`
- Modify: `Frontend/src/components/recommendation-ranking/RecommendationRankingCard.vue`
- Modify: `Frontend/src/pages/index/hot-ranking.vue`
- Modify: `Frontend/src/pages/index/recommendation-ranking.vue`

State tracking:

- Modify: `Docs/codex/current-state.md`
- Append: `Docs/codex/handoff-log.md`

## Execution Phases

### Phase 1: API Documentation

1. Add `GET /api/spots/{spotId}/detail` section under 景点地图模块 in `Docs/api-spec.md` near image/reviews related endpoints.
2. Include response fields, error codes, frontend usage notes, and relationship to existing OSM/reviews/image endpoints.
3. Verification: run `rg -n "spots/\{spotId\}/detail|SpotDetail|imageUrl" Docs/api-spec.md`.

### Phase 2: Backend Test And Implementation

TDD note: write the route/helper tests before production code, run them to confirm RED, then implement. This preserves the requested backend phase while making the behavior testable.

1. Add helper test in `Backend/test/test_spots_api.py`:

```python
@pytest.mark.asyncio
async def test_spot_detail_returns_metadata():
    row = {
        "id": 23,
        "name": "颐和园",
        "initial": "Y",
        "description": "皇家园林",
        "tags": ["自然风光", "摄影出片"],
        "ratingAvg": 4.9,
        "ratingCount": 12840,
        "imageUrl": "/api/spots/23/image",
    }
    with patch("Backend.routers.spots.get_spot_detail", return_value=row):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/api/spots/23/detail")
    assert resp.status_code == 200
    assert resp.json()["data"] == row
```

2. Add 404 route test where mocked `get_spot_detail` returns `None`.
3. Add non-positive `spotId` test. If existing exception handler maps validation to `400`, assert `400`; otherwise adjust route to explicitly validate and return `400`.
4. Implement `get_spot_detail(db, spot_id)` in `Backend/crud/navigation.py`:
   - select `Navigation.id/name/initial/description/tag/rating_avg/rating_count` by id.
   - normalize `tag` to `tags: list[str]`.
   - convert decimals to float and count to int.
   - return `imageUrl: f"/api/spots/{spot_id}/image"`.
5. Add router handler in `Backend/routers/spots.py`:
   - `@router.get("/{spot_id}/detail")`.
   - `spot_id: int = Path(..., gt=0)` or explicit validation to match 400 convention.
   - raise `HTTPException(404, "景区不存在")` when helper returns `None`.
6. Verification:
   - `conda run -n trip python -m pytest Backend/test/test_spots_api.py -q`
   - If green, run broader backend smoke: `conda run -n trip python -m pytest Backend/test/test_home_api.py Backend/test/test_recommend.py Backend/test/test_spots_api.py Backend/test/test_travel_notes_api.py -q`

### Phase 3: Frontend Data Layer

1. Extend `Frontend/src/utils/spot-api.ts` with types:

```ts
export interface SpotDetail {
  id: number
  name: string
  initial: string
  description: string
  tags: string[]
  ratingAvg: number
  ratingCount: number
  imageUrl: string
}

export interface SpotReviewItem {
  id: number
  travelNoteId: number
  travelNoteTitle: string
  travelNoteCoverImage: string
  author: { userId: number; nickname: string }
  score: number
  content: string
  images: string[]
  displayOrder: number
  createdAt: string
}
```

2. Add `fetchSpotDetail(spotId: number): Promise<SpotDetail>` and `fetchSpotReviewsPage(spotId, page, pageSize)`.
3. Normalize relative media URLs through `buildApiUrl`, as `diary-note.ts` already does for `/comment-img/`.
4. Create `useSpotDetail.ts` with minimal source state and computed derived labels; expose explicit actions.
5. Verification: `cd Frontend; npm run build:h5` after components are added. Python-side verification in the same phase仍统一走 `trip` 环境。

### Phase 4: Frontend UI

Design direction: “地图年鉴 / field-guide card”。Use a refined topographic look: muted sage/stone background, ink-like serif display headings where the existing app allows, strong red/orange accent only for active score/comment affordances. Avoid generic blue-white cards except where existing ranking pages already establish the style.

1. Register `pages/spot/detail` in `Frontend/src/pages.json` with `navigationStyle: custom` and `backgroundColor: #E7ECE7`.
2. Implement `SpotStaticMap.vue`:
   - Fixed-height top area matching sketch.
   - Leaflet map uses existing `renderOsm`.
   - Disable `dragging`, `scrollWheelZoom`, `doubleClickZoom`, `boxZoom`, `keyboard`, `touchZoom`.
   - Fit bounds after rendering; no route markers.
   - Render loading/failed fallback text if OSM fails.
3. Implement `SpotSummaryCard.vue`:
   - Left scenic image, right name/tags/score/comment count per sketch.
   - Use `imageUrl` and `getSpotImageUrl` fallback.
4. Implement `SpotReviewCard.vue`:
   - Circular avatar fallback from nickname.
   - Name, score, content, 1-3 image grid.
   - Tap card opens full travel note detail via `/pages/diary/detail?noteId=...`.
5. Implement `SpotReviewFeed.vue`:
   - Independent `scroll-view` or page-level scroll section depending final layout.
   - Load-more button/state at bottom.
6. Implement `pages/spot/detail.vue`:
   - Top map outside the content scroll area, matching sketch.
   - Below map, `scroll-view` with summary card and review feed; full screen remains scrollable.
   - Back button, loading state, 404/error state.
7. Update ranking cards and pages:
   - Cards emit `open-detail` rather than internally navigate.
   - Ranking pages call `uni.navigateTo({ url: `/pages/spot/detail?spotId=${item.id}` })`.
8. Verification:
   - `cd Frontend; npm run build:h5`
   - Manual H5 check: detail page loads from hot ranking and recommendation ranking; map cannot be dragged; full page scrolls; comments load and images preview.

### Phase 5: Final Verification And Handoff

1. Run backend targeted tests in `trip` environment.
2. Run frontend H5 build.
3. Run `git diff --stat` and review changed files.
4. Update `Docs/codex/current-state.md` to `review` or `done` depending verification.
5. Append handoff entry with timestamp, task, state, files touched, verification, next step, blockers.

## Verification Checklist

- [ ] `Docs/api-spec.md` includes the new spot detail endpoint with response/error examples.
- [ ] `GET /api/spots/{spotId}/detail` returns normalized `tags`, numeric `ratingAvg`, numeric `ratingCount`, and `imageUrl`.
- [ ] Missing spot returns `404` with unified JSON envelope.
- [ ] Invalid/non-positive spot id returns the repository's agreed validation status with unified JSON envelope.
- [ ] `conda run -n trip python -m pytest Backend/test/test_spots_api.py -q` passes.
- [ ] Broader backend smoke tests pass or any unrelated failure is documented.
- [ ] Detail page route is registered in `pages.json`.
- [ ] Hot ranking and recommendation ranking can navigate to detail by `spotId`.
- [ ] Top map renders the target scenic region and cannot be freely dragged.
- [ ] Content below the map scrolls vertically across the full screen.
- [ ] Comments render avatar/name/score/content/images and support opening the full travel note.
- [ ] `cd Frontend; npm run build:h5` passes or blocker is recorded.

## Handoff Notes

- Prefer adding the backend endpoint before wiring the frontend to avoid frontend mock drift.
- Do not alter `GET /api/spots/all`; it is a lightweight picker/list endpoint used elsewhere.
- Keep `pages/spot/select.vue` picker behavior unchanged.
- If Leaflet static map has trouble sizing on first render, call `map.invalidateSize()` after `nextTick` and after OSM render.
- If H5 build fails because of uni conditional imports, mirror the conditional import style in `pages/navigation/outdoor.vue`.
- If comment images use `/comment-img/...`, normalize with `buildApiUrl`; if they are already `http(s)`, preserve them.
