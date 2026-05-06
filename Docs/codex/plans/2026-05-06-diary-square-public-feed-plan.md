# Diary Square Public Feed Fix Plan

## Goal

修复发现页“日记”不显示已导入游记数据的问题，使其展示全站公开游记列表，而不是误用“我的游记”接口。

## Scope

- 新增公开游记列表后端接口。
- 前端发现页改用公开游记列表接口。
- 保持个人主页“我的游记”接口不变。
- 补充后端测试并执行前后端验证。

## Non-Goals

- 不改动游记详情接口。
- 不实现日记热度、评分排序或搜索。
- 不重构发现页 UI 结构。

## Current Facts And Constraints

- 当前 `Frontend/src/pages/diary/index.vue` 调用 `GET /api/auth/me/travel-notes`。
- 该接口要求登录，且只返回当前用户自己的游记。
- 发现页定位是“日记广场 / 社区交流与灵感发现”，应展示公开内容流。
- 数据库已经有 `Database/db_init.py` 导入的多用户种子游记数据。

## Execution Phases

### Phase 1

- 新增 `GET /api/travel-notes` 公开列表接口及 CRUD 查询。
- 返回发现页需要的摘要字段，至少包含 `id`、`title`、`coverImage`、`createdAt`、`spotCount`、`author`。

### Phase 2

- 更新 `Frontend/src/utils/diary-note.ts`，新增公开列表请求函数和摘要映射。
- 更新 `Frontend/src/pages/diary/index.vue`，改为无登录也可加载公开游记流。

### Phase 3

- 为新接口补后端测试。
- 运行后端 pytest 与前端 `npm run build:h5` 验证。

## Verification Checklist

- 未登录访问发现页“日记”时，不再出现“登录后查看你的游记”。
- 数据库有种子游记时，`GET /api/travel-notes` 返回非空列表。
- 个人游记接口 `GET /api/auth/me/travel-notes` 行为保持不变。
- 前端构建通过。

## Handoff Notes

- 若后续要做排序/搜索，可在公开列表接口上扩展查询参数，而不是复用“我的游记”接口。
