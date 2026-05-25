# Trip Detail Style And Checkin Removal Plan

## Status

Superseded by `D:\Code\trip\Docs\codex\plans\2026-05-24-trip-detail-big-spot-and-list-metrics-plan.md`.
用户后续改为要求详情页保留“大景点级打卡”，因此本计划里的“移除打卡功能”不再作为当前目标。

## Goal

移除 `行程详情` 页的打卡功能，并把大景点/小景点展示改成与 `创建行程` 页一致的分段卡片样式。

## Scope

- `D:\Code\trip\Frontend\src\pages\trip\detail.vue`

## Non-goals

- 不改后端行程数据结构
- 不改创建页逻辑
- 不跑构建或自动化验证，除非用户明确要求

## Current facts and constraints

- 详情页当前通过 `updateTripStopCheckIn` 提供单点打卡/取消打卡。
- 详情页顶部和停靠点卡片仍展示“已打卡/未打卡”和打卡按钮。
- “生成日记” 当前依赖 `checkedIn` 的点位集合，去掉打卡后不能继续沿用这条逻辑。
- 创建页已经有用户确认过的大小景点展示样式：大景点段卡片 + 竖排小景点列表 + 彩色序号圆点。

## Execution phases

### Phase 1: Remove check-in behavior

- 删除打卡接口调用、更新状态和加载中的前端逻辑
- 删除详情页里的打卡按钮、已打卡/未打卡文案、已打卡进度文案

### Phase 2: Keep diary flow coherent

- 生成日记不再依赖打卡点集合
- 改为基于当前行程的全部小景点生成草稿，避免详情页出现失效能力

### Phase 3: Restyle segment display

- 把大景点段改成接近创建页的卡片结构
- 小景点改成创建页同款的竖排序号列表
- 保留导航入口，但不再和打卡状态耦合

## Verification checklist

- Step 1 -> verify: `detail.vue` 不再引用 `updateTripStopCheckIn`
- Step 2 -> verify: 页面中不再出现打卡按钮或“已打卡/未打卡”文案
- Step 3 -> verify: 生成日记逻辑不再读取 `checkedIn` 过滤结果
- Step 4 -> verify: 大景点和小景点展示结构与创建页同类卡片/彩色序号列表一致

## Handoff notes

- 这次按用户要求不跑构建验证，只做代码层检查。
- 如果后续联调，要重点手动确认详情页样式、导航按钮和生成日记入口是否仍然可用。
