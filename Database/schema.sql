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

CREATE TABLE IF NOT EXISTS `User` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `phone` VARCHAR(11) NOT NULL,
  `password` VARCHAR(255) NOT NULL,
  `nickname` VARCHAR(16) NOT NULL DEFAULT '',
  `tag` JSON NULL DEFAULT NULL,
  `visited_spots` JSON NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `last_login_at` DATETIME NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_user_phone` (`phone`),
  CHECK (
    `tag` IS NULL
    OR (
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
  ),
  CHECK (
    JSON_VALID(`visited_spots`)
    AND JSON_TYPE(`visited_spots`) = 'ARRAY'
    AND JSON_SCHEMA_VALID(
      '{
        "type": "array",
        "items": {
          "type": "integer",
          "minimum": 1
        }
      }',
      `visited_spots`
    )
  )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS `Token` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NOT NULL,
  `token` VARCHAR(255) NOT NULL,
  `expired_at` DATETIME NOT NULL,
  `revoked_at` DATETIME NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_token_token` (`token`),
  KEY `idx_token_user_id` (`user_id`),
  CONSTRAINT `fk_token_user_id`
    FOREIGN KEY (`user_id`) REFERENCES `User`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

DELIMITER $$

DROP TRIGGER IF EXISTS `tr_user_before_insert_set_nickname`$$
DROP TRIGGER IF EXISTS `tr_user_before_update_set_nickname`$$

CREATE TRIGGER `tr_user_before_insert_set_nickname`
BEFORE INSERT ON `User`
FOR EACH ROW
BEGIN
  IF NEW.`nickname` IS NULL OR NEW.`nickname` = '' THEN
    SET NEW.`nickname` = NEW.`phone`;
  END IF;
END$$

CREATE TRIGGER `tr_user_before_update_set_nickname`
BEFORE UPDATE ON `User`
FOR EACH ROW
BEGIN
  IF NEW.`nickname` IS NULL OR NEW.`nickname` = '' THEN
    SET NEW.`nickname` = NEW.`phone`;
  END IF;
END$$

DELIMITER ;

