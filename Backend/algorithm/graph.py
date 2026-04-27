from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Union

from Backend.crud.navigation import load_navigation_json_by_id


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class Node:
    id: int
    lat: float
    lon: float
    tags: dict = field(default_factory=dict)


@dataclass
class Edge:
    to_id: int
    weight: float       # metres, Haversine distance
    time: int           # seconds, weight / 2 m/s * random [0.2, 2], rounded
    tags: dict = field(default_factory=dict)


class Graph:
    def __init__(self) -> None:
        self.nodes: dict[int, Node] = {}
        self.adj: dict[int, list[Edge]] = {}

    def add_node(self, node: Node) -> None:
        self.nodes[node.id] = node
        self.adj.setdefault(node.id, [])

    def add_edge(self, from_id: int, to_id: int, weight: float, time: int, tags: dict) -> None:
        self.adj.setdefault(from_id, []).append(Edge(to_id, weight, time, tags))

    def __repr__(self) -> str:
        return f"Graph(nodes={len(self.nodes)}, edges={sum(len(v) for v in self.adj.values())})"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6_371_000.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def _is_navigable_way(tags: dict) -> bool:
    return bool(tags.get("highway"))


def _build_graph(data: dict) -> Graph:
    g = Graph()
    rng = random.Random(time.time_ns())

    elements: list[dict] = data.get("elements", [])

    for el in elements:
        if el.get("type") == "node":
            g.add_node(Node(
                id=el["id"],
                lat=el["lat"],
                lon=el["lon"],
                tags=el.get("tags", {}),
            ))

    for el in elements:
        if el.get("type") != "way":
            continue

        node_ids: list[int] = el.get("nodes", [])
        tags: dict = el.get("tags", {})
        if not _is_navigable_way(tags):
            continue
        oneway: str = tags.get("oneway", "no")

        for i in range(len(node_ids) - 1):
            a_id, b_id = node_ids[i], node_ids[i + 1]
            if a_id not in g.nodes or b_id not in g.nodes:
                continue

            a, b = g.nodes[a_id], g.nodes[b_id]
            dist = _haversine(a.lat, a.lon, b.lat, b.lon)

            if oneway == "-1":
                t = round(dist * rng.uniform(0.2, 2))
                g.add_edge(b_id, a_id, dist, t, tags)
            elif oneway == "yes":
                t = round(dist * rng.uniform(0.2, 2))
                g.add_edge(a_id, b_id, dist, t, tags)
            else:
                t_ab = round(dist * rng.uniform(0.2, 2))
                t_ba = round(dist * rng.uniform(0.2, 2))
                g.add_edge(a_id, b_id, dist, t_ab, tags)
                g.add_edge(b_id, a_id, dist, t_ba, tags)

    return g


# ---------------------------------------------------------------------------
# Cached entry point
# ---------------------------------------------------------------------------

@lru_cache(maxsize=3)
def get_navigation_graph(navigation_id: Union[int, str]) -> Graph:
    data = load_navigation_json_by_id(navigation_id)
    return _build_graph(data)
