## Goal

- 将首页热点榜和推荐榜改为横向滑动切换，避免首页需要上下滑动才能查看两个榜单。

## Scope

- 仅调整首页双榜布局和相关样式。
- 使用横向滑动区域承载热点榜与推荐榜，保留相邻卡片露出提示。
- 首页固定在手机视口内展示，保留底部 tabbar、AI 行程助手、快捷入口和 Hero。
- 保持现有榜单组件 props/emits、数据加载、榜单数量、“更多/重试”交互和登录态显示规则不变。
- 更新 `Docs/codex/current-state.md` 与 `Docs/codex/handoff-log.md`。

## Non-Goals

- 不新增或删除首页功能入口。
- 不改接口、推荐/热点榜算法、路由跳转或登录逻辑。
- 不新增依赖。
- 按用户要求，本轮不再执行构建。

## Current Facts And Constraints

- 首页路由为 `Frontend/src/pages/index/index.vue`，当前将热点榜和推荐榜上下排列。
- 热点榜组件为 `HomeHotRankingPreview.vue`，推荐榜组件为 `HomeRecommendationPreview.vue`。
- 推荐榜沿用当前逻辑：只有 `currentUser` 存在时展示。
- 上一轮为了可读性放大了字号并放开纵向滚动；本轮用户明确要求通过左右滑动保证首页无需上下滑动查看内容。

## Execution Phases

1. 在首页路由中用横向 `scroll-view` 包住热点榜和推荐榜。
2. 调整首页容器回到固定视口，横向榜单区域可左右滑动但页面本身不纵向滚动。
3. 收紧双榜卡片内部高度、图片和行间距，保证卡片适合首页首屏。
4. 做代码级检查和 diff 检查，不执行构建。
5. 更新 current-state 与 handoff 日志。

## Verification Checklist

- 代码检查确认双榜位于同一个横向滑动容器内。
- 代码检查确认首页容器不再纵向滚动。
- `git diff --stat`
- 不运行构建。

## Handoff Notes

- 若后续真机仍超出首屏，优先继续压缩 `HomeHeroPanel`、`HomeActionMosaic` 和双榜行高，不要删除功能入口。
- 如果需要更接近原生分页吸附，可后续把横向 `scroll-view` 替换为 uni-app `swiper`，但那会减少相邻卡片露出效果。
