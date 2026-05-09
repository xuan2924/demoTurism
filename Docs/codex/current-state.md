## Current State

- task: `scenic spot detail page`
- state: `done`
- owner: `Codex`
- updated_at: `2026-05-08 10:44:11 +08:00`

### Notes

- 用户提供景区详情页草图，要求先计划，再按 API 文档 -> 后端 -> 测试 -> 前端 -> 测试执行。
- 已新增 `GET /api/spots/{spotId}/detail`，后端复用 `Navigation` 表，不改数据库结构。
- 前端已新增 `pages/spot/detail`，并拆分 `SpotStaticMap`、`SpotSummaryCard`、`SpotReviewFeed`、`SpotReviewCard` 和 `useSpotDetail`。
- 首页双榜预览行、热门榜页、推荐榜页现在都可跳转到景区详情页。
- 根据后续反馈，详情页视觉主题已从米绿切换为蓝色系，地图卡、摘要卡、评论卡、按钮和页面背景已统一换肤。
- 根据最新评论，详情摘要卡标题已改成苹方系并降低字重；左上地图标题仅降低字重，不改字体族。
- 景区标签现在会将“与当前登录用户兴趣标签命中”的项高亮成黄色。
- 地图聚焦逻辑已从“同名关系全量包围盒”改为“同名成员片段聚类后取主簇”，规避 OSM 关系里的远端异常成员，缩放更接近景区主体范围。
- 当前补充执行约束：小改动默认不尝试构建；只有涉及较大改动、跨模块联动或用户明确要求时，再额外跑前端构建/后端测试。
- 最新细调：顶部返回按钮与 `DETAIL` 胶囊已调浅并与标题错层；景区卡封面左下角首字母已移除；评论区副标题已删除；“评论已全部展示”已改为纯文字居中；景区名进一步放大；地图主簇选择已改为“命名优先后取更紧致簇”，用于避开 `spotId=1` 的混合校区数据。
- 最新补充：地图头部 `SCENIC REGION + 景区名` 已改为顶部居中；评论区副标题源码已确认删除，如页面仍显示旧文案，优先视为浏览器未刷新到最新前端产物。
- 最新补充：地图头部已进一步改为绝对定位，放到最顶上左右两个胶囊之间的中间位置。
- 最新补充：为消除标题与地图重叠，地图壳体已整体下移，给顶部居中标题留出净空。
- 已确认共享执行约束：后续 Python / pytest 命令统一使用 `trip` conda 环境，即 `conda run -n trip ...`。
- 已完成验证：
  - `conda run -n trip python -m pytest Backend/test/test_home_api.py Backend/test/test_recommend.py Backend/test/test_spots_api.py Backend/test/test_travel_notes_api.py -q`
  - `npm run build:h5`

### Plan

- `Docs/codex/plans/2026-05-08-scenic-spot-detail-page-plan.md`
