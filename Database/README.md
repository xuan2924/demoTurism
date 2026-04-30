Navigation 表字段说明（MySQL 8.0.45）

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL |  | PRIMARY KEY | 景点序号（全局唯一） |
| name | VARCHAR(16) | NOT NULL |  | UNIQUE | 景点名称（全表唯一） |
| initial | CHAR(1) | NOT NULL |  | CHECK (initial >= 'A' AND initial <= 'Z') | 景点名称拼音首字母（大写） |
| rating_avg | DECIMAL(2,1) | NOT NULL | 0.0 | CHECK (rating_avg >= 0.0 AND rating_avg <= 5.0) | 评分均值 |
| rating_count | INT | NOT NULL | 0 | CHECK (rating_count >= 0) | 评分人数 |
| tag | JSON | NOT NULL |  | CHECK (JSON_VALID(tag) AND JSON_LENGTH(tag) >= 1) | 兴趣标签数组（每个景点至少 1 个标签，可多选；取值只能来自下方 15 个候选标签） |
| description | VARCHAR(255) | NOT NULL |  |  | 景点简介（简短描述） |

兴趣标签候选值（15 个，4 字）

- 自然风光
- 人文历史
- 城市漫游
- 休闲放松
- 亲子出游
- 美食探店
- 购物逛街
- 运动健身
- 观光打卡
- 摄影出片
- 学习参观
- 娱乐体验
- 社交聚会
- 深度探索
- 轻松随行

约束

- name 全表唯一
- tag 只能从上述 15 个候选值中选
- tag 可多选，但不可为空（至少 1 个）

User表字段说明
| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL | AUTO_INCREMENT | PRIMARY KEY | 用户序号（全局唯一，自增，从 1 开始） |
| phone | VARCHAR(11) | NOT NULL |  | UNIQUE | 手机号（用于登录，全表唯一） |
| password | VARCHAR(255) | NOT NULL |  |  | 用户密码哈希值 |
| nickname | VARCHAR(16) | NOT NULL | phone | 插入/更新时为空则回填 phone | 用户昵称（未填写时默认同手机号） |
| tag | JSON | NULL | NULL | CHECK (tag IS NULL OR (JSON_VALID(tag) AND JSON_LENGTH(tag) >= 1)) | 用户兴趣标签数组（可多选；取值只能来自上方 15 个候选标签） |
| visited_spots | JSON | NOT NULL |  | CHECK (JSON_VALID(visited_spots)) | 已访问景点 id 数组 |
| created_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP |  | 账户创建时间 |
| updated_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP | ON UPDATE CURRENT_TIMESTAMP | 账户信息更新时间 |
| last_login_at | DATETIME | NULL | NULL |  | 最后登录时间 |

约束

- phone 全表唯一
- tag 只能从上述 15 个候选值中选
- tag 可为空；不为空时可多选且至少 1 个

Token表字段说明
| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL |  | PRIMARY KEY | 令牌序号（全局唯一） |
| user_id | BIGINT | NOT NULL |  | FOREIGN KEY REFERENCES User(id) | 关联用户 id |
| token | VARCHAR(255) | NOT NULL |  | UNIQUE | 用户登录令牌（全表唯一） |
| expired_at | DATETIME | NOT NULL |  |  | 令牌过期时间 |
| revoked_at | DATETIME | NULL | NULL |  | 令牌失效时间（主动注销或作废时记录） |
| created_at | DATETIME | NOT NULL | CURRENT_TIMESTAMP |  | 令牌创建时间 |

约束

- token 全表唯一
- user_id 必须关联到已存在的 User.id
