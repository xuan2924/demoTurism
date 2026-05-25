# Trip Create Page Split Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将“我的行程”页改成纯列表页，只保留一个创建入口，并把现有多景点行程创建流程迁移到新的独立页面。

**Architecture:** 保持当前后端和 API 不变，只做前端页面职责拆分。`pages/trip/index.vue` 只负责列表、筛选和导航；新增 `pages/trip/create.vue` 承接现有的景点搜索、内部点位选择、分段管理和创建提交逻辑。

**Tech Stack:** Uni-app, Vue 3 SFC, TypeScript, existing `trip-api.ts` / `spot-api.ts` / `internal-spot.ts` / `osm-api.ts`

---

## Goal

- 让 `我的行程` 页面不再承载复杂创建表单
- 新建独立创建页承接当前创建能力
- 保持现有创建成功后的跳详情行为不变

## Scope

- `Frontend/src/pages/trip/index.vue`
- `Frontend/src/pages/trip/create.vue`
- `Frontend/src/pages.json`
- 前端构建验证

## Non-goals

- 不修改后端接口或数据库
- 不改变当前创建逻辑的数据结构
- 不引入新的状态管理或草稿持久化方案

## Current facts and constraints

- 当前 `trip/index.vue` 同时承担列表和创建两类职责，文件较长且耦合明显。
- 用户已经确认：当前页面只保留创建入口，创建表单迁到新页面。
- 用户明确表示不需要参考图片改样式，保持现有页面风格即可。
- 项目当前没有现成的前端 UI 自动化测试框架，这次以构建验证和手动路径验证为主。

## File structure

- Modify: `D:\Code\trip\Frontend\src\pages\trip\index.vue`
  - 职责：保留登录校验、行程列表加载、筛选、详情跳转、创建页入口跳转
- Create: `D:\Code\trip\Frontend\src\pages\trip\create.vue`
  - 职责：承接现有多景点创建逻辑和页面交互
- Modify: `D:\Code\trip\Frontend\src\pages.json`
  - 职责：注册新页面路由

## Execution phases

### Task 1: Add the new trip create route

**Files:**
- Modify: `D:\Code\trip\Frontend\src\pages.json`

- [ ] **Step 1: Add the new non-tab route**

在 `pages/trip/detail` 后、登录页前新增：

```json
{
  "path": "pages/trip/create",
  "style": {
    "navigationStyle": "custom",
    "backgroundColor": "#E7EDF1"
  }
}
```

- [ ] **Step 2: Verify route registration shape is valid JSON**

Check:
- 新增对象位于 `pages` 数组内
- 不修改现有 `tabBar`
- 保持现有缩进风格

### Task 2: Move trip creation UI and logic into a new page

**Files:**
- Create: `D:\Code\trip\Frontend\src\pages\trip\create.vue`

- [ ] **Step 1: Copy the current create-flow state and logic out of `trip/index.vue`**

迁移以下逻辑到新页面：

- imports:
  - `createTrip`
  - `ensureAuthenticated`
  - `getCurrentPageUrl`, `openLoginPage`
  - `getAllSpots`
  - `getInternalSpots`
  - `requestSpotOsm`
  - `OverpassJson`
- state:
  - `allSpots`
  - `internalSpots`
  - `selectedStops`
  - `draftSegments`
  - `creating`
  - `loadingInternal`
  - `selectedSpotName`
  - `spotKeyword`
- functions:
  - `redirectToLogin`
  - `loadManualSpotContext`
  - `selectDraftSpot`
  - `toggleStop`
  - `addDraftSegment`
  - `removeDraftSegment`
  - `handleCreateManualTrip`

- [ ] **Step 2: Add page-scoped navigation behavior**

在新页中实现：

```ts
function goBack() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }
  uni.switchTab({ url: '/pages/trip/index' })
}
```

并在 `onShow` 里执行：

```ts
onShow(async () => {
  try {
    await ensureAuthenticated()
  } catch {
    redirectToLogin()
    return
  }
  loadManualSpotContext()
  if (!allSpots.value.length) {
    allSpots.value = await getAllSpots()
  }
})
```

