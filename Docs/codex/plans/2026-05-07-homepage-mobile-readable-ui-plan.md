## Goal

- 重构首页 UI 的移动端可读性，让手机端用户能清楚阅读首页主要文字。

## Scope

- 仅调整首页及首页子组件的视觉样式、字号、间距、卡片密度和文本换行。
- 覆盖 Hero、三个快捷入口、热点榜、推荐榜、AI 行程助手和底部 tabbar。
- 保持现有组件 props/emits、路由跳转、数据加载、榜单数量和交互入口不变。
- 更新 `Docs/codex/current-state.md` 与 `Docs/codex/handoff-log.md`。

## Non-Goals

- 不新增、删除或重命名首页功能入口。
- 不改接口、数据模型、推荐/热点排序逻辑或登录逻辑。
- 不改首页以外页面的业务 UI。
- 不引入新的设计系统依赖。

## Current Facts And Constraints

- 项目是 Vue 3 + uni-app，首页路由位于 `Frontend/src/pages/index/index.vue`。
- 首页 UI 已拆分到 `Frontend/src/components/home/*`，路由页主要负责数据编排和事件跳转。
- 截图显示首页能完整塞入一屏，但大量正文、标签、辅助文字在手机端偏小。
- 需要在可读性和首页信息密度之间折中，优先提高中文标题、列表正文、按钮和 tabbar 的可读字号。

## Execution Phases

1. 调整首页容器：允许首页内容在手机端自然滚动，避免为了塞进一屏压缩字体。
2. 放大 Hero、快捷入口、榜单行、AI dock、tabbar 的关键字号，并同步增加触控区和行高。
3. 优化榜单预览的图片尺寸、文本换行和标签尺寸，避免放大后互相挤压或溢出。
4. 运行构建与浏览器截图验证，确认首页可渲染且移动视口文字清晰。
5. 更新 current-state 与 handoff 日志。

## Verification Checklist

- `npm run build:h5`
- H5 移动视口截图检查首页主要文字、按钮、榜单行和底部 tabbar 无明显重叠或截断。
- 代码检查确认只修改 UI 表现层，不改变功能入口和业务逻辑。

## Handoff Notes

- 如果后续真机仍觉得拥挤，优先继续放开首页滚动和增加榜单行高度，不要删除榜单或功能入口。
- 若需要兼顾更小屏幕，优先检查 `HomeActionMosaic.vue` 三列入口和两个榜单预览行的横向空间。
