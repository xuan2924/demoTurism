## Current State

- task: `global scrollbar hiding`
- state: `done`
- owner: `Codex`
- updated_at: `2026-05-07 22:05:00 +08:00`

### Notes

- 在 `Frontend/src/App.vue` 增加了全局隐藏可见滚动条样式，覆盖 H5 容器和 WebKit/Firefox 滚动条表现。
- 已给项目内所有 `scroll-view` 补充 `show-scrollbar="false"`，覆盖微信小程序等组件自绘滚动条场景。
- 现有页面滚动、下拉刷新和触底加载逻辑未变，仅隐藏可见滚动条。
- 已通过 `npm run build:h5` 和 `npm run build:mp-weixin` 验证。

### Plan

- `Docs/codex/plans/2026-05-07-diary-recommendation-feed-plan.md`
