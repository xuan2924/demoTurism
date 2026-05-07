## Goal

- 新增独立的“景区推荐榜”页面，界面整体仿照现有“景区热点榜”页面，仅替换标题/搜索文案，并将评分摘要区域改为 tag 展示。

## Scope

- 复用热点榜独立页的信息架构和搜索交互。
- 新增推荐榜卡片组件，版式对齐热点榜卡片。
- 新增推荐榜页面路由，并把首页推荐榜“更多”跳转到该页面。
- 使用静态推荐数据作为页面数据源。
- 更新 `Docs/codex/current-state.md` 与 `Docs/codex/handoff-log.md`。

## Non-Goals

- 不接个性化推荐后端接口。
- 不重做首页推荐榜预览区的整体结构。
- 不调整热点榜独立页的现有交互。

## Current Facts And Constraints

- 现有独立热点榜页位于 `Frontend/src/pages/index/hot-ranking.vue`，并使用 `Frontend/src/components/hot-ranking/HotRankingCard.vue`。
- 首页推荐榜目前只有首页预览组件，没有对应的独立页面。
- 用户明确要求“仿照热点榜界面，仅更换文案和 xx 分 / xx 条评分 为 tag”，且这是独立页面需求，不是首页块级需求。
- 推荐榜当前允许使用静态数据，因此可以先抽一个前端常量数据源。

## Execution Phases

1. 抽取推荐榜静态数据源，避免首页预览和独立页各写一份。
2. 新增推荐榜独立页和推荐榜卡片组件，版式对齐热点榜。
3. 将首页推荐榜“更多”接到新页面路由。
4. 运行前端构建验证，并更新状态与 handoff。

## Verification Checklist

- `npm run build:h5`
- 人工检查推荐榜独立页存在，标题/搜索文案已切换为推荐语义
- 人工检查推荐卡片的评分区已替换为 tag 展示

## Handoff Notes

- 后续若接真实推荐接口，优先替换静态推荐数据源，不必重写独立页结构。
- 如果后续需要统一热点榜与推荐榜卡片，可继续抽象共享卡片骨架组件。
