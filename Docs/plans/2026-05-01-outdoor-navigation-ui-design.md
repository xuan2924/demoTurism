# 室外导航页 UI 重构设计

## 目标

- 重构 `Frontend/src/pages/navigation/outdoor.vue` 的界面结构与视觉层次。
- 保留原有内容与交互语义，不通过新增业务内容改变页面范围。
- 满足课程设计中“地图展示 + 路径输出展示 + 多策略选路”的导航界面要求。

## 约束

- 现有地图加载、景区选择、起终点/途经点选择、路线计算、策略切换、定位、路径渲染逻辑继续保留。
- 路由页组件只负责状态编排和算法调用，展示逻辑拆到子组件。
- 使用 Vue 3 `script setup` + TypeScript，保持 props down / events up。

## 组件划分

- `NavigationSceneSwitch.vue`
  - 负责室外/室内切换和头像入口。
- `OutdoorPlannerPanel.vue`
  - 负责景区选择、起终点/途经点编辑、路线反转、策略切换。
- `OutdoorRouteSummary.vue`
  - 负责展示总距离和总耗时。
- `OutdoorPathList.vue`
  - 负责展示分段路线结果与空状态。
- `NavigationBottomDock.vue`
  - 负责底部 AI 输入条和导航 Tab。

## 视觉方向

- 保留“地图为主、底部面板悬浮”的结构。
- 将信息卡片统一为浅色浮层，增强分区和可读性。
- 使用更明确的导航感样式：地图叠层、状态胶囊、卡片边界、分段色条。

## 验证

- `npm run build:h5`
- 检查室外导航页可编译，核心交互方法仍由 `outdoor.vue` 驱动。
