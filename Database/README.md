Navigation 表字段说明（MySQL 8.0.45）

| 字段名 | 类型 | NULL | 默认值 | 约束 | 说明 |
| --- | --- | --- | --- | --- | --- |
| id | BIGINT | NOT NULL |  | PRIMARY KEY | 景点序号（全局唯一） |
| name | VARCHAR(16) | NOT NULL |  |  | 景点名称 |
| initial | CHAR(1) | NOT NULL |  | CHECK (initial >= 'A' AND initial <= 'Z') | 景点名称拼音首字母（大写） |
| rating_avg | DECIMAL(2,1) | NOT NULL | 0.0 | CHECK (rating_avg >= 0.0 AND rating_avg <= 5.0) | 评分均值 |
| rating_count | INT | NOT NULL | 0 | CHECK (rating_count >= 0) | 评分人数 |