# Database Schema

当前数据库使用 `MySQL 8.0.45`。

## 总体设计

- `Navigation`：景点基础信息表
- `User`：用户表
- `TravelNote`：游记表，存游记元信息以及页级文案
- `TravelNoteLike`：游记点赞关系表
- `SpotReview`：景点评价表，是游记按景点拆分后的正文来源
- `Token`：登录令牌表

游记功能的存储原则如下：

- 一篇游记对应一条 `TravelNote`
- 一篇游记可以绑定多条 `SpotReview`
- 一条 `SpotReview` 表示“这篇游记里某个景点的一段正文”
- `SpotReview` 同时关联 `TravelNote` 和 `Navigation`
- 整篇游记展示时，按 `travel_note_id + display_order` 取出多条 `SpotReview` 并拼接
- 景点公共点评区展示时，按 `spot_id` 直接查询 `SpotReview`
- `SpotReview.images` 使用 JSON 数组存储该段图片地址
- `TravelNote.intro` 存游记导语
- `TravelNote.outro` 存游记结语
- 游记点赞使用独立关系表 `TravelNoteLike`，不在 `TravelNote` 上冗余持久化点赞计数

哈夫曼存储规则如下：

- `TravelNote.intro`
- `TravelNote.outro`
- `SpotReview.content`

以上三个字段统一存储为二进制信封，不再直接存文本。

- 字段类型使用 `MEDIUMBLOB`
- 信封头包含 `version`、`encoding_type`、`char_count`、`bit_length`
- `encoding_type = 0` 表示哈夫曼编码
- `encoding_type = 1` 表示 UTF-8 fallback
- 码表文件位于 `Backend/config/huffman_table.json`

## Navigation

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL |  | PRIMARY KEY | 景点 id |
| name | VARCHAR(16) | NOT NULL |  | UNIQUE | 景点名称 |
| initial | CHAR(1) | NOT NULL |  | CHECK | 景点名称首字母，大写 A-Z |
| rating_avg | DECIMAL(2,1) | NOT NULL | 0.0 | CHECK | 平均评分 |
| rating_total | INT | NOT NULL | 0 | CHECK | 评分总分 |
| rating_count | INT | NOT NULL | 0 | CHECK | 评分条数 |
| tag | JSON | NOT NULL |  | CHECK | 景点标签数组 |
| description | VARCHAR(255) | NOT NULL |  |  | 景点简介 |

约束：

- `name` 全表唯一
- `rating_total` 和 `rating_count` 均不得小于 `0`
- `tag` 必须是 JSON 字符串数组，可以为空数组
- `tag` 的值只能来自既定标签集合

说明：

- `rating_avg`、`rating_total` 和 `rating_count` 由 `SpotReview` 触发器自动维护

`tag` 可选项：

- `自然风光`
- `人文历史`
- `城市漫游`
- `休闲放松`
- `亲子出游`
- `美食探店`
- `购物逛街`
- `运动健身`
- `观光打卡`
- `摄影出片`
- `学习参观`
- `娱乐体验`
- `社交聚会`
- `深度探索`
- `轻松随行`

选择规则：

- 可选 `0` 到多个

## User

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL | AUTO_INCREMENT | PRIMARY KEY | 用户 id |
| phone | VARCHAR(11) | NOT NULL |  | UNIQUE | 手机号 |
| password | VARCHAR(255) | NOT NULL |  |  | 密码哈希 |
| nickname | VARCHAR(16) | NOT NULL | '' | 触发器兜底 | 昵称 |
| tag | JSON | NULL | NULL | CHECK | 用户兴趣标签数组 |
| visited_spots | JSON | NOT NULL |  | CHECK | 已访问景点 id 数组 |
| created_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP |  | 创建时间 |
| updated_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |
| last_login_at | DATETIME | NULL | NULL |  | 最后登录时间 |

约束：

- `phone` 全表唯一
- `tag` 允许为空数组，当前也兼容 `NULL`
- `tag` 的值只能来自上述 15 个可选项
- `visited_spots` 必须是 JSON 整数数组

## TravelNote

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL | AUTO_INCREMENT | PRIMARY KEY | 游记 id |
| user_id | BIGINT | NOT NULL |  | FOREIGN KEY | 作者用户 id |
| title | VARCHAR(100) | NOT NULL |  |  | 游记标题 |
| cover_image | VARCHAR(255) | NULL | NULL |  | 游记封面图地址 |
| intro | MEDIUMBLOB | NOT NULL |  |  | 哈夫曼二进制导语 |
| outro | MEDIUMBLOB | NOT NULL |  |  | 哈夫曼二进制结语 |
| created_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP |  | 发布时间 |

