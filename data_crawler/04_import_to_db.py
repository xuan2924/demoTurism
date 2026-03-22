"""
将清洗后的数据导入 MySQL 数据库
读取 data/final/places.json 和 data/final/edges.json, 写入 place 和 edge 表

运行 (从项目根目录):
  cd backend && python -m data_crawler.04_import_to_db
或 (从 data_crawler 目录, 需要 backend 在 sys.path):
  python 04_import_to_db.py

前提: 数据库已建表 (schema.sql 已执行)
"""

import json
import os
import sys
import random
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)

# 让 import backend 模块可用
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(os.path.dirname(SCRIPT_DIR), "backend")
sys.path.insert(0, BACKEND_DIR)

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from config import FINAL_DIR

ROAD_SPEED = {"walk": 1.4, "bike": 4.0, "cart": 2.5}


def load_json(name):
    path = os.path.join(FINAL_DIR, name)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_engine():
    """读取 backend/.env 中的 DATABASE_URL"""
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
        db_url = "mysql+pymysql://root:password@localhost:3306/tourism_db"
    log.info("DATABASE_URL: %s", db_url[:40] + "...")
    return create_engine(db_url)


def main():
    places_data = load_json("places.json")
    edges_data = load_json("edges.json")

    engine = get_engine()
    Session = sessionmaker(bind=engine)
    db = Session()

    try:
        # 清空旧数据 (edge 先删, 有外键)
        db.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        db.execute(text("TRUNCATE TABLE edge"))
        db.execute(text("TRUNCATE TABLE food"))
        db.execute(text("TRUNCATE TABLE diary"))
        db.execute(text("TRUNCATE TABLE diary_rating"))
        db.execute(text("TRUNCATE TABLE place"))
        db.execute(text("SET FOREIGN_KEY_CHECKS=1"))
        db.commit()
        log.info("已清空旧数据")

        # ── 1. 插入 place ───────────────────────────────────
        # 先插 scenic (parent_id=NULL), 再插子节点
        idx_to_db_id = {}
        scenic_indices = [i for i, p in enumerate(places_data) if p["type"] == "scenic"]
        child_indices = [i for i, p in enumerate(places_data) if p["type"] != "scenic"]

        for idx in scenic_indices:
            p = places_data[idx]
            db.execute(text("""
                INSERT INTO place (name, type, category, lat, lng, parent_id,
                                   heat, rating, rating_count, tags, description)
                VALUES (:name, :type, :cat, :lat, :lng, NULL,
                        :heat, :rating, 0, :tags, :desc)
            """), {
                "name": p["name"],
                "type": p["type"],
                "cat": p["category"],
                "lat": p["lat"],
                "lng": p["lng"],
                "heat": random.randint(50, 500),
                "rating": round(random.uniform(3.5, 5.0), 1),
                "tags": json.dumps(p.get("tags", []), ensure_ascii=False),
                "desc": f"{p['name']}简介",
            })
            db.flush()
            row = db.execute(text("SELECT LAST_INSERT_ID()")).scalar()
            idx_to_db_id[idx] = row

        log.info("已插入 %d 个顶层景区/校园", len(scenic_indices))

        # 子节点
        batch = []
        for idx in child_indices:
            p = places_data[idx]
            scenic_idx = p.get("parent_scenic_idx")
            parent_db_id = idx_to_db_id.get(scenic_idx) if scenic_idx is not None else None
            batch.append({
                "name": p["name"],
                "type": p["type"],
                "cat": p["category"],
                "lat": p["lat"],
                "lng": p["lng"],
                "parent_id": parent_db_id,
                "heat": random.randint(0, 200),
                "rating": round(random.uniform(2.5, 5.0), 1),
                "tags": json.dumps(p.get("tags", []), ensure_ascii=False),
                "desc": "",
            })

        # 批量插入子节点并记录 ID
        for b in batch:
            db.execute(text("""
                INSERT INTO place (name, type, category, lat, lng, parent_id,
                                   heat, rating, rating_count, tags, description)
                VALUES (:name, :type, :cat, :lat, :lng, :parent_id,
                        :heat, :rating, 0, :tags, :desc)
            """), b)

        db.flush()
        db.commit()

        # 重新查询获取所有 place 的 ID (按插入顺序)
        rows = db.execute(text("SELECT id FROM place ORDER BY id")).fetchall()
        for i, row in enumerate(rows):
            idx_to_db_id[i] = row[0]

        log.info("已插入 %d 个子节点, 总 place = %d",
                 len(child_indices), len(rows))

        # ── 2. 插入 edge ───────────────────────────────────
        edge_count = 0
        seen = set()
        for e in edges_data:
            from_db = idx_to_db_id.get(e["from_idx"])
            to_db = idx_to_db_id.get(e["to_idx"])
            if not from_db or not to_db or from_db == to_db:
                continue
            if e["distance"] <= 0:
                continue
            key = (from_db, to_db)
            if key in seen:
                continue
            seen.add(key)

            rt = e.get("road_type", "walk")
            speed = ROAD_SPEED.get(rt, 1.4)
            cong = round(random.uniform(0.7, 1.0), 2)

            db.execute(text("""
                INSERT INTO edge (from_id, to_id, distance, ideal_speed, congestion, road_type)
                VALUES (:f, :t, :d, :s, :c, :r)
            """), {"f": from_db, "t": to_db, "d": e["distance"],
                   "s": speed, "c": cong, "r": rt})
            edge_count += 1

        db.commit()
        log.info("已插入 %d 条边", edge_count)

        # ── 统计 ───────────────────────────────────────────
        scenic_n = db.execute(text(
            "SELECT COUNT(*) FROM place WHERE type='scenic'")).scalar()
        building_n = db.execute(text(
            "SELECT COUNT(*) FROM place WHERE type='building'")).scalar()
        facility_n = db.execute(text(
            "SELECT COUNT(*) FROM place WHERE type='facility'")).scalar()
        edge_n = db.execute(text("SELECT COUNT(*) FROM edge")).scalar()
        cat_n = db.execute(text(
            "SELECT COUNT(DISTINCT category) FROM place WHERE type='facility'"
        )).scalar()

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
