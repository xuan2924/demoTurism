-- ============================================================
-- 个性化旅游系统 — 数据库建表语句
-- MySQL 8.0.45
-- ============================================================

CREATE DATABASE IF NOT EXISTS tourism_db
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE tourism_db;

-- ------------------------------------------------------------
-- 1. 用户表 (user)
--    存储系统注册用户的基本信息和个性化偏好标签
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS `user` (
    id            INT          PRIMARY KEY AUTO_INCREMENT,
    username      VARCHAR(64)  NOT NULL UNIQUE,
    password_hash VARCHAR(128) NOT NULL,
    email         VARCHAR(128) NOT NULL UNIQUE,
    interests     JSON         NOT NULL DEFAULT ('[]'),
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 2. 景区/校园表 (scenic_area)
--    存储顶层景区、校园节点
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS scenic_area (
    id            INT          PRIMARY KEY AUTO_INCREMENT,
    name          VARCHAR(128) NOT NULL,
    category      VARCHAR(64)  NOT NULL DEFAULT '',
    city          VARCHAR(64)  NULL,
    lat           DOUBLE       NOT NULL,
    lng           DOUBLE       NOT NULL,
    heat          INT          NOT NULL DEFAULT 0,
    rating        DOUBLE       NOT NULL DEFAULT 0.0,
    rating_count  INT          NOT NULL DEFAULT 0,
    tags          JSON         NOT NULL DEFAULT ('[]'),
    description   TEXT         NULL,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_scenic_category (category),
    INDEX idx_scenic_city     (city),
    INDEX idx_scenic_lat_lng  (lat, lng)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 3. 内部地点表 (place)
--    仅存储景区/校园内部地点，edge 只连接这些节点
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS place (
    id            INT          PRIMARY KEY AUTO_INCREMENT,
    scenic_id     INT          NOT NULL,
    name          VARCHAR(128) NOT NULL,
    type          ENUM('building','facility') NOT NULL,
    category      VARCHAR(64)  NOT NULL DEFAULT '',
    lat           DOUBLE       NOT NULL,
    lng           DOUBLE       NOT NULL,
    heat          INT          NOT NULL DEFAULT 0,
    rating        DOUBLE       NOT NULL DEFAULT 0.0,
    rating_count  INT          NOT NULL DEFAULT 0,
    tags          JSON         NOT NULL DEFAULT ('[]'),
    description   TEXT         NULL,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_place_scenic   (scenic_id),
    INDEX idx_place_type     (type),
    INDEX idx_place_category (category),
    INDEX idx_place_lat_lng  (lat, lng),

    FOREIGN KEY (scenic_id) REFERENCES scenic_area(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 4. 道路边表 (edge)
--    存储地图中所有可通行路段，构成加权有向图
--    无向边需插入两条互反记录（from->to 和 to->from）
--    from_id / to_id 仅引用内部地点 place.id
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS edge (
    id            INT          PRIMARY KEY AUTO_INCREMENT,
    from_id       INT          NOT NULL,
    to_id         INT          NOT NULL,

    distance      DOUBLE       NOT NULL CHECK(distance > 0),

    ideal_speed   DOUBLE       NOT NULL DEFAULT 1.4,

    congestion    DOUBLE       NOT NULL DEFAULT 1.0 CHECK(congestion > 0 AND congestion <= 1),

    road_type     ENUM('walk','bike','cart') NOT NULL DEFAULT 'walk',

    UNIQUE(from_id, to_id),
    INDEX idx_edge_from (from_id),
    INDEX idx_edge_to   (to_id),

    FOREIGN KEY (from_id) REFERENCES place(id) ON DELETE CASCADE,
    FOREIGN KEY (to_id)   REFERENCES place(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 5. 日记表 (diary)
--    存储用户发布的旅游日记，关联到 scenic_area
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS diary (
    id              INT          PRIMARY KEY AUTO_INCREMENT,
    user_id         INT          NOT NULL,
    scenic_id       INT          NULL,

    title           VARCHAR(200) NOT NULL,
    content         TEXT         NOT NULL,
    compressed_data BLOB,
    compress_map    JSON,

    views           INT          NOT NULL DEFAULT 0,
    rating          DOUBLE       NOT NULL DEFAULT 0.0,
    rating_count    INT          NOT NULL DEFAULT 0,

    media_urls      JSON         NOT NULL DEFAULT ('[]'),

    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    INDEX idx_diary_user   (user_id),
    INDEX idx_diary_scenic (scenic_id),
    INDEX idx_diary_views  (views DESC),
    INDEX idx_diary_rating (rating DESC),

    FOREIGN KEY (user_id)  REFERENCES `user`(id) ON DELETE CASCADE,
    FOREIGN KEY (scenic_id) REFERENCES scenic_area(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 6. 日记评分表 (diary_rating)
--    记录每位用户对每篇日记的评分，防止重复评分
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS diary_rating (
    id         INT      PRIMARY KEY AUTO_INCREMENT,
    diary_id   INT      NOT NULL,
    user_id    INT      NOT NULL,
    score      DOUBLE   NOT NULL CHECK(score >= 0 AND score <= 5),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE(diary_id, user_id),

    FOREIGN KEY (diary_id) REFERENCES diary(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id)  REFERENCES `user`(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 7. 美食表 (food)
--    归属于景区/校园，而不是内部地点
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS food (
    id           INT          PRIMARY KEY AUTO_INCREMENT,
    scenic_id    INT          NOT NULL,
    name         VARCHAR(128) NOT NULL,
    cuisine      VARCHAR(64)  NOT NULL,
    price_range  VARCHAR(20)  NULL,
    rating       DOUBLE       NOT NULL DEFAULT 0.0,
    rating_count INT          NOT NULL DEFAULT 0,
    description  TEXT         NULL,
    image_url    VARCHAR(500) NULL,
    tags         JSON         NOT NULL DEFAULT ('[]'),
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,

    INDEX idx_food_scenic  (scenic_id),
    INDEX idx_food_cuisine (cuisine),

    FOREIGN KEY (scenic_id) REFERENCES scenic_area(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
