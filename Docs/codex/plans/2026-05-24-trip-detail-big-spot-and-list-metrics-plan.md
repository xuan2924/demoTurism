# Trip Detail Big Spot And List Metrics Plan

## Goal

优化行程详情页和我的行程列表：

- 详情页每个大景点卡片支持景点级打卡，且必须定位在该景点时才能打卡。
- 详情页每个大景点卡片支持跳转导航，并自动填入该段小景点的起点、终点和途经点。
- `生成日记` 改为 `写日记`，且不再依赖打卡状态。
- 去掉详情页底部的 `开始导航` 按钮。
- 我的行程列表的 `m/n 已打卡` 改为按大景点段统计，`n` 是大景点段数。
- 解决列表页“未计算距离 / 未计算时间”问题。

## Scope

- `D:\Code\trip\Backend\crud\trips.py`
- `D:\Code\trip\Frontend\src\pages\trip\create.vue`
- `D:\Code\trip\Frontend\src\pages\trip\detail.vue`
- `D:\Code\trip\Frontend\src\utils\trip-api.ts`

## Non-goals

- 不新增数据库表或迁移
- 不改个人页现有景点打卡记录模型
- 不跑构建或自动化验证，除非用户明确要求

## Current facts and constraints

- 当前列表页的 `stopCount` / `checkedInCount` 来自 `TripStop`，实际统计的是小景点。
- 用户现在要的是大景点级打卡，所以可复用 `User.visited_spots` 中的景点 ID。
- 创建页已经知道每段小景点之间的距离和时间，但提交时没有把总距离/总时间传给后端。
- 旧行程库中可能已经存在空的 `total_distance` / `total_duration`，需要读取时兜底补算。
- 导航页已有 `pendingTripRoute` 预填机制，可继续复用。

## Execution phases

### Phase 1: Backend summary semantics

- 列表页 summary 的 `stopCount` 改为大景点段数量。
- `checkedInCount` 改为该行程中已打卡的大景点段数量。
- 序列化详情时给每个 segment 带上 `checkedIn`。
- 当 `Trip.total_distance` / `Trip.total_duration` 为空时，按段调用现有导航算法补算汇总值。

### Phase 2: Create payload totals

- 创建页从草稿段中的相邻小景点 `legDistance` / `legDuration` 汇总总距离和总时间。
- 新行程提交时带上 `totalDistance` / `totalDuration`。

### Phase 3: Detail page behavior

- 每个大景点卡片展示打卡状态、打卡按钮和导航按钮。
- 打卡前先定位并检查当前位置匹配该大景点，再调用已有景点打卡接口。
- 导航按钮只对该大景点段填入起点、终点、最多 5 个途经点。
- 写日记按大景点导入草稿，不再导入小景点，也不再要求先打卡。
- 删除页面底部 `开始导航` 按钮。

## Verification checklist

- Step 1 -> verify: 列表页 `m/n 已打卡` 的 `n` 来源是大景点段数。
- Step 2 -> verify: 后端 summary 在总距离/总时间为空时会尝试用路线算法补算。
- Step 3 -> verify: 创建页 payload 包含汇总后的 `totalDistance` 和 `totalDuration`。
- Step 4 -> verify: 详情页不再有小景点打卡按钮。
- Step 5 -> verify: 详情页每个大景点段都有打卡和导航入口。
- Step 6 -> verify: 写日记不再依赖打卡状态，且导入的是大景点评论项而不是小景点评论项。

## Handoff notes

- 这次按用户要求不跑构建验证，只做代码层检查。
- 若后续联调，优先检查：列表统计、旧行程距离时间、详情页大景点打卡、段导航、写日记。
