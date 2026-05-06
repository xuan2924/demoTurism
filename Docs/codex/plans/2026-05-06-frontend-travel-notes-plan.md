# Frontend Travel Notes API Implementation Plan

## Goal

将游记前端页面从本地 mock 发布流转为真实后端接口，覆盖发布、我的游记列表、游记详情和图片地址解析，同时保留本地预览能力。

## Scope

- 接入游记发布接口与图片上传接口。
- 接入“我的游记”列表接口。
- 接入游记详情接口。
- 保留预览模式，继续使用本地草稿快照，不落服务端草稿。
- 统一处理 `/comment-img/...` 资源地址到后端域名。

## Non-Goals

- 不改动游记编辑器的交互结构和视觉风格。
- 不实现景点公共点评区前端页面。
- 不扩展分页加载、下拉刷新或删除游记入口。
- 不改动后端 API 设计。

## Current Facts And Constraints

- 后端已提供游记发布、列表、详情、删除和图片上传接口。
- 后端图片静态目录挂载为 `/comment-img`。
- `GET /api/auth/me/travel-notes` 不返回 `intro`。
- 用户要求前端保留“整篇预览”能力，但业务规则明确不存服务端草稿。
- 当前前端游记页使用 Vue 3 + `script setup`，应继续保持页面薄、状态集中在 composable/API util。

## Execution Phases

### Phase 1

- 盘点 `pages/diary`、`useDiaryEditor`、`utils/diary-note.ts` 的职责边界。
- 确认编辑页、详情页、列表页分别依赖哪些数据结构。

### Phase 2

- 重写 `Frontend/src/utils/diary-note.ts`。
- 保留预览草稿读写。
- 新增上传图片、发布游记、获取我的游记列表、获取游记详情能力。
- 增加后端媒体地址标准化逻辑。

### Phase 3

- 更新 `Frontend/src/pages/diary/editor.vue`，将发布动作改为真实接口提交。
- 更新 `Frontend/src/pages/diary/detail.vue`，支持预览模式和真实详情模式。
- 更新 `Frontend/src/pages/diary/index.vue`，改为从后端获取当前用户已发布游记。

### Phase 4

- 执行前端构建验证，确认接口层和页面编译通过。

## Verification Checklist

- `Frontend/src/utils/diary-note.ts` 中不再使用本地“已发布游记”存储。
- 发布流程会先上传本地图片，再调用游记发布接口。
- 游记列表页调用 `/api/auth/me/travel-notes`，并适配不返回 `intro` 的响应。
- 游记详情页调用 `/api/travel-notes/{noteId}`。
- `/comment-img/...` 在前端可被解析为完整后端 URL。
- 运行 `npm run build:h5` 成功。

## Handoff Notes

- 预览模式仍依赖本地存储键 `diaryPreviewDraft`。
- 当前列表页只展示当前登录用户的已发布游记，不再混入本地 mock 发布数据。
- 若后续要做景点公共点评区，可复用 `utils/diary-note.ts` 的请求封装和媒体地址解析逻辑。
