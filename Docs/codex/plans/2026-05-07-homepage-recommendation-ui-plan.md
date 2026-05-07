## Goal

- 调整首页为移动端首屏优先布局，加入“景区推荐榜”，并按最终确认的首页结构完成真实 UI 改造。

## Scope

- 压缩首页 Hero、快捷入口和 AI 区块高度。
- 保留热点榜，新增带景区 tag 的推荐榜 UI。
- 将首页下半区改为上下双榜结构。
- 去掉 AI 区两个快捷提示词，只保留紧凑主入口。
- 热点榜与推荐榜右上角统一使用“更多”。
- 更新 `Docs/codex/current-state.md` 与 `Docs/codex/handoff-log.md`。

## Non-Goals

- 不接个性化推荐后端接口。
- 不修改首页之外的页面路由和业务流程。
- 不改动底部 tabbar 的信息架构。

## Current Facts And Constraints

- 首页路由页位于 `Frontend/src/pages/index/index.vue`，当前负责热门榜数据编排和各入口跳转。
- 现有首页组件包括 `HomeHeroPanel.vue`、`HomeActionMosaic.vue`、`HomeHotRankingPreview.vue`、`HomeAiDock.vue`。
- 用户最终确认的方向是移动端优先、首屏尽量不滚动、两榜采用上下结构。
- 顶部三个快捷入口需要比当前更小。
- 推荐榜当前只做 UI，因此推荐数据可以先使用本地静态展示模型。
- 设计讨论中产生的浏览器草稿不再作为事实来源，以本计划中的确认项为准。

## Execution Phases

1. 收紧首页 Hero、快捷入口和 AI 区块高度，移除 AI 快捷提示词。
2. 新增推荐榜组件与静态推荐展示模型，补上 tag 展示。
3. 调整热点榜样式与首页编排，使热点榜和推荐榜为上下结构，右上角统一为“更多”。
4. 运行前端构建验证，并更新状态与 handoff。

## Verification Checklist

- `npm run build:h5`
- 人工检查首页组件在代码层面的高度是否明显收紧，榜单为上下结构，推荐榜包含 tag
- 人工检查 AI 区已移除两个快捷提示词，三个快捷入口尺寸比旧版更紧凑

## Handoff Notes

- 后续如果要接入真实推荐接口，优先替换首页路由页中的静态推荐模型，不必重写推荐榜组件结构。
- 如果首屏在真机上仍超高，继续优先压缩 `HomeHeroPanel` 和 `HomeAiDock`，避免先删减榜单信息。
