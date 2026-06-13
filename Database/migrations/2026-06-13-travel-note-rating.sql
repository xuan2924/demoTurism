-- 游记评分和浏览量功能迁移
-- 执行时间：2026-06-13

USE `trip`;

-- 1. TravelNote 表添加评分和浏览量字段
ALTER TABLE `TravelNote`
  ADD COLUMN `rating_avg` DECIMAL(2,1) NOT NULL DEFAULT 0.0 AFTER `outro`,
  ADD COLUMN `rating_count` INT NOT NULL DEFAULT 0 AFTER `rating_avg`,
  ADD COLUMN `view_count` INT NOT NULL DEFAULT 0 AFTER `rating_count`,
  ADD CHECK (`rating_avg` >= 0.0 AND `rating_avg` <= 5.0),
  ADD CHECK (`rating_count` >= 0),
  ADD CHECK (`view_count` >= 0);

-- 2. 创建 TravelNoteRating 表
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

-- 3. 为现有游记初始化评分数据（可选）
UPDATE `TravelNote` SET `rating_avg` = 4.5, `rating_count` = 10, `view_count` = 150 WHERE `id` = 1001;
UPDATE `TravelNote` SET `rating_avg` = 4.3, `rating_count` = 8, `view_count` = 120 WHERE `id` = 1002;
UPDATE `TravelNote` SET `rating_avg` = 4.7, `rating_count` = 6, `view_count` = 95 WHERE `id` = 1003;
UPDATE `TravelNote` SET `rating_avg` = 4.4, `rating_count` = 7, `view_count` = 110 WHERE `id` = 1004;
UPDATE `TravelNote` SET `rating_avg` = 4.8, `rating_count` = 5, `view_count` = 80 WHERE `id` = 1005;
UPDATE `TravelNote` SET `rating_avg` = 4.2, `rating_count` = 9, `view_count` = 130 WHERE `id` = 1006;
