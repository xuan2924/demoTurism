## Current State

- task: `diary like feature implementation`
- state: `done`
- owner: `Codex`
- updated_at: `2026-05-07 12:32:00 +08:00`

### Notes

- 已新增 `TravelNoteLike` 数据模型、数据库表定义、初始化种子数据和数据库文档说明。
- 后端已实现日记点赞/取消点赞接口，以及公开列表、个人列表、详情接口的 `likeCount` / `likedByMe` 返回。
- 公开列表和详情接口现支持“匿名可读 + 携带有效 token 时返回当前用户点赞态”；无 token 时 `likedByMe` 为 `false`。
- 前端日记广场已移除伪造点赞数，改为显示真实点赞数，并支持卡片内直接点赞/取消点赞。
- 前端日记详情头图区已新增点赞按钮，使用乐观更新；未登录点击点赞会提示并跳转登录页。
