# Trip Create Page Split Design

## Goal

将 `我的行程` 页面调整为“行程列表页 + 单一创建入口”，把现有多景点行程创建表单迁移到新的独立页面中，避免列表页承载过多创建逻辑。

## Scope

- 修改 `Frontend/src/pages/trip/index.vue`
- 新增独立的行程创建页
- 更新 `Frontend/src/pages.json` 注册新页面
- 保持现有行程详情、列表筛选、登录校验和创建接口不变

## Non-goals

- 不改 `我的行程` 页现有整体视觉语言
- 不重构后端接口、数据库或行程详情页
- 不新增新的创建能力或新的草稿持久化机制
- 不拆分现有 API 工具或引入新的全局状态管理

## Current context

当前 `Frontend/src/pages/trip/index.vue` 同时承担两类职责：

1. 展示我的行程列表、筛选状态、跳转详情
2. 承担多景点行程创建流程，包括景点搜索、内部点位选择、分段管理和最终提交

这导致页面职责混杂，也让“我的行程”页在用户心智上既像列表页，又像创建页。用户已经明确要求该页只保留创建入口，真正的创建行为迁移到新页面。

## User-approved product decision

- `我的行程` 页仅保留一个明确的“创建行程”入口卡片或按钮
- 点击入口后使用 `navigateTo` 进入新的创建页
- 新创建页承接当前 `trip/index.vue` 中已有的创建逻辑
- 不参考用户提供图片做新样式调整，保持当前项目已有视觉体系

## Architecture

### Page responsibilities

#### `pages/trip/index`

职责只保留：

- 登录校验
- 加载我的行程列表
- 行程状态筛选
- 跳转行程详情
- 跳转新建行程页

移除内容：

- 大景点搜索
- 内部点位加载
- 分段添加/移除
- 行程创建提交

#### `pages/trip/create`

职责承接当前创建流程，但把选择动作改成跳转式：

- 登录校验
- 跳转到 `pages/spot/select` 选择大景点
- 选中大景点后立即生成一个新的草稿段
- 根据当前编辑段的大景点请求 OSM 数据并缓存到本地
- 跳转到 `pages/navigation/internal-select` 选择小景点
- 将选中的小景点追加到当前编辑段
- 管理草拟分段列表和当前编辑段
- 提交 `createTrip`
- 创建成功后跳转到 `pages/trip/detail`

### Data flow

#### List page

- 继续使用 `ensureAuthenticated`
- 继续使用 `fetchMyTrips`
- `onShow` 时刷新列表，确保从创建页返回后列表自动更新

#### Create page

- 继续使用 `getAllSpots`
- 继续使用 `requestSpotOsm` + `getInternalSpots`
- 继续使用 `createTrip`
- 选完大景点后立即追加一个草稿段，不再保留单独的“添加本段”步骤
- 当前编辑段由创建页本地状态维护，不引入新的全局草稿存储
- 保持当前标题拼接规则：取前 3 个景点名组成 `<spotA>-<spotB>-<spotC>行程`

### Navigation flow

- `trip/index` 点击创建入口 -> `uni.navigateTo({ url: '/pages/trip/create' })`
- `trip/create` 点击“选择大景点” -> `uni.navigateTo({ url: '/pages/spot/select' })`
- `spot/select` 点选完成后回到 `trip/create`，创建页消费回传并立刻新增草稿段
- `trip/create` 点击“选择小景点” -> `uni.navigateTo({ url: '/pages/navigation/internal-select?...' })`
- `internal-select` 点选完成后回到 `trip/create`，创建页把小景点追加到当前草稿段
- `trip/create` 创建成功 -> `uni.navigateTo({ url: '/pages/trip/detail?tripId=...' })`
- 用户从详情返回或直接返回列表时，`trip/index` 依靠 `onShow` 刷新列表
- `trip/create` 返回行为优先 `navigateBack`，若无历史栈则回到 `/pages/trip/index`

## File plan

### Modify

- `Frontend/src/pages/trip/index.vue`
  - 删除创建表单相关状态、逻辑和模板
  - 保留列表与筛选逻辑
  - 新增“创建行程”入口交互

- `Frontend/src/pages.json`
  - 注册 `pages/trip/create`

### Create

- `Frontend/src/pages/trip/create.vue`
  - 迁入并整理当前 `trip/index.vue` 中的创建逻辑和界面

## UI behavior

### Trip index page

- 页面顶部标题、副标题、头像入口保持现有风格
- 原先创建区域替换为一个简洁入口卡片
- 入口卡片至少包含：
  - 标题，例如“创建新行程”
  - 一句说明文案，例如“按景点分段保存参观路线”
  - 一个明确 CTA，例如“去创建”

### Trip create page

- 延续现有项目样式风格
- 不再在页内展示大景点搜索候选和小景点候选列表
- 页面改为两个明确入口：
  - 选择大景点
  - 选择小景点
- 当前编辑段需要在页面中可见，用户能明确知道小景点会追加到哪一段
- 草稿段列表需要支持切换当前编辑段和移除草稿段
- 创建按钮保留在创建页中

## Error handling

- 若未登录，创建页与列表页都沿用现有登录重定向逻辑
- 若内部点位请求失败，维持当前 toast 行为，但不回滚已经生成的草稿段
- 若创建失败，维持当前 toast 行为，不新增额外恢复机制

## Testing strategy

### Manual verification

1. 进入 `我的行程` 页，只看到创建入口和行程列表，不再看到旧创建表单
2. 点击创建入口，进入新建行程页
3. 在新建页点击“选择大景点”，返回后立即看到新增的草稿段
4. 点击“选择小景点”，返回后小景点被追加到当前编辑段
5. 在新建页完成至少一个多景点行程创建
6. 创建成功后跳转到详情页
7. 返回 `我的行程` 页后，列表中能看到新创建的行程

### Automated verification

- 这次不默认运行构建；仅在用户明确要求时再执行
- 若创建页调整过程中没有引入新的通用逻辑，则不额外新增前端测试框架相关代码

## Risks

- 选择页返回时如果只依赖 `selectedSpot` 这类共享存储，容易把旧值误判成一次新选择
- 当前编辑段状态如果维护不清，小景点可能被追加到错误的草稿段
- 如果 `trip/index` 不在 `onShow` 中刷新列表，新建完成后返回列表可能无法立即看到结果

## Recommended implementation approach

采用“基于现有页面的最小重组”方案：

- 保留 `trip/create.vue` 作为独立创建页
- 把页内选择改成“跳转选择 + 返回消费”
- 大景点选择页补一个显式回传标记，避免取消返回时误消费旧值
- 小景点继续复用现有 `pendingSpotSelection` 回传机制
- 不默认跑构建验证，只做代码层一致性检查

这样风险最低，也最容易确保行为与现有创建流程保持一致。
