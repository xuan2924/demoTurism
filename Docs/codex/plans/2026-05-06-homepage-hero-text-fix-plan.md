## Goal

- 修复首页 Hero 文案在窄屏下显示不全的问题，确保标题能完整展示。

## Scope

- 仅调整首页 Hero 组件的文案展示样式。
- 同步更新 `docs/codex` 状态与 handoff 记录。

## Non-Goals

- 不改首页信息结构、文案内容或交互逻辑。
- 不处理与 Hero 无关的布局问题。

## Current Facts And Constraints

- 首页 Hero 组件位于 `Frontend/src/components/home/HomeHeroPanel.vue`。
- 标题 `.hero-title` 当前设置了 `white-space: nowrap`，会导致长中文标题在窄屏下被截断。
- 需要保持现有视觉风格，不引入新的组件拆分或逻辑改造。

## Execution Phases

1. 调整 Hero 标题样式，允许多行换行并优化行高。
2. 本地运行前端构建验证没有样式编译问题。
3. 更新当前状态与 handoff 日志。

## Verification Checklist

- `npm run build:h5`
- 人工确认 Hero 长标题可在容器内换行显示

## Handoff Notes

- 如果构建通过但真机仍有裁切，下一步优先检查 `text` 组件在目标端的换行兼容性。
