-- MySQL 8.0.45

CREATE DATABASE IF NOT EXISTS `trip`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE `trip`;

CREATE TABLE IF NOT EXISTS `Navigation` (
  `id` BIGINT NOT NULL,
  `name` VARCHAR(16) NOT NULL,
  `initial` CHAR(1) NOT NULL,
  `rating_avg` DECIMAL(2,1) NOT NULL DEFAULT 0.0,
  `rating_count` INT NOT NULL DEFAULT 0,
  `tag` JSON NOT NULL,
  `description` VARCHAR(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_navigation_name` (`name`),
  CHECK (`initial` >= 'A' AND `initial` <= 'Z'),
  CHECK (`rating_avg` >= 0.0 AND `rating_avg` <= 5.0),
  CHECK (`rating_count` >= 0),
  CHECK (
    JSON_VALID(`tag`)
    AND JSON_TYPE(`tag`) = 'ARRAY'
    AND JSON_SCHEMA_VALID(
      '{
        "type": "array",
        "minItems": 1,
        "items": {
          "type": "string",
          "enum": [
            "自然风光",
            "人文历史",
            "城市漫游",
            "休闲放松",
            "亲子出游",
            "美食探店",
            "购物逛街",
            "运动健身",
            "观光打卡",
            "摄影出片",
            "学习参观",
            "娱乐体验",
            "社交聚会",
            "深度探索",
            "轻松随行"
          ]
        }
      }',
      `tag`
    )
  )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

