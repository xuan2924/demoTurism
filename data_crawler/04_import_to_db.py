"""
将清洗后的数据导入 MySQL 数据库
读取 data/final/places.json 和 data/final/edges.json, 写入 scenic_area / place / edge 表
"""

import json
import logging
import os
import random
import sys

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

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


def load_json(name):
    with open(os.path.join(FINAL_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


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


def _chunks(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def main():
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
            db.execute(
                text(
                    """
                    INSERT INTO scenic_area (name, category, city, lat, lng, heat, rating, rating_count, tags, description)
                    VALUES (:name, :category, :city, :lat, :lng, :heat, :rating, 0, :tags, :description)
                    """
                ),
                {
                    "name": p["name"],
                    "category": p["category"],
                    "city": p.get("city"),
                    "lat": p["lat"],
                    "lng": p["lng"],
                    "heat": 0,
                    "rating": 0,
                    "tags": json.dumps(p.get("tags", []), ensure_ascii=False),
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
            child_rows.append(
                {
                    "name": p["name"],
                    "type": p["type"],
                    "category": p["category"],
                    "lat": p["lat"],
                    "lng": p["lng"],
                    "scenic_id": scenic_idx_to_id[p["parent_scenic_idx"]],
                    "heat": 0,
                    "rating": 0,
                    "tags": json.dumps(p.get("tags", []), ensure_ascii=False),
                    "description": "",
                }
            )

        insert_place_sql = text(
            """
            INSERT INTO place (name, type, category, lat, lng, scenic_id, heat, rating, rating_count, tags, description)
            VALUES (:name, :type, :category, :lat, :lng, :scenic_id, :heat, :rating, 0, :tags, :description)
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
            edge_rows.append(
                {
                    "from_id": from_db,
                    "to_id": to_db,
                    "distance": edge["distance"],
                    "ideal_speed": ROAD_SPEED.get(road_type, 1.4),
                    "congestion": round(random.uniform(0.7, 1.0), 2),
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
        log.info("=" * 50)

    except Exception as exc:
        db.rollback()
        log.error("导入失败: %s", exc)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
