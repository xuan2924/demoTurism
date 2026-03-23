"""
使用高德地图周边搜索 API 爬取每个景区/校园的内部 POI (建筑物+设施)
运行: python 01_crawl_pois.py
"""

import json
import os
import time
import requests
import logging
from config import (
    AMAP_API_KEY, AMAP_AROUND_SEARCH,
    POI_SEARCH_RADIUS, REQUEST_DELAY, POIS_DIR, DATA_DIR
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)

BUILDING_TYPES = "|".join([
    "110000",  # 风景名胜
    "120000",  # 商务住宅
    "140100",  # 科技馆
    "140200",  # 展览馆
    "140300",  # 会展中心
    "140400",  # 美术馆
    "140500",  # 图书馆
    "140600",  # 博物馆
    "140700",  # 档案馆
    "140900",  # 体育场馆
    "141200",  # 学校
    "141300",  # 科研机构
])

FACILITY_TYPES = "|".join([
    "050000",  # 餐饮服务
    "060000",  # 购物服务
    "070000",  # 生活服务
    "080000",  # 体育休闲
    "090000",  # 医疗保健
    "200000",  # 公共设施 (含公厕)
])


def search_around(location: str, types: str, page: int = 1) -> dict:
    params = {
        "key": AMAP_API_KEY,
        "location": location,
        "types": types,
        "radius": POI_SEARCH_RADIUS,
        "offset": 25,
        "page": page,
        "extensions": "base",
    }
    resp = requests.get(AMAP_AROUND_SEARCH, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()


def fetch_all_pages(location: str, types: str, label: str) -> list:
    """分页获取某类 POI, 最多 200 条"""
    results = []
    for page in range(1, 9):
        data = search_around(location, types, page=page)
        if data.get("status") != "1":
            log.warning("API error: %s", data.get("info"))
            break
        pois = data.get("pois", [])
        if not pois:
            break
        for poi in pois:
            loc = poi.get("location", "")
            if not loc:
                continue
            lng_s, lat_s = loc.split(",")
            results.append({
                "amap_id": poi.get("id"),
                "name": poi.get("name"),
                "group": label,
                "amap_type": poi.get("type", ""),
                "typecode": poi.get("typecode", ""),
                "address": poi.get("address", ""),
                "lat": float(lat_s),
                "lng": float(lng_s),
                "distance": float(poi.get("distance", 0)),
            })
        total = int(data.get("count", 0))
        if page * 25 >= total:
            break
        time.sleep(REQUEST_DELAY)
    return results


def crawl_one(scenic: dict, index: int):
    location = f"{scenic['lng']},{scenic['lat']}"
    buildings = fetch_all_pages(location, BUILDING_TYPES, "building")
    time.sleep(REQUEST_DELAY)
    facilities = fetch_all_pages(location, FACILITY_TYPES, "facility")

    out = {
        "scenic": scenic,
        "buildings": buildings,
        "facilities": facilities,
    }
    path = os.path.join(POIS_DIR, f"{index}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    return len(buildings), len(facilities)


def main():
    os.makedirs(POIS_DIR, exist_ok=True)
    scenic_path = os.path.join(DATA_DIR, "scenic_list.json")
    with open(scenic_path, "r", encoding="utf-8") as f:
        scenic_list = json.load(f)

    log.info("共 %d 个景区/校园, 开始爬取 POI ...", len(scenic_list))

    stats = {"total_buildings": 0, "total_facilities": 0}
    for i, scenic in enumerate(scenic_list):
        try:
            nb, nf = crawl_one(scenic, i)
            stats["total_buildings"] += nb
            stats["total_facilities"] += nf
            log.info("[%d/%d] %s  建筑=%d 设施=%d",
                     i + 1, len(scenic_list), scenic["name"], nb, nf)
        except Exception as e:
            log.error("[%d] %s 失败: %s", i, scenic["name"], e)
        time.sleep(REQUEST_DELAY)

    log.info("== 完成 == 建筑: %d, 设施: %d",
             stats["total_buildings"], stats["total_facilities"])


if __name__ == "__main__":
    main()
