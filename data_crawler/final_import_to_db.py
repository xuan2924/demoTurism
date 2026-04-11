"""
将清洗后的数据导入 MySQL 数据库
读取 data/final/places.json 和 data/final/edges.json, 写入 scenic_area / place / edge 表
"""

import json
import logging
import os
import random
import hashlib
import sys

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from .config import FINAL_DIR
# 添加坐标转换支持
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from utils.coordinate_converter import CoordinateConverter

try:
    from config import FINAL_DIR
except ImportError:
    # Fallback if config.py fails due to missing API keys
    import os
    from pathlib import Path
    FINAL_DIR = str(Path(__file__).parent / "data" / "final")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "backend")
sys.path.insert(0, BACKEND_DIR)

ROAD_SPEED = {"walk": 1.4, "bike": 4.0, "cart": 2.5}
BATCH_SIZE = 1000

SCENIC_TAG_POOL = ["热门推荐", "休闲放松", "拍照打卡", "亲子友好", "交通便利"]
SCHOOL_TAG_POOL = ["校园风光", "学术氛围", "人文历史", "生活便利", "体育活动"]


def load_json(name):
    with open(os.path.join(FINAL_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


def _stable_int(s: str) -> int:
    return int.from_bytes(hashlib.md5(s.encode("utf-8")).digest()[:4], "big")


def fake_metrics(key: str, *, is_scenic: bool) -> tuple[int, float, int]:
    r = random.Random(_stable_int(key))
    if is_scenic:
        heat = r.randint(2000, 200000)
        rating_count = r.randint(200, 50000)
        rating = round(r.uniform(3.6, 4.9), 1)
    else:
        heat = r.randint(50, 30000)
        rating_count = r.randint(10, 20000)
        rating = round(r.uniform(3.2, 4.8), 1)
    return heat, rating, rating_count


def fake_tags(key: str, pool: list[str]) -> list[str]:
    r = random.Random(_stable_int(f"tags::{key}"))
    k = r.randint(2, 3) if len(pool) >= 3 else min(2, len(pool))
    if k <= 0:
        return []
    return r.sample(pool, k=k)


def fake_edge_fields(
    *,
    from_id: int,
    to_id: int,
    road_type: str,
    distance: float,
) -> tuple[float, float]:
    r = random.Random(_stable_int(f"edge::{from_id}->{to_id}::{road_type}::{distance}"))
    base_speed = ROAD_SPEED.get(road_type, 1.4)
    ideal_speed = round(base_speed * r.uniform(0.9, 1.1), 2)
    congestion = round(r.uniform(0.6, 1.0), 2)
    return ideal_speed, congestion


def get_engine():
    env_path = os.path.join(BACKEND_DIR, ".env")
    db_url = None
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("DATABASE_URL="):
                    db_url = line.split("=", 1)[1].strip().strip('"').strip("'")
                    break
    if not db_url:
        db_url = "mysql+pymysql://root:123456@localhost:3306/tourism_db"
    log.info("DATABASE_URL: %s", db_url[:40] + "...")
    return create_engine(db_url)


def convert_coordinates_if_needed(lat, lng):
    """如果坐标是GCJ-02，转换为WGS84"""
    try:
        # 检测是否为GCJ-02坐标（通过偏移量简单判断）
        wgs84_lat, wgs84_lng = CoordinateConverter.gcj02_to_wgs84(lat, lng)
        lat_offset = abs(lat - wgs84_lat)
        lng_offset = abs(lng - wgs84_lng)
        
        # 如果偏移量较大，说明是GCJ-02坐标，需要转换
        if lat_offset > 0.001 or lng_offset > 0.001:
            log.debug(f"转换坐标: {lat}, {lng} -> {wgs84_lat}, {wgs84_lng}")
            return wgs84_lat, wgs84_lng
        else:
            # 如果偏移量很小，可能已经是WGS84坐标
            return lat, lng
    except Exception as e:
        log.warning(f"坐标转换失败: {e}, 使用原始坐标")
        return lat, lng


def _chunks(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def import_scenic_area():
    places_data = load_json("places.json")
    edges_data = load_json("edges.json")

    scenic_indices = [i for i, p in enumerate(places_data) if p["type"] == "scenic"]
    child_indices = [i for i, p in enumerate(places_data) if p["type"] != "scenic"]

    engine = get_engine()
    Session = sessionmaker(bind=engine)
    db = Session()

    try:
        db.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        db.execute(text("TRUNCATE TABLE edge"))
        db.execute(text("TRUNCATE TABLE food"))
        db.execute(text("TRUNCATE TABLE diary"))
        db.execute(text("TRUNCATE TABLE place"))
        db.execute(text("TRUNCATE TABLE scenic_area"))
        db.execute(text("SET FOREIGN_KEY_CHECKS=1"))
        db.commit()
        log.info("已清空旧数据")

        idx_to_db_id = {}
        scenic_idx_to_id = {}

        for idx in scenic_indices:
            p = places_data[idx]
            
            # 转换坐标从GCJ-02到WGS84
            original_lat, original_lng = p["lat"], p["lng"]
            converted_lat, converted_lng = convert_coordinates_if_needed(original_lat, original_lng)
            
            heat, rating, rating_count = fake_metrics(
                f"scenic::{p.get('name','')}::{p.get('city','')}::{converted_lat}::{converted_lng}",
                is_scenic=True,
            )
            is_school = str(p.get("category", "")).strip() == "学校"
            scenic_tags = fake_tags(
                f"scenic::{p.get('name','')}::{p.get('city','')}",
                SCHOOL_TAG_POOL if is_school else SCENIC_TAG_POOL,
            )
            db.execute(
                text(
                    """
                    INSERT INTO scenic_area (name, category, city, lat, lng, heat, rating, rating_count, tags, description)
                    VALUES (:name, :category, :city, :lat, :lng, :heat, :rating, :rating_count, :tags, :description)
                    """
                ),
                {
                    "name": p["name"],
                    "category": p["category"],
                    "city": p.get("city"),
                    "lat": converted_lat,  # 使用转换后的坐标
                    "lng": converted_lng,  # 使用转换后的坐标
                    "heat": heat,
                    "rating": rating,
                    "rating_count": rating_count,
                    "tags": json.dumps(scenic_tags, ensure_ascii=False),
                    "description": f"{p['name']}简介",
                },
            )
            db.flush()
            scenic_id = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
            scenic_idx_to_id[p["_scenic_idx"]] = scenic_id
            idx_to_db_id[idx] = scenic_id
        db.commit()
        log.info("已插入 %d 个景区/校园", len(scenic_indices))

        child_rows = []
        for idx in child_indices:
            p = places_data[idx]
            
            # 转换坐标从GCJ-02到WGS84
            original_lat, original_lng = p["lat"], p["lng"]
            converted_lat, converted_lng = convert_coordinates_if_needed(original_lat, original_lng)
            
            heat, rating, rating_count = fake_metrics(
                f"place::{p.get('name','')}::{p.get('type','')}::{p.get('category','')}::{converted_lat}::{converted_lng}::{p.get('parent_scenic_idx')}",
                is_scenic=False,
            )
            child_rows.append(
                {
                    "name": p["name"],
                    "type": p["type"],
                    "category": p["category"],
                    "lat": converted_lat,  # 使用转换后的坐标
                    "lng": converted_lng,  # 使用转换后的坐标
                    "scenic_id": scenic_idx_to_id[p["parent_scenic_idx"]],
                    "heat": heat,
                    "rating": rating,
                    "rating_count": rating_count,
                    "tags": json.dumps(p.get("tags", []), ensure_ascii=False),
                    "description": "",
                }
            )

        insert_place_sql = text(
            """
            INSERT INTO place (name, type, category, lat, lng, scenic_id, heat, rating, rating_count, tags, description)
            VALUES (:name, :type, :category, :lat, :lng, :scenic_id, :heat, :rating, :rating_count, :tags, :description)
            """
        )
        inserted = 0
        for chunk in _chunks(child_rows, BATCH_SIZE):
            db.execute(insert_place_sql, chunk)
            db.commit()
            inserted += len(chunk)
            log.info("已插入内部地点 %d / %d", inserted, len(child_rows))

        place_ids = [
            row[0]
            for row in db.execute(text("SELECT id FROM place ORDER BY id")).fetchall()
        ]
        for idx, place_id in zip(child_indices, place_ids):
            idx_to_db_id[idx] = place_id
        log.info("已插入 %d 个内部地点", len(place_ids))

        insert_edge_sql = text(
            """
            INSERT INTO edge (from_id, to_id, distance, ideal_speed, congestion, road_type)
            VALUES (:from_id, :to_id, :distance, :ideal_speed, :congestion, :road_type)
            """
        )
        edge_rows = []
        seen = set()
        for edge in edges_data:
            from_db = idx_to_db_id.get(edge["from_idx"])
            to_db = idx_to_db_id.get(edge["to_idx"])
            if not from_db or not to_db or from_db == to_db or edge["distance"] <= 0:
                continue
            key = (from_db, to_db)
            if key in seen:
                continue
            seen.add(key)
            road_type = edge.get("road_type", "walk")
            ideal_speed, congestion = fake_edge_fields(
                from_id=from_db,
                to_id=to_db,
                road_type=road_type,
                distance=edge["distance"],
            )
            edge_rows.append(
                {
                    "from_id": from_db,
                    "to_id": to_db,
                    "distance": edge["distance"],
                    "ideal_speed": ideal_speed,
                    "congestion": congestion,
                    "road_type": road_type,
                }
            )

        inserted = 0
        for chunk in _chunks(edge_rows, BATCH_SIZE):
            db.execute(insert_edge_sql, chunk)
            db.commit()
            inserted += len(chunk)
            log.info("已插入边 %d / %d", inserted, len(edge_rows))

        scenic_n = db.execute(text("SELECT COUNT(*) FROM scenic_area")).scalar()
        building_n = db.execute(
            text("SELECT COUNT(*) FROM place WHERE type='building'")
        ).scalar()
        facility_n = db.execute(
            text("SELECT COUNT(*) FROM place WHERE type='facility'")
        ).scalar()
        edge_n = db.execute(text("SELECT COUNT(*) FROM edge")).scalar()
        cat_n = db.execute(
            text("SELECT COUNT(DISTINCT category) FROM place WHERE type='facility'")
        ).scalar()

        log.info("=" * 50)
        log.info("导入完成:")
        log.info("  景区/校园: %d", scenic_n)
        log.info("  建筑物: %d", building_n)
        log.info("  设施: %d (类别: %d 种)", facility_n, cat_n)
        log.info("  边: %d", edge_n)
        log.info("  所有坐标已从GCJ-02转换为WGS84")
        log.info("=" * 50)

    except Exception as exc:
        db.rollback()
        log.error("导入失败: %s", exc)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    import_scenic_area()
