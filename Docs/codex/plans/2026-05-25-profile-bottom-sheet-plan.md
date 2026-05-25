# Profile Bottom Sheet Plan

## Goal

把个人页中的 `我的兴趣` 和 `打卡足迹` 两块内容收成两个入口按钮，点击后从页面下半部弹出对应详情面板。

## Scope

- `D:\Code\trip\Frontend\src\pages\profile\index.vue`

## Non-goals

- 不改兴趣标签管理页
- 不改打卡接口和删除打卡接口
- 不跑构建或自动化验证，除非用户明确要求

## Current facts and constraints

- 个人页当前直接在主页面展示兴趣标签和打卡足迹列表。
- 这两块各自已经带有现成行为：
  - 兴趣：跳转到兴趣管理页
  - 足迹：打卡、删除打卡记录
- 用户要求把这两块收成两个按钮，但没有要求删掉原有能力。

## Execution phases

### Phase 1: Main-page compression

- 移除主页面中直接展开的兴趣和打卡面板
- 改为两个入口按钮，分别显示兴趣和足迹摘要

### Phase 2: Bottom sheet details

- 增加页面底部弹窗
- 支持按当前选中的入口切换展示“兴趣详情”或“足迹详情”
- 保留原有能力：
  - 兴趣详情里继续提供管理入口
  - 足迹详情里继续提供打卡和删除入口

### Phase 3: Interaction polish

- 点击遮罩、关闭按钮时收起弹窗
- 保持页面视觉风格与现有个人页一致

## Verification checklist

- Step 1 -> verify: 个人页主内容里只剩两个入口按钮，不再直接展开兴趣/足迹列表
- Step 2 -> verify: 点击“我的兴趣”按钮后，下半弹窗展示兴趣标签和管理入口
- Step 3 -> verify: 点击“打卡足迹”按钮后，下半弹窗展示足迹列表、打卡按钮和删除入口
- Step 4 -> verify: 弹窗收起后不影响页面其它交互

## Handoff notes

- 这次按用户要求不跑构建验证，只做代码层检查。
