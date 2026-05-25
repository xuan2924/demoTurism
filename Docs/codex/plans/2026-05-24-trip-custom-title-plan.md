# Trip Custom Title Plan

## Goal

为 `创建行程` 页增加一个用户可编辑且必填的行程名称输入，并在创建时把该名称作为 `title` 提交，这样 `我的行程` 页可以直接显示用户自定义的名字。

## Scope

- `D:\Code\trip\Frontend\src\pages\trip\create.vue`
- 代码层复核 `D:\Code\trip\Frontend\src\pages\trip\index.vue`

## Non-goals

- 不改后端 `TripCreateReq` 或数据库结构
- 不改 `我的行程` 页卡片布局
- 不跑构建或自动化验证，除非用户明确要求

## Current facts and constraints

- 后端创建接口已经要求 `title` 必填，并会做非空校验。
- `我的行程` 页当前已经直接显示 `item.title`。
- `创建行程` 页现在仍然在提交时自动把前几个大景点名拼成标题，而不是让用户输入。
- 用户要求“必须填”，所以前端需要在提交前做非空校验。

## Execution phases

### Phase 1: Wire title state

- 在 `trip/create.vue` 增加行程标题输入状态
- 增加去首尾空格后的标题值
- 在提交前校验标题非空

### Phase 2: Update create payload

- 移除自动拼接标题逻辑
- `createTrip` 改为提交用户输入的标题
- 创建成功后清空输入状态

### Phase 3: Add UI

- 在创建页主内容区加入一个简洁的标题输入框
- 明确这是行程名输入，而不是大景点搜索框
- 保持现有视觉语言，不改其它模块布局职责

## Verification checklist

- Step 1 -> verify: 创建页存在独立的“行程名称”输入区域
- Step 2 -> verify: 标题为空时点击创建，会被前端拦截并提示
- Step 3 -> verify: 创建请求不再使用自动拼接的大景点标题
- Step 4 -> verify: `我的行程` 页继续显示 `item.title`，无需额外映射

## Handoff notes

- 这次按用户要求不跑构建验证，完成时只能报告代码检查结果。
- 如果后续要联调，优先手动检查“创建页输入自定义标题 -> 创建成功 -> 返回我的行程页显示该标题”。