约束和索引：

- `user_id` 关联 `User.id`
- 删除用户时级联删除该用户的游记
- `idx_travel_note_user_created (user_id, created_at)` 用于个人主页游记列表

说明：

- `TravelNote` 不存景点正文段落
- `intro` 和 `outro` 使用哈夫曼二进制信封存储

## TravelNoteLike

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL | AUTO_INCREMENT | PRIMARY KEY | 点赞记录 id |
| travel_note_id | BIGINT | NOT NULL |  | FOREIGN KEY | 被点赞游记 id |
| user_id | BIGINT | NOT NULL |  | FOREIGN KEY | 点赞用户 id |
| created_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP |  | 点赞时间 |

约束和索引：

- `travel_note_id` 关联 `TravelNote.id`
- `user_id` 关联 `User.id`
- 删除游记时级联删除其全部点赞记录
- 删除用户时级联删除其全部点赞记录
- `uk_travel_note_like_note_user (travel_note_id, user_id)`：同一用户对同一篇游记最多只能点赞一次
- `idx_travel_note_like_note (travel_note_id)`：用于统计某篇游记点赞数
- `idx_travel_note_like_user (user_id)`：为后续“我点赞过的游记”查询预留

说明：

- 点赞状态由 `TravelNoteLike` 实时聚合，接口层对外返回 `likeCount` 和 `likedByMe`
- 当前不在 `TravelNote` 表上增加冗余 `like_count` 持久化字段

## SpotReview

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL | AUTO_INCREMENT | PRIMARY KEY | 景点评价 id |
| travel_note_id | BIGINT | NOT NULL |  | FOREIGN KEY | 所属游记 id |
| spot_id | BIGINT | NOT NULL |  | FOREIGN KEY | 对应景点 id |
| score | TINYINT | NOT NULL |  | CHECK | 该景点段落评分，范围 1-5 |
| content | MEDIUMBLOB | NOT NULL |  |  | 哈夫曼二进制正文 |
| images | JSON | NOT NULL |  | CHECK | 图片地址数组 |
| display_order | INT | NOT NULL |  |  | 该段在游记内的顺序 |
| created_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP |  | 创建时间 |
| updated_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

约束和索引：

- `travel_note_id` 关联 `TravelNote.id`
- `spot_id` 关联 `Navigation.id`
- `score` 必须在 `[1, 5]` 范围内
- `uk_note_spot (travel_note_id, spot_id)`：同一篇游记内同一景点只能出现一次
- `uk_note_order (travel_note_id, display_order)`：同一篇游记内段落顺序唯一
- `idx_spot_review_spot_created (spot_id, created_at)`：用于景点公共点评区
- `idx_spot_review_note_order (travel_note_id, display_order)`：用于整篇游记拼接

说明：

- `SpotReview` 是游记正文的真实内容源
- `score` 是该条景点段落随发布一起提交的必填评分
- `content` 使用哈夫曼二进制信封存储
- `images` 必须是 JSON 字符串数组，可以为空数组

## Rating Triggers

- `tr_spot_review_after_insert_sync_rating`：新增 `SpotReview` 后，将 `score` 累加到对应景点的 `rating_total`，并同步更新 `rating_count` 与 `rating_avg`
- `tr_spot_review_after_update_sync_rating`：修改 `SpotReview.score` 或 `spot_id` 后，自动回滚旧景点聚合值并刷新新景点聚合值
- `tr_spot_review_after_delete_sync_rating`：删除 `SpotReview` 后，从对应景点聚合值中扣减该条评分，并在计数归零时将 `rating_avg` 重置为 `0.0`

## Token

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL | AUTO_INCREMENT | PRIMARY KEY | 令牌 id |
| user_id | BIGINT | NOT NULL |  | FOREIGN KEY | 关联用户 id |
| token | VARCHAR(255) | NOT NULL |  | UNIQUE | 登录令牌 |
| expired_at | DATETIME | NOT NULL |  |  | 过期时间 |
| revoked_at | DATETIME | NULL | NULL |  | 失效时间 |
| created_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP |  | 创建时间 |

约束：

- `token` 全表唯一
- `user_id` 必须关联到已存在的 `User.id`
