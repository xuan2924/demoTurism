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