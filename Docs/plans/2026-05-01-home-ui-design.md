# 首页 UI 重构设计

日期：2026-05-01

## 目标

把首页从单一静态卡片页重构为“旅行中控台”：

- 保留现有业务入口：附近、美食、日记、热门榜、个人中心。
- 强化首页在 PRD 中的定位：搜索/AI 入口、场景模板、推荐内容总览。
- 让路由页只负责数据编排与导航，展示块拆到独立 Vue 组件。

## 视觉方向

主题采用“Editorial Travel Desk”：

- 整体气质：旅行杂志封面 + 行程指挥台。
- 配色：暖米色、海水蓝、深墨绿，弱化原先统一浅蓝底。
- 版式：上方大幅 hero，中部不对称功能卡片，底部悬浮 AI dock 与 tabbar。
- 记忆点：大字号问候语、弧形渐变背景、带层次感的功能拼贴卡。

## 组件图

- `pages/index/index.vue`
  - 责任：加载热门榜数据、组织页面 section、处理页面级跳转。
- `components/home/HomeHeroPanel.vue`
  - 责任：顶部问候、搜索入口、主 CTA、个人入口。
  - emits：`avatar-click`、`search-click`、`primary-action`、`secondary-action`
- `components/home/HomeActionMosaic.vue`
  - 责任：场景模板与功能入口拼贴卡。
  - props：`items`
  - emits：`select`
- `components/home/HomeHotRankingPreview.vue`
  - 责任：热门榜预览、加载态、错误态、查看更多。
  - props：`items`、`loading`、`errorMessage`
  - emits：`retry`、`view-more`
- `components/home/HomeAiDock.vue`
  - 责任：AI 入口卡、快捷提示词、底部工具按钮。
  - props：`prompts`
  - emits：`prompt-select`、`voice-click`、`send-click`
- `components/home/HomeTabBar.vue`
  - 责任：自定义底部 tabbar。
  - props：`items`、`activeKey`
  - emits：`select`

## 数据流

- 首页路由页调用 `useHomeHotRanking()` 获取榜单。
- 路由页负责把榜单转为展示模型，再通过 props 下发给预览组件。
- 所有 UI 子组件通过 emits 回传交互，保持 props down / events up。

## 实施约束

- 使用 Vue 3 `script setup` + TypeScript。
- 不在模板中做复杂派生，展示文案与模型在 script 中计算。
- 组件样式使用 scoped CSS，页面级 token 在首页根节点定义为 CSS variables。
- 保持 H5 和 uni-app 页面可用，不引入额外依赖。
