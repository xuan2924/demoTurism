from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Iterable, Literal, Union, cast

from Backend.crud.navigation import load_navigation_json_by_id

TransportMode = Literal["walk", "bike", "ebike"]
SCENIC_EBIKE_NAVIGATION_ID_START = 3
SCENIC_EBIKE_NAVIGATION_ID_END = 152
DEFAULT_WALK_MODES: frozenset[TransportMode] = frozenset(("walk",))
SCENIC_EBIKE_MODES: frozenset[TransportMode] = frozenset(("walk", "ebike"))
SCENIC_BIKE_MODES: frozenset[TransportMode] = frozenset(("walk", "bike"))

WALK_FORBIDDEN_VALUES = {"no", "private"}
GENERAL_ACCESS_FORBIDDEN_VALUES = {"no", "private"}
BIKE_FORBIDDEN_VALUES = {"no", "private", "dismount", "use_sidepath"}

DEFAULT_WALK_DISALLOWED_HIGHWAYS = {"motorway", "motorway_link"}
DEFAULT_BIKE_ALLOWED_HIGHWAYS = {
    "cycleway",
    "living_street",
    "path",
    "primary",
    "primary_link",
    "residential",
    "road",
    "secondary",
    "secondary_link",
    "service",
    "tertiary",
    "tertiary_link",
    "track",
    "trunk",
    "trunk_link",
    "unclassified",
}
BIKE_LOW_SPEED_MIN = 2.0
BIKE_LOW_SPEED_MAX = 3.5
BIKE_HIGH_SPEED_MIN = 3.5
BIKE_HIGH_SPEED_MAX = 5.0
BIKE_LOW_SPEED_PROBABILITY = 0.35
EBIKE_SPEED_METRES_PER_SECOND = 5.0

# 理想速度（m/s），真实速度 = 理想速度 × 拥挤度（拥挤度 ∈ (0.3, 1.0]）
WALK_IDEAL_SPEED = 1.4   # ≈ 5 km/h
BIKE_IDEAL_SPEED = 4.0   # ≈ 14.4 km/h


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
    modes: frozenset[TransportMode] = field(default_factory=lambda: DEFAULT_WALK_MODES)
    durations: dict[TransportMode, int] = field(default_factory=dict)
    tags: dict = field(default_factory=dict)

    def supports(self, mode: TransportMode) -> bool:
        return mode in self.modes

    def duration_for(self, mode: TransportMode) -> int:
        return self.durations[mode]


class Graph:
    def __init__(self) -> None:
        self.nodes: dict[int, Node] = {}
        self.adj: dict[int, list[Edge]] = {}

    def add_node(self, node: Node) -> None:
        self.nodes[node.id] = node
        self.adj.setdefault(node.id, [])

    def add_edge(
        self,
        from_id: int,
        to_id: int,
        weight: float,
        walk_duration: int,
        tags: dict,
        modes: Iterable[TransportMode] | None = None,
        durations: dict[TransportMode, int] | None = None,
    ) -> None:
        edge_modes = cast(frozenset[TransportMode], frozenset(modes or DEFAULT_WALK_MODES))
        edge_durations = dict(durations or {})
        if "walk" in edge_modes and "walk" not in edge_durations:
            edge_durations["walk"] = walk_duration
        self.adj.setdefault(from_id, []).append(
            Edge(
                to_id=to_id,
                weight=weight,
                modes=edge_modes,
                durations=edge_durations,
                tags=tags,
            )
        )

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


def _is_access_allowed(value: str | None, forbidden_values: set[str]) -> bool | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    if not normalized:
        return None
    return normalized not in forbidden_values


def _walk_allowed(tags: dict) -> bool:
    highway = tags.get("highway")
    explicit = _is_access_allowed(tags.get("foot"), GENERAL_ACCESS_FORBIDDEN_VALUES)
    if explicit is not None:
        return explicit

    explicit = _is_access_allowed(tags.get("access"), GENERAL_ACCESS_FORBIDDEN_VALUES)
    if explicit is not None:
        return explicit

    return highway not in DEFAULT_WALK_DISALLOWED_HIGHWAYS


def _micromobility_allowed(tags: dict) -> bool:
    highway = tags.get("highway")
    explicit = _is_access_allowed(tags.get("bicycle"), BIKE_FORBIDDEN_VALUES)
    if explicit is not None:
        return explicit

    explicit_vehicle = _is_access_allowed(tags.get("vehicle"), GENERAL_ACCESS_FORBIDDEN_VALUES)
    if explicit_vehicle is False:
        return False

    explicit_access = _is_access_allowed(tags.get("access"), GENERAL_ACCESS_FORBIDDEN_VALUES)
    if explicit_access is False:
        return False

    if highway in DEFAULT_BIKE_ALLOWED_HIGHWAYS:
        return True

    if explicit_vehicle is True or explicit_access is True:
        return True

    return False


