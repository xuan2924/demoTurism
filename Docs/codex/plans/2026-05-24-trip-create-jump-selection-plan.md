# Trip Create Jump Selection Plan

## Goal

把 `pages/trip/create` 从“页内选择大景点/小景点”改成“跳转到现有选择页完成选择”，并满足新交互：选完大景点立即生成一个草稿段，选完小景点追加到当前草稿段。

## Scope

- `D:\Code\trip\Frontend\src\pages\trip\create.vue`
- `D:\Code\trip\Frontend\src\pages\spot\select.vue`
- `D:\Code\trip\Frontend\src\utils\route-api.ts`
- `D:\Code\trip\Docs\superpowers\specs\2026-05-24-trip-create-page-split-design.md`

## Non-goals

- 不改后端接口或 `createTrip` 请求结构
- 不改 `pages/navigation/internal-select.vue` 的核心选择逻辑
- 不新增跨页面长期草稿持久化
- 不跑构建或自动化验证，除非用户明确要求

## Current facts and constraints

- `trip/create.vue` 目前仍保留旧的页内搜索和页内小景点勾选逻辑。
- `spot/select.vue` 现有回传方式只写 `selectedSpot`，无法区分“取消返回”和“真实选中返回”。
- `internal-select.vue` 已经会写 `pendingSpotSelection`，可直接复用。
- `route-api.ts` 已提供同景点内两点之间的路线规划接口，可返回距离和时长。
- 用户已经明确：
  - 保留多段行程
  - 选完大景点后就已经是草稿
  - 再选新的大景点时，自动新建一个新的草稿段
  - 小景点要显示在段内搜索框下面，竖排排列，带序号和不同颜色
  - 从第二个小景点开始，要显示从上一小景点到该点的最短步行距离和时间
  - 每段最多支持 7 个小景点，以兼容导航页的起终点 + 5 个途经点上限

## Execution phases

### Phase 1: Fix return-path signals

- 在 `spot/select.vue` 的真实点选路径里补 `pendingSelectedSpot`
- 创建页只消费显式回传，不依赖共享 `selectedSpot` 的旧值猜测用户意图

### Phase 2: Rework create-page state

- 删除旧的页内搜索和勾选状态
- 引入“当前编辑段”索引
- 选完大景点后立即追加草稿段，并加载该景点 OSM 上下文供小景点选择页使用
- 选完小景点后把点位追加到当前草稿段，并做段内去重
- 为每个小景点维护展示用颜色和与上一个小景点之间的步行距离/时间

### Phase 3: Update create-page UI

- 保留现有页面视觉风格
- 用两个入口替换旧的页内选择区：
  - 选择大景点
  - 选择小景点
- 显示当前编辑段和草稿段列表
- 支持切换当前编辑段和移除草稿段
- 当前编辑段中的小景点列表改成“搜索框下方的竖排明细”
- 从第 2 个小景点起显示与上一个小景点之间的步行距离和时间
- 小景点数量达到 7 个后阻止继续添加

### Phase 4: Consistency review

- 检查创建页提交流程仍然生成原有 `segments` 数据结构
- 检查返回列表页的路径未被破坏
- 检查没有残留旧的“添加本段”流程

## Verification checklist

- Step 1 -> verify: `spot/select.vue` 只有真实点选时才写 `pendingSelectedSpot`
- Step 2 -> verify: 创建页不再依赖页内搜索候选和页内小景点勾选
- Step 3 -> verify: 选完大景点后立刻在草稿列表看到新增段
- Step 4 -> verify: 选完小景点后只追加到当前编辑段，且不重复追加同一小景点
- Step 5 -> verify: 每段第 2 个及之后的小景点都显示上一点到当前点的距离和时间
- Step 6 -> verify: 每段第 8 个小景点会被拦截，最多只能保留 7 个
- Step 7 -> verify: 提交时 `createTrip` payload 仍按段生成 `segments[].stops[]`

## Handoff notes

- 这次按用户要求不跑构建验证，所以完成时只能报告代码层检查结果，不能声称已执行构建通过。
- 如果后续用户要求联调，优先手工走：创建页 -> 选大景点 -> 选小景点 -> 创建 -> 详情 -> 返回列表。
