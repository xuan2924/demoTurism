"""
使用 OpenStreetMap Overpass API 爬取每个景区/校园的内部道路网络
运行: python 02_crawl_roads.py
"""

import json
import os
import math
import time
import requests
import logging
from config import OVERPASS_DELAY, POI_SEARCH_RADIUS, ROADS_DIR, DATA_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)

# 由半径（米）换算为经纬度偏移量：1° ≈ 111km
BBOX_OFFSET = POI_SEARCH_RADIUS / 111_000

# Overpass 节点候选列表（国内可用优先）
_ENDPOINTS_ALL = [
    "https://overpass-api.de/api/interpreter",
    "https://lz4.overpass-api.de/api/interpreter",
    "https://z.overpass-api.de/api/interpreter",
]
# 运行时维护可用节点池
_active_endpoints: list[str] = list(_ENDPOINTS_ALL)
_endpoint_idx = 0


def get_endpoint() -> str:
    if not _active_endpoints:
        # 所有节点都失效则重置
        _active_endpoints.extend(_ENDPOINTS_ALL)
    return _active_endpoints[_endpoint_idx % len(_active_endpoints)]


def next_endpoint():
    global _endpoint_idx
    _endpoint_idx += 1


def ban_endpoint(url: str):
    """将连续失败的节点从本次运行中移除"""
    if url in _active_endpoints and len(_active_endpoints) > 1:
        _active_endpoints.remove(url)
        log.warning("  已移除故障节点: %s，剩余 %d 个", url, len(_active_endpoints))


def haversine(lat1, lng1, lat2, lng2) -> float:
    R = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def build_query(lat: float, lng: float) -> str:
    s, n = lat - BBOX_OFFSET, lat + BBOX_OFFSET
    w, e = lng - BBOX_OFFSET, lng + BBOX_OFFSET
    return f"""
[out:json][timeout:30];
(
  way["highway"~"primary|secondary|pedestrian|footway"]
    ({s},{w},{n},{e});
);
out body;
>;
out skel qt;
"""


def parse_response(data: dict) -> tuple:
    nodes = {}
    ways = []
    for elem in data.get("elements", []):
        if elem["type"] == "node":
            nodes[elem["id"]] = (elem["lat"], elem["lon"])
        elif elem["type"] == "way":
            ways.append(elem)

    edges = []
    for way in ways:
        nids = way.get("nodes", [])
        tags = way.get("tags", {})
        hw = tags.get("highway", "path")
        for i in range(len(nids) - 1):
            n1 = nodes.get(nids[i])
            n2 = nodes.get(nids[i + 1])
            if n1 and n2:
                d = haversine(n1[0], n1[1], n2[0], n2[1])
                if d > 0.5:
                    edges.append({
                        "from_node": nids[i],
                        "from_lat": n1[0],
                        "from_lng": n1[1],
                        "to_node": nids[i + 1],
                        "to_lat": n2[0],
                        "to_lng": n2[1],
                        "distance": round(d, 2),
                        "highway": hw,
                    })
    return edges, nodes


def request_overpass(query: str, retries: int = 6) -> dict | None:
    """带重试 + 指数退避 + 节点轮换 + 故障节点剔除"""
    fail_count: dict[str, int] = {}
    for attempt in range(retries):
        url = get_endpoint()
        try:
            resp = requests.post(url, data={"data": query}, timeout=90)
            if resp.status_code == 429:
                wait = 15 * (2 ** attempt)
                log.warning("  429 (%s), 等待 %ds ...", url, wait)
                next_endpoint()
                time.sleep(wait)
                continue
            if resp.status_code in (502, 503, 504):
                log.warning("  %d (%s), 切换节点 ...", resp.status_code, url)
                fail_count[url] = fail_count.get(url, 0) + 1
                if fail_count[url] >= 2:
                    ban_endpoint(url)
                next_endpoint()
                time.sleep(5)
                continue
            resp.raise_for_status()
            return resp.json()
        except (requests.exceptions.SSLError,
                requests.exceptions.ConnectionError) as e:
            log.warning("  连接异常 (attempt %d, %s): %s", attempt + 1, url, e)
            ban_endpoint(url)
            next_endpoint()
            time.sleep(3)
        except requests.exceptions.Timeout:
            log.warning("  超时 (attempt %d, %s)", attempt + 1, url)
            fail_count[url] = fail_count.get(url, 0) + 1
            if fail_count[url] >= 2:
                ban_endpoint(url)
            next_endpoint()
            time.sleep(5)
        except Exception as e:
            log.warning("  未知错误 (attempt %d): %s", attempt + 1, e)
            time.sleep(5)
    log.error("  已重试 %d 次, 放弃", retries)
    return None


def crawl_one(scenic: dict, index: int) -> int:
    query = build_query(scenic["lat"], scenic["lng"])
    data = request_overpass(query)
    if data is None:
        return 0

    edges, nodes = parse_response(data)
    path = os.path.join(ROADS_DIR, f"{index}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump({
            "scenic": scenic,
            "edges": edges,
            "node_count": len(nodes),
        }, f, ensure_ascii=False, indent=2)
    return len(edges)


def main():
    os.makedirs(ROADS_DIR, exist_ok=True)
    scenic_path = os.path.join(DATA_DIR, "scenic_list.json")
    with open(scenic_path, "r", encoding="utf-8") as f:
        scenic_list = json.load(f)

    log.info("共 %d 个景区/校园, 开始爬取 OSM 道路 ...", len(scenic_list))

    total_edges = 0
    for i, scenic in enumerate(scenic_list):
        out_path = os.path.join(ROADS_DIR, f"{i}.json")
        if os.path.exists(out_path):
            log.info("[%d/%d] %s  跳过 (已存在)", i + 1, len(scenic_list), scenic["name"])
            continue
        n = crawl_one(scenic, i)
        total_edges += n
        log.info("[%d/%d] %s  edges=%d", i + 1, len(scenic_list), scenic["name"], n)
        time.sleep(OVERPASS_DELAY)

    log.info("== 完成 == 总边数: %d", total_edges)


if __name__ == "__main__":
    main()