def _transport_modes_for_navigation(navigation_id: Union[int, str, None]) -> frozenset[TransportMode]:
    try:
        navigation_num = int(navigation_id) if navigation_id is not None else None
    except (TypeError, ValueError):
        navigation_num = None

    if navigation_num is not None and SCENIC_EBIKE_NAVIGATION_ID_START <= navigation_num <= SCENIC_EBIKE_NAVIGATION_ID_END:
        return SCENIC_EBIKE_MODES
    return SCENIC_BIKE_MODES


def _transport_modes_for_way(tags: dict, navigation_id: Union[int, str, None]) -> frozenset[TransportMode]:
    spot_modes = _transport_modes_for_navigation(navigation_id)
    modes: set[TransportMode] = set()
    if _walk_allowed(tags):
        modes.add("walk")
    if _micromobility_allowed(tags):
        if "bike" in spot_modes:
            modes.add("bike")
        if "ebike" in spot_modes:
            modes.add("ebike")
    return cast(frozenset[TransportMode], frozenset(mode for mode in modes if mode in spot_modes))


def _sample_bike_speed(rng: random.Random) -> float:
    if rng.random() < BIKE_LOW_SPEED_PROBABILITY:
        return rng.uniform(BIKE_LOW_SPEED_MIN, BIKE_LOW_SPEED_MAX)
    return rng.uniform(BIKE_HIGH_SPEED_MIN, BIKE_HIGH_SPEED_MAX)


def _duration_from_speed(distance: float, speed: float) -> int:
    return max(1, round(distance / speed))


def _durations_for_modes(
    distance: float,
    walk_duration: int,
    modes: frozenset[TransportMode],
    rng: random.Random,
    crowdedness: float,
) -> dict[TransportMode, int]:
    durations: dict[TransportMode, int] = {}
    if "walk" in modes:
        durations["walk"] = walk_duration
    if "bike" in modes:
        bike_speed = _sample_bike_speed(rng) * crowdedness
        durations["bike"] = _duration_from_speed(distance, bike_speed)
    if "ebike" in modes:
        ebike_speed = EBIKE_SPEED_METRES_PER_SECOND * crowdedness
        durations["ebike"] = _duration_from_speed(distance, ebike_speed)
    return durations


def _build_graph(data: dict, navigation_id: Union[int, str, None] = None) -> Graph:
    g = Graph()
    rng = random.Random(hash(str(navigation_id)) if navigation_id is not None else 0)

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
        modes = _transport_modes_for_way(tags, navigation_id)
        if not modes:
            continue
        oneway: str = tags.get("oneway", "no")

        for i in range(len(node_ids) - 1):
            a_id, b_id = node_ids[i], node_ids[i + 1]
            if a_id not in g.nodes or b_id not in g.nodes:
                continue

            a, b = g.nodes[a_id], g.nodes[b_id]
            dist = _haversine(a.lat, a.lon, b.lat, b.lon)

            if oneway == "-1":
                crowdedness = rng.uniform(0.3, 1.0)
                t = _duration_from_speed(dist, WALK_IDEAL_SPEED * crowdedness)
                g.add_edge(
                    b_id,
                    a_id,
                    dist,
                    t,
                    tags,
                    modes=modes,
                    durations=_durations_for_modes(dist, t, modes, rng, crowdedness),
                )
            elif oneway == "yes":
                crowdedness = rng.uniform(0.3, 1.0)
                t = _duration_from_speed(dist, WALK_IDEAL_SPEED * crowdedness)
                g.add_edge(
                    a_id,
                    b_id,
                    dist,
                    t,
                    tags,
                    modes=modes,
                    durations=_durations_for_modes(dist, t, modes, rng, crowdedness),
                )
            else:
                crowdedness_ab = rng.uniform(0.3, 1.0)
                crowdedness_ba = rng.uniform(0.3, 1.0)
                t_ab = _duration_from_speed(dist, WALK_IDEAL_SPEED * crowdedness_ab)
                t_ba = _duration_from_speed(dist, WALK_IDEAL_SPEED * crowdedness_ba)
                g.add_edge(
                    a_id,
                    b_id,
                    dist,
                    t_ab,
                    tags,
                    modes=modes,
                    durations=_durations_for_modes(dist, t_ab, modes, rng, crowdedness_ab),
                )
                g.add_edge(
                    b_id,
                    a_id,
                    dist,
                    t_ba,
                    tags,
                    modes=modes,
                    durations=_durations_for_modes(dist, t_ba, modes, rng, crowdedness_ba),
                )

    return g


# ---------------------------------------------------------------------------
# Cached entry point
# ---------------------------------------------------------------------------

@lru_cache(maxsize=3)
def get_navigation_graph(navigation_id: Union[int, str]) -> Graph:
    data = load_navigation_json_by_id(navigation_id)
    return _build_graph(data, navigation_id)
