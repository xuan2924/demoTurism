"""附近设施查询算法

从OSM数据中提取设施节点，用Dijkstra计算步行距离，按距离排序。
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Optional, Union

from Backend.crud.navigation import load_navigation_json_by_id
from Backend.algorithm.graph import get_navigation_graph, Graph, Node

# 设施类别映射（只包含服务设施，不包含旅游景点）
FACILITY_CATEGORIES = {
    # amenity - 餐饮
    "restaurant": {"label": "餐厅", "icon": "restaurant", "group": "food"},
    "cafe": {"label": "咖啡馆", "icon": "cafe", "group": "food"},
    "fast_food": {"label": "快餐", "icon": "fast_food", "group": "food"},
    "bar": {"label": "酒吧", "icon": "bar", "group": "food"},
    "pub": {"label": "酒馆", "icon": "pub", "group": "food"},
    "food_court": {"label": "美食广场", "icon": "food_court", "group": "food"},
    "biergarten": {"label": "啤酒花园", "icon": "biergarten", "group": "food"},
    # amenity - 服务
    "toilets": {"label": "卫生间", "icon": "toilets", "group": "service"},
    "parking": {"label": "停车场", "icon": "parking", "group": "service"},
    "bank": {"label": "银行", "icon": "bank", "group": "service"},
    "atm": {"label": "ATM", "icon": "atm", "group": "service"},
    "hospital": {"label": "医院", "icon": "hospital", "group": "service"},
    "pharmacy": {"label": "药店", "icon": "pharmacy", "group": "service"},
    "post_office": {"label": "邮局", "icon": "post_office", "group": "service"},
    "police": {"label": "警察局", "icon": "police", "group": "service"},
    "fire_station": {"label": "消防站", "icon": "fire_station", "group": "service"},
    "telephone": {"label": "电话亭", "icon": "telephone", "group": "service"},
    "bench": {"label": "长椅", "icon": "bench", "group": "service"},
    "shelter": {"label": "避难所", "icon": "shelter", "group": "service"},
    "drinking_water": {"label": "饮用水", "icon": "drinking_water", "group": "service"},
    "ferry_terminal": {"label": "渡轮码头", "icon": "ferry_terminal", "group": "service"},
    "place_of_worship": {"label": "宗教场所", "icon": "place_of_worship", "group": "service"},
    "marketplace": {"label": "市场", "icon": "marketplace", "group": "shopping"},
    "information": {"label": "信息中心", "icon": "information", "group": "service"},
    "ticket": {"label": "售票处", "icon": "ticket", "group": "service"},
    "vending_machine": {"label": "自动售货机", "icon": "vending_machine", "group": "service"},
    "waste_basket": {"label": "垃圾桶", "icon": "waste_basket", "group": "service"},
    "recycling": {"label": "回收站", "icon": "recycling", "group": "service"},
    "car_wash": {"label": "洗车店", "icon": "car_wash", "group": "service"},
    "fuel": {"label": "加油站", "icon": "fuel", "group": "service"},
    "charging_station": {"label": "充电站", "icon": "charging_station", "group": "service"},
    "bicycle_rental": {"label": "自行车租赁", "icon": "bicycle_rental", "group": "service"},
    "taxi": {"label": "出租车站", "icon": "taxi", "group": "service"},
    "bus_station": {"label": "公交站", "icon": "bus_station", "group": "service"},
    "community_centre": {"label": "社区中心", "icon": "community_centre", "group": "service"},
    "social_facility": {"label": "社会福利设施", "icon": "social_facility", "group": "service"},
    "townhall": {"label": "市政厅", "icon": "townhall", "group": "service"},
    "courthouse": {"label": "法院", "icon": "courthouse", "group": "service"},
    "embassy": {"label": "大使馆", "icon": "embassy", "group": "service"},
    # shop 类型
    "supermarket": {"label": "超市", "icon": "supermarket", "group": "shopping"},
    "convenience": {"label": "便利店", "icon": "convenience", "group": "shopping"},
    "gift": {"label": "礼品店", "icon": "gift", "group": "shopping"},
    "bakery": {"label": "面包店", "icon": "bakery", "group": "shopping"},
    "butcher": {"label": "肉店", "icon": "butcher", "group": "shopping"},
    "clothes": {"label": "服装店", "icon": "clothes", "group": "shopping"},
    "books": {"label": "书店", "icon": "books", "group": "shopping"},
    "department_store": {"label": "百货商店", "icon": "department_store", "group": "shopping"},
    "general": {"label": "杂货店", "icon": "general", "group": "shopping"},
    "mall": {"label": "购物中心", "icon": "mall", "group": "shopping"},
    "shoes": {"label": "鞋店", "icon": "shoes", "group": "shopping"},
    "sports": {"label": "体育用品店", "icon": "sports", "group": "shopping"},
    # 教育
    "college": {"label": "学院", "icon": "college", "group": "education"},
    "school": {"label": "学校", "icon": "school", "group": "education"},
    "university": {"label": "大学", "icon": "university", "group": "education"},
    "library": {"label": "图书馆", "icon": "library", "group": "education"},
    "kindergarten": {"label": "幼儿园", "icon": "kindergarten", "group": "education"},
    # 住宿
    "hotel": {"label": "酒店", "icon": "hotel", "group": "accommodation"},
    "hostel": {"label": "旅馆", "icon": "hostel", "group": "accommodation"},
    "guest_house": {"label": "民宿", "icon": "guest_house", "group": "accommodation"},
    "motel": {"label": "汽车旅馆", "icon": "motel", "group": "accommodation"},
    "apartment": {"label": "公寓", "icon": "apartment", "group": "accommodation"},
    # 休闲
    "garden": {"label": "花园", "icon": "garden", "group": "leisure"},
    "park": {"label": "公园", "icon": "park", "group": "leisure"},
    "playground": {"label": "游乐场", "icon": "playground", "group": "leisure"},
    "sports_centre": {"label": "体育中心", "icon": "sports_centre", "group": "leisure"},
    "fitness_centre": {"label": "健身中心", "icon": "fitness_centre", "group": "leisure"},
    "swimming_pool": {"label": "游泳池", "icon": "swimming_pool", "group": "leisure"},
    "cinema": {"label": "电影院", "icon": "cinema", "group": "leisure"},
    "theatre": {"label": "剧院", "icon": "theatre", "group": "leisure"},
    "nightclub": {"label": "夜总会", "icon": "nightclub", "group": "leisure"},
}

# 简化的类别列表（用于前端展示）
SIMPLIFIED_CATEGORIES = [
    {"key": "all", "label": "全部", "icon": "location"},
    {"key": "food", "label": "餐饮", "icon": "food"},
    {"key": "shopping", "label": "购物", "icon": "shop"},
    {"key": "service", "label": "服务", "icon": "bank"},
    {"key": "accommodation", "label": "住宿", "icon": "hotel"},
    {"key": "tourism", "label": "景点", "icon": "location"},
    {"key": "education", "label": "教育", "icon": "location"},
    {"key": "leisure", "label": "休闲", "icon": "location"},
]


@dataclass
class Facility:
    """设施信息"""
    id: int
    name: str
    category: str          # 原始类别（如 restaurant, supermarket）
    category_label: str    # 中文标签（如 餐厅, 超市）
    category_group: str    # 分组（如 food, shopping, service）
    lat: float
    lon: float
    distance: float        # 步行距离（米）
    duration: int          # 步行时间（秒）
    road_node_id: int = 0  # 最近道路节点ID


def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """计算两点间的直线距离（米）"""
    R = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _extract_facilities(data: dict) -> list[dict]:
    """从OSM数据中提取设施节点"""
    facilities = []
    elements = data.get("elements", [])

    # 构建 node 坐标映射（用于 way 类型）
    node_coords = {}
    for el in elements:
        if el.get("type") == "node":
            node_coords[el["id"]] = (el["lat"], el["lon"])

    for el in elements:
        tags = el.get("tags", {})
        if not tags:
            continue

        # 确定设施类别
        category = None
        category_info = None

        # 检查所有可能的 tag key
        for key in ["amenity", "shop", "tourism", "leisure", "historic"]:
            value = tags.get(key)
            if value and value in FACILITY_CATEGORIES:
                category = value
                category_info = FACILITY_CATEGORIES[value]
                break

        if not category or not category_info:
            continue

        # 获取名称
        name = tags.get("name") or tags.get("name:zh") or tags.get("name:en") or tags.get("brand")
        if not name:
            name = category_info["label"]

        # 获取坐标
        lat, lon = None, None
        if el["type"] == "node":
            lat, lon = el["lat"], el["lon"]
        elif el["type"] == "way":
            # way 类型：使用第一个节点的坐标
            node_ids = el.get("nodes", [])
            for nid in node_ids:
                if nid in node_coords:
                    lat, lon = node_coords[nid]
                    break

        if lat is None or lon is None:
            continue

        facilities.append({
            "id": el["id"],
            "name": name,
            "category": category,
            "category_label": category_info["label"],
            "category_group": category_info["group"],
            "lat": lat,
            "lon": lon,
        })

    return facilities


def _is_road_node(graph: Graph, node_id: int) -> bool:
    """判断节点是否在道路上（有边连接）"""
    return node_id in graph.adj and len(graph.adj[node_id]) > 0


def _find_nearest_node(graph: Graph, lat: float, lon: float) -> Optional[int]:
    """找到离给定坐标最近的道路节点（必须在道路上）"""
    min_dist = float("inf")
    nearest_id = None

    for node_id, node in graph.nodes.items():
        if not _is_road_node(graph, node_id):
            continue
        dist = _haversine(lat, lon, node.lat, node.lon)
        if dist < min_dist:
            min_dist = dist
            nearest_id = node_id

    return nearest_id


def _dijkstra_distance(graph: Graph, start_id: int, end_id: int) -> Optional[float]:
    """用Dijkstra算法计算两个节点间的最短步行距离（米）"""
    if start_id == end_id:
        return 0.0

    if start_id not in graph.nodes or end_id not in graph.nodes:
        return None

    # 优先队列：(距离, 节点ID)
    pq = [(0.0, start_id)]
    visited: set[int] = set()

    while pq:
        dist, current = heapq.heappop(pq)

        if current == end_id:
            return dist

        if current in visited:
            continue
        visited.add(current)

        for edge in graph.adj.get(current, []):
            if edge.to_id not in visited:
                new_dist = dist + edge.weight
                heapq.heappush(pq, (new_dist, edge.to_id))

    return None  # 不可达


def _dijkstra_from_source(graph: Graph, source_id: int, max_distance: float = 5000.0) -> dict[int, float]:
    """从源节点出发，计算到所有可达节点的最短距离（限制最大距离）"""
    distances: dict[int, float] = {}
    pq = [(0.0, source_id)]

    while pq:
        dist, current = heapq.heappop(pq)

        if current in distances:
            continue

        distances[current] = dist

        # 如果已经超过最大距离，不再扩展
        if dist >= max_distance:
            continue

        for edge in graph.adj.get(current, []):
            if edge.to_id not in distances:
                new_dist = dist + edge.weight
                if new_dist <= max_distance:
                    heapq.heappush(pq, (new_dist, edge.to_id))

    return distances


def get_nearby_facilities(
    navigation_id: Union[int, str],
    reference_lat: Optional[float] = None,
    reference_lon: Optional[float] = None,
    reference_node_id: Optional[int] = None,
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = 50,
    max_distance: float = 5000.0,
) -> list[Facility]:
    """获取附近设施列表

    Args:
        navigation_id: 景区/校园ID
        reference_lat: 参考点纬度（与reference_lon一起使用）
        reference_lon: 参考点经度（与reference_lat一起使用）
        reference_node_id: 参考节点ID（优先使用）
        category: 设施类别过滤（如 restaurant, food, shopping）
        keyword: 搜索关键词
        limit: 返回数量限制
        max_distance: 最大搜索距离（米）

    Returns:
        按步行距离排序的设施列表
    """
    # 加载OSM数据
    data = load_navigation_json_by_id(navigation_id)

    # 获取图（使用缓存）
    graph = get_navigation_graph(navigation_id)

    # 提取设施
    facilities = _extract_facilities(data)

    if not facilities:
        return []

    # 确定参考点
    if reference_node_id is not None:
        source_id = reference_node_id
    elif reference_lat is not None and reference_lon is not None:
        source_id = _find_nearest_node(graph, reference_lat, reference_lon)
        if source_id is None:
            return []
    else:
        # 如果没有指定参考点，使用图的中心点
        if not graph.nodes:
            return []
        center_lat = sum(n.lat for n in graph.nodes.values()) / len(graph.nodes)
        center_lon = sum(n.lon for n in graph.nodes.values()) / len(graph.nodes)
        source_id = _find_nearest_node(graph, center_lat, center_lon)
        if source_id is None:
            return []

    # 用Dijkstra计算从参考点到所有节点的距离
    all_distances = _dijkstra_from_source(graph, source_id, max_distance)

    # 计算每个设施的步行距离
    result: list[Facility] = []
    for fac in facilities:
        # 找到设施最近的道路节点
        fac_node_id = _find_nearest_node(graph, fac["lat"], fac["lon"])
        if fac_node_id is None:
            continue

        # 获取步行距离
        walking_distance = all_distances.get(fac_node_id)
        if walking_distance is None:
            # 如果设施节点不可达，尝试用直线距离的1.3倍估算
            straight_dist = _haversine(
                graph.nodes[source_id].lat, graph.nodes[source_id].lon,
                fac["lat"], fac["lon"]
            )
            if straight_dist > max_distance:
                continue
            walking_distance = straight_dist * 1.3  # 估算系数

        # 过滤类别
        if category and category != "all":
            if fac["category_group"] != category and fac["category"] != category:
                continue

        # 过滤关键词
        if keyword:
            keyword_lower = keyword.lower()
            if (keyword_lower not in fac["name"].lower() and
                keyword_lower not in fac["category_label"].lower() and
                keyword_lower not in fac["category"].lower()):
                continue

        # 计算步行时间（假设步行速度 1.4 m/s）
        duration = max(1, round(walking_distance / 1.4))

        # 获取最近道路节点的坐标
        road_node = graph.nodes.get(fac_node_id)

        result.append(Facility(
            id=fac["id"],
            name=fac["name"],
            category=fac["category"],
            category_label=fac["category_label"],
            category_group=fac["category_group"],
            lat=fac["lat"],
            lon=fac["lon"],
            distance=round(walking_distance, 1),
            duration=duration,
            road_node_id=fac_node_id,
        ))

    # 按距离排序
    result.sort(key=lambda x: x.distance)

    # 限制返回数量
    return result[:limit]


@lru_cache(maxsize=32)
def get_facility_categories(navigation_id: Union[int, str]) -> list[dict]:
    """获取景区中实际存在的设施类别"""
    data = load_navigation_json_by_id(navigation_id)
    facilities = _extract_facilities(data)

    # 统计各类别数量
    group_counts: dict[str, int] = {}
    for fac in facilities:
        group = fac["category_group"]
        group_counts[group] = group_counts.get(group, 0) + 1

    # 返回存在的类别
    result = [{"key": "all", "label": "全部", "icon": "location", "count": len(facilities)}]
    for cat in SIMPLIFIED_CATEGORIES[1:]:  # 跳过 "all"
        count = group_counts.get(cat["key"], 0)
        if count > 0:
            result.append({**cat, "count": count})

    return result
