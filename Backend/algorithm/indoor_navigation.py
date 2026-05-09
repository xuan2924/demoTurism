from __future__ import annotations

import heapq
import json
from dataclasses import dataclass
from itertools import permutations
from pathlib import Path
from typing import Literal, cast

Strategy = Literal["distance", "time", "transport"]

BUILDING_ID = "default"
BUILDING_NAME = "默认室内建筑"


@dataclass(frozen=True)
class _Edge:
    id: int
    start_node: int
    end_node: int
    distance: float
    walk_speed: float
    bike_speed: float
    ebike_speed: float

    def duration(self) -> int:
        if self.walk_speed <= 0:
            raise ValueError("edge is not walkable")
        return max(1, round(self.distance / self.walk_speed))


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _indoor_json_path() -> Path:
    return _repo_root() / "Data" / "indoor" / "indoor.json"


def _load_raw_map() -> dict:
    with _indoor_json_path().open("r", encoding="utf-8") as file:
        return json.load(file)


def _floor_sort_key(floor: str) -> tuple[int, str]:
    if floor.endswith("L") and floor[:-1].isdigit():
        return int(floor[:-1]), floor
    return 9999, floor


def _edge_incidence(raw: dict) -> dict[int, list[int]]:
    incidence: dict[int, list[int]] = {}
    for edge in raw.get("edges", []):
        edge_id = edge["id"]
        incidence.setdefault(edge["start_node"], []).append(edge_id)
        incidence.setdefault(edge["end_node"], []).append(edge_id)
    return {node_id: sorted(edge_ids) for node_id, edge_ids in incidence.items()}


def _normalized_nodes(raw: dict) -> list[dict]:
    incidence = _edge_incidence(raw)
    nodes = []
    for node in raw.get("nodes", []):
        nodes.append({
            "id": node["id"],
            "name": node.get("name", ""),
            "type": node.get("type", ""),
            "floor": node["floor"],
            "lat": node["latitude"],
            "lon": node["longitude"],
            "connectedEdgeIds": incidence.get(node["id"], []),
        })
    return nodes


def _normalized_edges(raw: dict) -> list[dict]:
    edges = []
    for edge in raw.get("edges", []):
        edges.append({
            "id": edge["id"],
            "startNode": edge["start_node"],
            "endNode": edge["end_node"],
            "distance": edge["distance"],
            "walkSpeed": edge["walk_speed"],
            "bikeSpeed": edge["bike_speed"],
            "ebikeSpeed": edge["ebike_speed"],
        })
    return edges


def _floors(nodes: list[dict]) -> list[str]:
    return sorted({node["floor"] for node in nodes}, key=_floor_sort_key)


def get_indoor_buildings() -> list[dict]:
    raw = _load_raw_map()
    nodes = _normalized_nodes(raw)
    return [{
        "id": BUILDING_ID,
        "name": BUILDING_NAME,
        "floors": _floors(nodes),
    }]


def get_indoor_map(building_id: str) -> dict:
    if building_id != BUILDING_ID:
        raise KeyError(building_id)

    raw = _load_raw_map()
    nodes = _normalized_nodes(raw)
    return {
        "buildingId": BUILDING_ID,
        "buildingName": BUILDING_NAME,
        "floors": _floors(nodes),
        "nodes": nodes,
        "edges": _normalized_edges(raw),
    }


def _edges_by_id(raw: dict) -> dict[int, _Edge]:
    return {
        edge["id"]: _Edge(
            id=edge["id"],
            start_node=edge["start_node"],
            end_node=edge["end_node"],
            distance=edge["distance"],
            walk_speed=edge["walk_speed"],
            bike_speed=edge["bike_speed"],
            ebike_speed=edge["ebike_speed"],
        )
        for edge in raw.get("edges", [])
    }


def _graph(edges: dict[int, _Edge]) -> dict[int, list[tuple[int, _Edge]]]:
    graph: dict[int, list[tuple[int, _Edge]]] = {}
    for edge in edges.values():
        graph.setdefault(edge.start_node, []).append((edge.end_node, edge))
        graph.setdefault(edge.end_node, []).append((edge.start_node, edge))
    return graph


def _strategy_cost(edge: _Edge, strategy: Strategy) -> float:
    if edge.walk_speed <= 0:
        return float("inf")
    if strategy == "distance":
        return edge.distance
    return edge.duration()


def _dijkstra(
    graph: dict[int, list[tuple[int, _Edge]]],
    source: int,
    strategy: Strategy,
) -> tuple[dict[int, float], dict[int, tuple[int, int]]]:
    distances = {source: 0.0}
    previous: dict[int, tuple[int, int]] = {}
    heap = [(0.0, source)]

    while heap:
        cost, node_id = heapq.heappop(heap)
        if cost > distances.get(node_id, float("inf")):
            continue

        for next_id, edge in graph.get(node_id, []):
            edge_cost = _strategy_cost(edge, strategy)
            if edge_cost == float("inf"):
                continue
            next_cost = cost + edge_cost
            if next_cost < distances.get(next_id, float("inf")):
                distances[next_id] = next_cost
                previous[next_id] = (node_id, edge.id)
                heapq.heappush(heap, (next_cost, next_id))

    return distances, previous


def _path_from_previous(
    previous: dict[int, tuple[int, int]],
    source: int,
    destination: int,
) -> tuple[list[int], list[int]]:
    if source == destination:
        return [source], []

    nodes = [destination]
    edge_ids: list[int] = []
    current = destination
    while current != source:
        if current not in previous:
            return [], []
        previous_node, edge_id = previous[current]
        nodes.append(previous_node)
        edge_ids.append(edge_id)
        current = previous_node

    nodes.reverse()
    edge_ids.reverse()
    return nodes, edge_ids


