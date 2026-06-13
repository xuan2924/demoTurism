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
  `rating_total` INT NOT NULL DEFAULT 0,
  `rating_count` INT NOT NULL DEFAULT 0,
  `tag` JSON NOT NULL,
  `description` VARCHAR(255) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_navigation_name` (`name`),
  CHECK (`initial` >= 'A' AND `initial` <= 'Z'),
  CHECK (`rating_avg` >= 0.0 AND `rating_avg` <= 5.0),
  CHECK (`rating_total` >= 0),
  CHECK (`rating_count` >= 0),
  CHECK (
    JSON_VALID(`tag`)
    AND JSON_TYPE(`tag`) = 'ARRAY'
    AND JSON_SCHEMA_VALID(
      '{
        "type": "array",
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

CREATE TABLE IF NOT EXISTS `TravelNote` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NOT NULL,
  `title` VARCHAR(100) NOT NULL,
  `cover_image` VARCHAR(255) NULL DEFAULT NULL,
  `intro` MEDIUMBLOB NOT NULL,
  `outro` MEDIUMBLOB NOT NULL,
  `outro_video` VARCHAR(255) NULL DEFAULT NULL,
  `rating_avg` DECIMAL(2,1) NOT NULL DEFAULT 0.0,
  `rating_count` INT NOT NULL DEFAULT 0,
  `view_count` INT NOT NULL DEFAULT 0,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_travel_note_user_created` (`user_id`, `created_at`),
  CHECK (`rating_avg` >= 0.0 AND `rating_avg` <= 5.0),
  CHECK (`rating_count` >= 0),
  CHECK (`view_count` >= 0),
  CONSTRAINT `fk_travel_note_user_id`
    FOREIGN KEY (`user_id`) REFERENCES `User`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS `TravelNoteLike` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `travel_note_id` BIGINT NOT NULL,
  `user_id` BIGINT NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_travel_note_like_note_user` (`travel_note_id`, `user_id`),
  KEY `idx_travel_note_like_note` (`travel_note_id`),
  KEY `idx_travel_note_like_user` (`user_id`),
  CONSTRAINT `fk_travel_note_like_note_id`
    FOREIGN KEY (`travel_note_id`) REFERENCES `TravelNote`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT `fk_travel_note_like_user_id`
    FOREIGN KEY (`user_id`) REFERENCES `User`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS `TravelNoteRating` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `travel_note_id` BIGINT NOT NULL,
  `user_id` BIGINT NOT NULL,
  `score` INT NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_travel_note_rating_note_user` (`travel_note_id`, `user_id`),
  KEY `idx_travel_note_rating_note` (`travel_note_id`),
  KEY `idx_travel_note_rating_user` (`user_id`),
  CHECK (`score` >= 1 AND `score` <= 5),
  CONSTRAINT `fk_travel_note_rating_note_id`
    FOREIGN KEY (`travel_note_id`) REFERENCES `TravelNote`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT `fk_travel_note_rating_user_id`
    FOREIGN KEY (`user_id`) REFERENCES `User`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS `SpotReview` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `travel_note_id` BIGINT NOT NULL,
  `spot_id` BIGINT NOT NULL,
  `navigation_id` BIGINT NULL DEFAULT NULL,
  `internal_point_id` BIGINT NULL DEFAULT NULL,
  `internal_point_name` VARCHAR(100) NULL DEFAULT NULL,
  `score` TINYINT NOT NULL,
  `content` MEDIUMBLOB NOT NULL,
  `images` JSON NOT NULL,
  `display_order` INT NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_note_spot_internal` (`travel_note_id`, `spot_id`, `internal_point_id`),
  UNIQUE KEY `uk_note_order` (`travel_note_id`, `display_order`),
  KEY `idx_spot_review_spot_created` (`spot_id`, `created_at`),
  KEY `idx_spot_review_note_order` (`travel_note_id`, `display_order`),
  CONSTRAINT `fk_spot_review_travel_note_id`
    FOREIGN KEY (`travel_note_id`) REFERENCES `TravelNote`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT `fk_spot_review_spot_id`
    FOREIGN KEY (`spot_id`) REFERENCES `Navigation`(`id`)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CONSTRAINT `fk_spot_review_navigation_id`
    FOREIGN KEY (`navigation_id`) REFERENCES `Navigation`(`id`)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CHECK (`display_order` > 0),
  CHECK (`score` >= 1 AND `score` <= 5),
  CHECK (
    JSON_VALID(`images`)
    AND JSON_TYPE(`images`) = 'ARRAY'
    AND JSON_SCHEMA_VALID(
      '{
        "type": "array",
        "items": {
          "type": "string"
        }
      }',
      `images`
    )
  )
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS `Trip` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `user_id` BIGINT NOT NULL,
  `spot_id` BIGINT NOT NULL,
  `title` VARCHAR(100) NOT NULL,
  `source` VARCHAR(16) NOT NULL,
  `strategy` VARCHAR(16) NULL DEFAULT NULL,
  `status` VARCHAR(16) NOT NULL DEFAULT 'planned',
  `total_distance` INT NULL DEFAULT NULL,
  `total_duration` INT NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_trip_user_updated` (`user_id`, `updated_at`),
  KEY `idx_trip_spot` (`spot_id`),
  CONSTRAINT `fk_trip_user_id`
    FOREIGN KEY (`user_id`) REFERENCES `User`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT `fk_trip_spot_id`
    FOREIGN KEY (`spot_id`) REFERENCES `Navigation`(`id`)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CHECK (`source` IN ('navigation', 'manual')),
  CHECK (`status` IN ('planned', 'active', 'completed')),
  CHECK (`total_distance` IS NULL OR `total_distance` >= 0),
  CHECK (`total_duration` IS NULL OR `total_duration` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS `TripSegment` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `trip_id` BIGINT NOT NULL,
  `spot_id` BIGINT NOT NULL,
  `spot_name` VARCHAR(100) NOT NULL,
  `display_order` INT NOT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_trip_segment_order` (`trip_id`, `display_order`),
  KEY `idx_trip_segment_trip_order` (`trip_id`, `display_order`),
  KEY `idx_trip_segment_spot` (`spot_id`),
  CONSTRAINT `fk_trip_segment_trip_id`
    FOREIGN KEY (`trip_id`) REFERENCES `Trip`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT `fk_trip_segment_spot_id`
    FOREIGN KEY (`spot_id`) REFERENCES `Navigation`(`id`)
    ON UPDATE CASCADE
    ON DELETE RESTRICT,
  CHECK (`display_order` > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS `TripStop` (
  `id` BIGINT NOT NULL AUTO_INCREMENT,
  `trip_id` BIGINT NOT NULL,
  `segment_id` BIGINT NULL DEFAULT NULL,
  `internal_point_id` BIGINT NOT NULL,
  `internal_point_name` VARCHAR(100) NOT NULL,
  `display_order` INT NOT NULL,
  `checked_in` BOOLEAN NOT NULL DEFAULT FALSE,
  `checked_in_at` DATETIME NULL DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_trip_stop_segment_internal_point` (`segment_id`, `internal_point_id`),
  UNIQUE KEY `uk_trip_stop_segment_order` (`segment_id`, `display_order`),
  KEY `idx_trip_stop_trip_order` (`trip_id`, `display_order`),
  KEY `idx_trip_stop_segment_order` (`segment_id`, `display_order`),
  CONSTRAINT `fk_trip_stop_trip_id`
    FOREIGN KEY (`trip_id`) REFERENCES `Trip`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CONSTRAINT `fk_trip_stop_segment_id`
    FOREIGN KEY (`segment_id`) REFERENCES `TripSegment`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  CHECK (`display_order` > 0)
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
DROP TRIGGER IF EXISTS `tr_spot_review_after_insert_sync_rating`$$
DROP TRIGGER IF EXISTS `tr_spot_review_after_update_sync_rating`$$
DROP TRIGGER IF EXISTS `tr_spot_review_after_delete_sync_rating`$$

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

CREATE TRIGGER `tr_spot_review_after_insert_sync_rating`
AFTER INSERT ON `SpotReview`
FOR EACH ROW
BEGIN
  UPDATE `Navigation`
  SET
    `rating_total` = `rating_total` + NEW.`score`,
    `rating_count` = `rating_count` + 1,
    `rating_avg` = ROUND((`rating_total` + NEW.`score`) / (`rating_count` + 1), 1)
  WHERE `id` = NEW.`spot_id`;
END$$

CREATE TRIGGER `tr_spot_review_after_update_sync_rating`
AFTER UPDATE ON `SpotReview`
FOR EACH ROW
BEGIN
  IF OLD.`spot_id` = NEW.`spot_id` THEN
    IF OLD.`score` <> NEW.`score` THEN
      UPDATE `Navigation`
      SET
        `rating_total` = `rating_total` - OLD.`score` + NEW.`score`,
        `rating_avg` = ROUND((`rating_total` - OLD.`score` + NEW.`score`) / `rating_count`, 1)
      WHERE `id` = NEW.`spot_id`;
    END IF;
  ELSE
    UPDATE `Navigation`
    SET
      `rating_total` = `rating_total` - OLD.`score`,
      `rating_count` = `rating_count` - 1,
      `rating_avg` = CASE
        WHEN `rating_count` - 1 <= 0 THEN 0.0
        ELSE ROUND((`rating_total` - OLD.`score`) / (`rating_count` - 1), 1)
      END
    WHERE `id` = OLD.`spot_id`;

    UPDATE `Navigation`
    SET
      `rating_total` = `rating_total` + NEW.`score`,
      `rating_count` = `rating_count` + 1,
      `rating_avg` = ROUND((`rating_total` + NEW.`score`) / (`rating_count` + 1), 1)
    WHERE `id` = NEW.`spot_id`;
  END IF;
END$$

CREATE TRIGGER `tr_spot_review_after_delete_sync_rating`
AFTER DELETE ON `SpotReview`
FOR EACH ROW
BEGIN
  UPDATE `Navigation`
  SET
    `rating_total` = `rating_total` - OLD.`score`,
    `rating_count` = `rating_count` - 1,
    `rating_avg` = CASE
      WHEN `rating_count` - 1 <= 0 THEN 0.0
      ELSE ROUND((`rating_total` - OLD.`score`) / (`rating_count` - 1), 1)
    END
  WHERE `id` = OLD.`spot_id`;
END$$

DELIMITER ;