- [ ] **Step 3: Build the new page template with the existing visual language**

页面应包含：
- 顶部返回按钮 + 标题 + 简短说明
- 大景点搜索输入
- 候选景点 chip 列表
- 当前景点内部点位选择区
- 草拟分段列表
- 创建按钮

不引入新的设计系统，只复用当前 `trip/index.vue` 已有的卡片、chip、按钮风格。

- [ ] **Step 4: Keep the submit behavior unchanged**

创建成功后保留：

```ts
uni.showToast({ title: '行程已创建', icon: 'none' })
uni.navigateTo({ url: `/pages/trip/detail?tripId=${detail.id}` })
```

并在成功前调用：

```ts
await createTrip({
  title: `${titleSpots.join('-')}行程`,
  spotId: draftSegments.value[0].spotId,
  spotName: draftSegments.value[0].spotName,
  source: 'manual',
  segments: ...
})
```

### Task 3: Simplify the trip index page into a list page

**Files:**
- Modify: `D:\Code\trip\Frontend\src\pages\trip\index.vue`

- [ ] **Step 1: Remove create-only imports and state**

删除：
- `createTrip`
- `getAllSpots`
- `getInternalSpots`
- `requestSpotOsm`
- `OverpassJson`
- `SpotItem`
- `InternalSpotItem`
- `DraftTripSegment`
- `allSpots`
- `internalSpots`
- `selectedStops`
- `draftSegments`
- `creating`
- `loadingInternal`
- `selectedSpotName`
- `spotKeyword`
- 所有仅为创建页服务的 `computed`

- [ ] **Step 2: Remove create-only methods**

删除：
- `loadManualSpotContext`
- `selectDraftSpot`
- `toggleStop`
- `addDraftSegment`
- `removeDraftSegment`
- `handleCreateManualTrip`

保留：
- `loadTrips`
- `redirectToLogin`
- `goDetail`
- `switchTab`
- 列表筛选和文案格式化函数

- [ ] **Step 3: Replace the large create form with a single entry card**

将当前 `quick-card` 内容替换为简洁入口卡片，至少包含：

```vue
<view class="quick-card create-entry-card" @click="goCreateTrip">
  <view>
    <text class="quick-title">创建新行程</text>
    <text class="quick-desc">按景点分段保存参观路线</text>
  </view>
  <view class="quick-action">
    <text class="quick-action-text">去创建</text>
  </view>
</view>
```

并新增：

```ts
function goCreateTrip() {
  uni.navigateTo({ url: '/pages/trip/create' })
}
```

- [ ] **Step 4: Keep list refresh behavior intact**

`onShow` 保持为：

```ts
onShow(() => {
  void loadTrips()
})
```

确保从创建页返回后列表自动刷新。

### Task 4: Verify the split

**Files:**
- Verify: `D:\Code\trip\Frontend\src\pages\trip\index.vue`
- Verify: `D:\Code\trip\Frontend\src\pages\trip\create.vue`
- Verify: `D:\Code\trip\Frontend\src\pages.json`

- [ ] **Step 1: Run frontend build**

Run:

```bash
npm run build:h5
```

Expected:
- Build succeeds
- No route registration or SFC compile errors

- [ ] **Step 2: Manual verification path**

Verify:
1. 打开“我的行程”页，只看到创建入口和行程列表
2. 点击“去创建”进入新页面
3. 在新页面创建一个多景点行程
4. 创建成功后跳到详情页
5. 返回“我的行程”页后能看到新创建的行程

## Verification checklist

- Task 1 -> verify `pages/trip/create` 已注册且未加入 tabBar
- Task 2 -> verify 新建页可独立完成当前全部创建流程
- Task 3 -> verify `trip/index` 不再包含旧创建表单交互
- Task 4 -> verify `npm run build:h5` 成功
- Task 4 -> verify 手动返回列表后可看到新行程

## Handoff notes

- 这次方案刻意不新增 composable，优先降低迁移风险。
- 如果后续 `trip/create.vue` 再继续膨胀，可二次拆出 `useTripCreateFlow`。
- 当前默认按用户“继续”执行为 inline execution，不单独停在 plan 选择阶段。