def _require_nodes(nodes: dict[int, dict], node_ids: list[int]) -> None:
    for node_id in node_ids:
        if node_id not in nodes:
            raise KeyError(node_id)


def _segment_stats(edge_ids: list[int], edges: dict[int, _Edge]) -> tuple[int, int]:
    distance = sum(edges[edge_id].distance for edge_id in edge_ids)
    duration = sum(edges[edge_id].duration() for edge_id in edge_ids)
    return round(distance), duration


def _build_steps(
    node_ids: list[int],
    edge_ids: list[int],
    nodes: dict[int, dict],
    edges: dict[int, _Edge],
) -> list[dict]:
    if not edge_ids:
        return []

    steps: list[dict] = []
    current_type = _step_type(nodes[node_ids[0]], nodes[node_ids[1]])
    current_nodes = [node_ids[0]]
    current_distance = 0.0
    current_duration = 0
    current_from_floor = nodes[node_ids[0]]["floor"]

    for index, edge_id in enumerate(edge_ids):
        from_node = nodes[node_ids[index]]
        to_node = nodes[node_ids[index + 1]]
        step_type = _step_type(from_node, to_node)
        edge = edges[edge_id]

        if step_type != current_type:
            steps.append(_step(
                current_type,
                current_from_floor,
                nodes[current_nodes[-1]]["floor"],
                current_nodes,
                current_distance,
                current_duration,
            ))
            current_type = step_type
            current_nodes = [node_ids[index]]
            current_distance = 0.0
            current_duration = 0
            current_from_floor = from_node["floor"]

        current_nodes.append(node_ids[index + 1])
        current_distance += edge.distance
        current_duration += edge.duration()

    steps.append(_step(
        current_type,
        current_from_floor,
        nodes[current_nodes[-1]]["floor"],
        current_nodes,
        current_distance,
        current_duration,
    ))
    return steps


def _step_type(from_node: dict, to_node: dict) -> str:
    if from_node["floor"] != to_node["floor"]:
        return "elevator"
    return "walk"


def _step(
    step_type: str,
    from_floor: str,
    to_floor: str,
    node_ids: list[int],
    distance: float,
    duration: int,
) -> dict:
    return {
        "type": step_type,
        "fromFloor": from_floor,
        "toFloor": to_floor,
        "nodeIds": node_ids,
        "distance": round(distance),
        "duration": duration,
    }


def _shortest_path_cache(
    graph: dict[int, list[tuple[int, _Edge]]],
    selected_nodes: list[int],
    strategy: Strategy,
) -> dict[int, tuple[dict[int, float], dict[int, tuple[int, int]]]]:
    return {
        node_id: _dijkstra(graph, node_id, strategy)
        for node_id in selected_nodes
    }


def _best_order(
    origin: int,
    destination: int,
    waypoints: list[int],
    cache: dict[int, tuple[dict[int, float], dict[int, tuple[int, int]]]],
) -> list[int]:
    if not waypoints:
        return [origin, destination]

    best_cost = float("inf")
    best_order = [origin] + waypoints + [destination]
    for waypoint_order in permutations(waypoints):
        order = [origin] + list(waypoint_order) + [destination]
        cost = sum(cache[order[index]][0].get(order[index + 1], float("inf")) for index in range(len(order) - 1))
        if cost < best_cost:
            best_cost = cost
            best_order = order
    if best_cost == float("inf"):
        raise ValueError("No path found between given points")
    return best_order


def navigate_indoor(
    building_id: str,
    origin: int,
    destination: int,
    waypoints: list[int],
    strategy: str,
) -> dict:
    if building_id != BUILDING_ID:
        raise KeyError(building_id)
    if strategy not in {"distance", "time", "transport"}:
        raise NotImplementedError(f"strategy '{strategy}' is not implemented")
    if len(waypoints) > 5:
        raise ValueError("at most 5 waypoints are supported")

    route_strategy = "time" if strategy == "transport" else strategy
    route_strategy = cast(Strategy, route_strategy)

    raw = _load_raw_map()
    nodes = {node["id"]: node for node in _normalized_nodes(raw)}
    selected_nodes = [origin] + waypoints + [destination]
    _require_nodes(nodes, selected_nodes)

    if origin == destination and not waypoints:
        return {
            "totalDistance": 0,
            "totalDuration": 0,
            "order": [origin, destination],
            "segments": [{
                "distance": 0,
                "duration": 0,
                "vehicle": "walk",
                "nodeIds": [origin],
                "steps": [],
            }],
        }

    edges = _edges_by_id(raw)
    graph = _graph(edges)
    cache = _shortest_path_cache(graph, list(dict.fromkeys(selected_nodes)), route_strategy)
    order = _best_order(origin, destination, waypoints, cache)

    segments = []
    for index in range(len(order) - 1):
        start = order[index]
        end = order[index + 1]
        distances, previous = cache[start]
        if end not in distances:
            raise ValueError("No path found between given points")
        node_ids, edge_ids = _path_from_previous(previous, start, end)
        if not node_ids:
            raise ValueError("No path found between given points")
        distance, duration = _segment_stats(edge_ids, edges)
        segments.append({
            "distance": distance,
            "duration": duration,
            "vehicle": "walk",
            "nodeIds": node_ids,
            "steps": _build_steps(node_ids, edge_ids, nodes, edges),
        })

    return {
        "totalDistance": sum(segment["distance"] for segment in segments),
        "totalDuration": sum(segment["duration"] for segment in segments),
        "order": order,
        "segments": segments,
    }
