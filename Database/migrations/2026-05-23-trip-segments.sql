USE `trip`;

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

ALTER TABLE `TripStop`
  ADD COLUMN `segment_id` BIGINT NULL DEFAULT NULL AFTER `trip_id`;

ALTER TABLE `TripStop`
  ADD KEY `idx_trip_stop_segment_order` (`segment_id`, `display_order`);

ALTER TABLE `TripStop`
  DROP INDEX `uk_trip_stop_internal_point`;

ALTER TABLE `TripStop`
  DROP INDEX `uk_trip_stop_order`;

ALTER TABLE `TripStop`
  ADD UNIQUE KEY `uk_trip_stop_segment_internal_point` (`segment_id`, `internal_point_id`);

ALTER TABLE `TripStop`
  ADD UNIQUE KEY `uk_trip_stop_segment_order` (`segment_id`, `display_order`);

ALTER TABLE `TripStop`
  ADD CONSTRAINT `fk_trip_stop_segment_id`
    FOREIGN KEY (`segment_id`) REFERENCES `TripSegment`(`id`)
    ON UPDATE CASCADE
    ON DELETE CASCADE;
