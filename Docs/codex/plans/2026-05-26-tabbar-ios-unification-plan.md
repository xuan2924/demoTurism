## Goal
统一所有带底部 tab bar 页面与组件的视觉风格，改成接近最新 iOS 的悬浮玻璃底栏样式，并收敛为一套共享实现。

## Scope
- 新增共享底部 tab bar 组件
- 用共享组件替换或包裹以下现有实现：
  - `Frontend/src/components/home/HomeTabBar.vue`
  - `Frontend/src/components/navigation/NavigationBottomDock.vue`
  - `Frontend/src/pages/trip/index.vue`
  - `Frontend/src/pages/diary/index.vue`
  - `Frontend/src/pages/discovery/food.vue`
  - `Frontend/src/pages/discovery/nearby.vue`
- 保留现有 tab 点击跳转逻辑、文案、图标资源和 active 状态语义
- 统一所有底栏的 `trip` 标签文案为 `行程`
- 统一导航页嵌入式底栏与其他页面的底部基线

## Non-goals
- 不改页面主内容布局
- 不改 tab 对应的路由关系
- 不改原生 `pages.json` tabBar 配置语义
- 不跑构建验证

## Current Facts And Constraints
- 现在至少有 6 处 tab bar 实现，样式重复但不完全一致
- 首页和导航页已经分别封装为组件，其余多个页面仍是内联 tab bar 模板 + 样式
- 用户明确要求“统一一下所有有tab bar页面tab bar的视觉风格，仿最新ios系统”
- 用户此前不喜欢整页发糊，因此 iOS 风格要集中在底栏本身，不能把大面积毛玻璃带回页面主体
- 后续视觉回合里又出现了两个收口问题：
  - 首页写 `行程`，其他页写 `我的行程`
  - 导航页因为外层 `bottom-stack` 单独控制 fixed bottom，视觉上比其他页更靠下

## Assumptions
- 用户要的是自绘悬浮底栏统一，而不是切回原生 tabBar
- 现有图标资源仍继续使用，不额外换图标包
- “最新 iOS”这里主要落实为：悬浮、圆角、浅玻璃、细边框、精致 active capsule、统一间距和层次

## Tradeoffs
- 抽共享组件会多一次替换改动，但能从根上避免样式漂移
- 保留现有图标而不完全改成 SF Symbols，可减少资源改动；代价是不会做到 1:1 iOS 原生图标语言

## Component Map
- `components/common/AppBottomTabBar.vue`: 共享底部 tab bar 展示组件，支持 fixed / embedded 两种布局模式
- `components/home/HomeTabBar.vue`: 轻包装 Home 页现有数据结构
- `components/navigation/NavigationBottomDock.vue`: 保留 AI 输入条 + 使用共享底栏组件
- `pages/trip/index.vue` / `pages/diary/index.vue` / `pages/discovery/food.vue` / `pages/discovery/nearby.vue`: 改为直接使用共享底栏组件

## Execution Phases
1. 实现共享底部 tab bar 组件和统一 iOS 风格样式
2. 替换 HomeTabBar 与 NavigationBottomDock 内部实现
3. 替换各页面内联 tab bar 模板与样式
4. 静态核对所有引用与点击事件映射，不跑构建

## Verification Checklist
- step 1 -> 共享组件具备 activeKey、items、点击事件和 embedded/fixed 布局能力
- step 2 -> 首页和导航页仍保留原有 tab 跳转能力
- step 3 -> 我的行程 / 日记 / 美食 / 附近 页仍可点击切换 tab
- step 4 -> 旧 tabbar 样式残留被清理，视觉入口统一为一套实现
- step 5 -> 所有页面 `trip` 标签统一显示为 `行程`
- step 6 -> 导航页底栏底部偏移与其他页面使用同一基线

## Handoff Notes
- 若后续用户还要把图标也进一步 iOS 化，可单独替换为一套更接近 SF Symbols 的自绘资源
- 本次不做构建验证，只做静态核对
