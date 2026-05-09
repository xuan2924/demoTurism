# Diary Like Feature Plan

## Goal

为日记广场和日记详情补齐真实点赞能力，支持登录用户点赞、取消点赞，并在公开列表和详情中返回真实点赞数与当前用户点赞状态。

## Scope

- 新增日记点赞关系表，保证单用户对单篇日记只能点赞一次。
- 新增点赞与取消点赞接口。
- 扩展公开日记列表和日记详情返回字段，补充 `likeCount` 与 `likedByMe`。
- 前端广场页和详情页改用真实点赞数据，移除当前伪造点赞数逻辑。
- 补充后端接口测试和前端构建验证。

## Non-Goals

- 不做点赞通知作者。
- 不做“我赞过的日记”列表。
- 不做按点赞数排序的热榜或推荐算法联动。
- 不做游客点赞。
- 不在本轮引入 `TravelNote.like_count` 冗余缓存字段。

## Current Facts And Constraints

- 当前公开日记列表接口是 `GET /api/travel-notes`，详情接口是 `GET /api/travel-notes/{note_id}`。
- 当前后端只有 `TravelNote` 和 `SpotReview`，没有点赞实体，也没有点赞接口。
- 当前前端广场页点赞数是本地拼装的伪数据，逻辑位于 `Frontend/src/pages/diary/index.vue`。
- 当前公开列表与详情允许未登录访问，因此 `likedByMe` 需要兼容匿名访问。
- 当前鉴权工具只有强制登录版 `get_current_user`，如果公开接口要返回 `likedByMe`，需要补一个可选登录用户解析。
- 现阶段数据量较小，实时聚合 `TravelNoteLike` 计数即可满足性能要求，不必提前做冗余计数字段。

## Data Design

### Table

- `TravelNoteLike`

### Columns

- `id`: bigint primary key, auto increment
- `travel_note_id`: bigint, foreign key to `TravelNote.id`, cascade delete
- `user_id`: bigint, foreign key to `User.id`, cascade delete
- `created_at`: datetime, not null

### Constraints And Indexes

- `UNIQUE(travel_note_id, user_id)`，保证单用户单篇日记只能点赞一次
- `INDEX(travel_note_id)`，支持聚合某篇日记点赞数
- `INDEX(user_id)`，为后续“我点赞过的内容”能力预留

## API Design

### `POST /api/travel-notes/{note_id}/likes`

- 需要登录
- 语义：给指定日记点赞
- 幂等：若已点赞，仍返回成功和当前状态
- 建议返回：
  - `noteId`
  - `likeCount`
  - `likedByMe`

### `DELETE /api/travel-notes/{note_id}/likes`

- 需要登录
- 语义：取消指定日记点赞
- 幂等：若当前未点赞，仍返回成功和当前状态
- 建议返回：
  - `noteId`
  - `likeCount`
  - `likedByMe`

### `GET /api/travel-notes`

- 继续保持公开访问
- 每个 item 补充：
  - `likeCount`
  - `likedByMe`

### `GET /api/travel-notes/{note_id}`

- 继续保持公开访问
- 返回体补充：
  - `likeCount`
  - `likedByMe`

## Backend Changes

### Model Layer

- 文件：`Backend/model/travel_note.py`
- 新增 `TravelNoteLike` 模型。
- 在 `Backend/model/__init__.py` 导出新模型。

### Auth Utility

- 文件：`Backend/utils/auth.py`
- 新增“可选当前用户”依赖，用于公开接口在有 token 时解析用户、无 token 时返回 `None`。

### CRUD Layer

- 文件：`Backend/crud/travel_notes.py`
- 新增：
  - `like_travel_note`
  - `unlike_travel_note`
  - `get_travel_note_like_state`
- 扩展公开列表和详情查询：
  - 聚合 `likeCount`
  - 在登录用户存在时计算 `likedByMe`

### Router Layer

- 文件：`Backend/routers/travel_notes.py`
- 新增两个点赞接口。
- 调整公开列表和详情接口，接收可选用户上下文并透传给 CRUD。

### Tests

- 文件：`Backend/test/test_travel_notes_api.py`
- 新增覆盖：
  - 点赞成功
  - 重复点赞幂等
  - 取消点赞成功
  - 未点赞时取消仍幂等成功
  - 列表返回 `likeCount` 和 `likedByMe`
  - 详情返回 `likeCount` 和 `likedByMe`
  - 未登录点赞返回 `401`

## Frontend Changes

### API Utility

- 文件：`Frontend/src/utils/diary-note.ts`
- 扩展：
  - `TravelNoteSummary`
  - `TravelNoteDetail`
- 新增：
  - `likeTravelNote`
  - `unlikeTravelNote`
- 移除对伪造点赞数的依赖，让列表和详情都使用后端真实字段。

### Diary Square

- 文件：`Frontend/src/pages/diary/index.vue`
- `DiaryCard` 增加原始点赞状态字段。
- 列表卡片显示真实 `likeCount`。
- 如果这一版允许在流里直接点赞：
  - 点赞按钮需要阻止冒泡，避免触发进入详情。
  - 未登录时点击点赞跳登录。
- 如果先保守落地，可先只展示真实点赞数，不在广场页直接点。

### Diary Detail

- 文件：`Frontend/src/pages/diary/detail.vue`
- 在头图区或标题信息区增加点赞按钮和计数。
- 使用乐观更新：
  - 点击后先更新 UI
  - 请求失败时回滚状态并提示

## Recommended Delivery Sequence

### Phase 1

- 建模 `TravelNoteLike`
- 补充可选登录用户依赖
- 完成点赞/取消点赞 CRUD 与接口

### Phase 2

- 扩展公开列表和详情返回 `likeCount` / `likedByMe`
- 完成后端测试

### Phase 3

- 前端 API 类型和请求接线
- 详情页接入点赞交互

### Phase 4

- 广场页替换真实点赞数
- 决定是否支持流内直接点赞，若做则补交互细节

## Verification Checklist

- 未登录访问公开日记列表和详情时，请求成功，`likedByMe` 为 `false`。
- 登录后访问已点赞日记，列表和详情都能返回 `likedByMe = true`。
- `POST /api/travel-notes/{note_id}/likes` 连续调用两次，点赞数不重复增加。
- `DELETE /api/travel-notes/{note_id}/likes` 连续调用两次，接口仍返回成功。
- 删除日记时，其点赞记录被级联删除。
- 后端相关 pytest 通过。
- 前端 `npm run build:h5` 通过。

## Handoff Notes

- 当前推荐方案是“关系表 + 实时聚合”，这是兼顾正确性和实现成本的 MVP。
- 若后续要做日记热榜或高频排序，再评估为 `TravelNote` 增加冗余 `like_count` 缓存字段。
- 前端是否允许“广场卡片直接点赞”可以晚于数据层落地，不影响后端设计。
