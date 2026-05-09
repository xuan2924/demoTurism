from __future__ import annotations

import heapq
from itertools import permutations
from typing import Literal, cast, Union

from Backend.algorithm.graph import Edge, Graph, TransportMode, get_navigation_graph, _haversine
from Backend.crud.navigation import load_navigation_json_by_id

Strategy = Literal["distance", "time", "transport"]
TRANSPORT_MODE_PRIORITY: tuple[TransportMode, ...] = ("ebike", "bike", "walk")


def _best_transport_choice(edge: Edge) -> tuple[int, TransportMode]:
    best_mode = min(edge.modes, key=lambda mode: (edge.duration_for(mode), TRANSPORT_MODE_PRIORITY.index(mode)))
    return edge.duration_for(best_mode), best_mode


def _edge_cost_for_strategy(edge: Edge, strategy: Strategy) -> tuple[float, TransportMode]:
    if strategy == "distance":
        if not edge.supports("walk"):
            raise ValueError("walk is not supported on this edge")
        return edge.weight, "walk"
    if strategy == "time":
        if not edge.supports("walk"):
            raise ValueError("walk is not supported on this edge")
        return edge.duration_for("walk"), "walk"
    cost, mode = _best_transport_choice(edge)
    return cost, mode


def _dijkstra_from(
    graph: Graph,
    source: int,
    strategy: Strategy,
) -> tuple[dict[int, float], dict[int, int], dict[int, TransportMode]]:
    """Dijkstra from source to all reachable nodes. Returns (dist, prev)."""
    dist: dict[int, float] = {source: 0.0}
    prev: dict[int, int] = {}
    prev_mode: dict[int, TransportMode] = {}
    heap = [(0.0, source)]

    while heap:
        cost, u = heapq.heappop(heap)
        if cost > dist.get(u, float("inf")):
            continue
        for edge in graph.adj.get(u, []):
            try:
                w, mode = _edge_cost_for_strategy(edge, strategy)
            except ValueError:
                continue
            new_cost = cost + w
            if new_cost < dist.get(edge.to_id, float("inf")):
                dist[edge.to_id] = new_cost
                prev[edge.to_id] = u
                prev_mode[edge.to_id] = mode
                heapq.heappush(heap, (new_cost, edge.to_id))

    return dist, prev, prev_mode


def _reconstruct_path(prev: dict[int, int], source: int, target: int) -> list[int]:
    path = []
    cur = target
    while cur != source:
        path.append(cur)
        if cur not in prev:
            return []
        cur = prev[cur]
    path.append(source)
    path.reverse()
    return path


def _reconstruct_modes(
    prev: dict[int, int],
    prev_mode: dict[int, TransportMode],
    source: int,
    target: int,
) -> list[TransportMode]:
    if source == target:
        return []

    modes: list[TransportMode] = []
    cur = target
    while cur != source:
        if cur not in prev or cur not in prev_mode:
            return []
        modes.append(prev_mode[cur])
        cur = prev[cur]
    modes.reverse()
    return modes


def _get_edge(graph: Graph, from_id: int, to_id: int) -> Edge:
    for edge in graph.adj.get(from_id, []):
        if edge.to_id == to_id:
            return edge
    raise KeyError((from_id, to_id))


def _build_segment_steps(graph: Graph, node_ids: list[int], modes: list[TransportMode]) -> list[dict]:
    if len(node_ids) < 2:
        return []

    steps: list[dict] = []
    current_mode = modes[0]
    current_nodes = [node_ids[0]]
    current_dist = 0.0
    current_duration = 0

    for i, mode in enumerate(modes):
        u, v = node_ids[i], node_ids[i + 1]
        edge = _get_edge(graph, u, v)
        edge_duration = edge.duration_for(mode)

        if mode != current_mode:
            steps.append({
                "vehicle": current_mode,
                "nodeIds": current_nodes,
                "distance": round(current_dist),
                "duration": current_duration,
            })
            current_mode = mode
            current_nodes = [u]
            current_dist = 0.0
            current_duration = 0

        current_nodes.append(v)
        current_dist += edge.weight
        current_duration += edge_duration

    steps.append({
        "vehicle": current_mode,
        "nodeIds": current_nodes,
        "distance": round(current_dist),
        "duration": current_duration,
    })
    return steps


def _segment_vehicle(steps: list[dict]) -> str:
    if not steps:
        return "walk"
    if len(steps) == 1 and steps[0]["vehicle"] == "walk":
        return "walk"
    return "mixed"


def _segment_stats(graph: Graph, node_ids: list[int], modes: list[TransportMode]) -> tuple[int, int]:
    total_dist = 0.0
    total_time = 0
    for i in range(len(node_ids) - 1):
        u, v = node_ids[i], node_ids[i + 1]
        edge = _get_edge(graph, u, v)
        total_dist += edge.weight
        total_time += edge.duration_for(modes[i])
    return round(total_dist), total_time


def _resolve_way_to_node(graph: Graph, raw_json: dict, id_: int) -> int:
    """If id is a node in graph return as-is; otherwise treat as way and return first node of the way that exists in graph."""
    if id_ in graph.nodes:
        return id_
    for el in raw_json.get("elements", []):
        if el.get("type") == "way" and el.get("id") == id_:
            for nid in el.get("nodes", []):
                if nid in graph.nodes:
                    return nid
            break
    raise KeyError(id_)


def _is_navigable_node(graph: Graph, node_id: int) -> bool:
    """A navigable node must connect to at least one road-like edge."""
    return any(edge.tags.get("highway") for edge in graph.adj.get(node_id, []))


def _snap_to_road(graph: Graph, node_id: int) -> int:
    """Return the node if it is already on the road graph; otherwise return nearest road node."""
    if _is_navigable_node(graph, node_id):
        return node_id
    node = graph.nodes[node_id]
    best_id, best_dist = node_id, float("inf")
    for nid, n in graph.nodes.items():
        if nid == node_id or not _is_navigable_node(graph, nid):
            continue
        d = _haversine(node.lat, node.lon, n.lat, n.lon)
        if d < best_dist:
            best_dist = d
            best_id = nid
    return best_id


def navigate(
    spot: Union[int, str],
    origin: int,
    destination: int,
    waypoints: list[int],
    strategy: str,
) -> dict:
    graph = get_navigation_graph(spot)
    raw_json = load_navigation_json_by_id(spot)
    if strategy not in {"distance", "time", "transport"}:
        raise NotImplementedError(f"strategy '{strategy}' is not implemented")
    route_strategy = cast(Strategy, strategy)

    r_origin = _snap_to_road(graph, _resolve_way_to_node(graph, raw_json, origin))
    r_dest = _snap_to_road(graph, _resolve_way_to_node(graph, raw_json, destination))
    r_wps = [_snap_to_road(graph, _resolve_way_to_node(graph, raw_json, w)) for w in waypoints]

    key_nodes = list(dict.fromkeys([r_origin] + r_wps + [r_dest]))
    dijkstra_cache: dict[int, tuple[dict[int, float], dict[int, int], dict[int, TransportMode]]] = {}
    for node in key_nodes:
        dijkstra_cache[node] = _dijkstra_from(graph, node, route_strategy)

    def get_cost(a: int, b: int) -> float:
        return dijkstra_cache[a][0].get(b, float("inf"))

    def get_path_and_modes(a: int, b: int) -> tuple[list[int], list[TransportMode]]:
        _, prev, prev_mode = dijkstra_cache[a]
        path = _reconstruct_path(prev, a, b)
        if not path:
            return [], []
        modes = _reconstruct_modes(prev, prev_mode, a, b)
        if len(modes) != max(len(path) - 1, 0):
            return [], []
        return path, modes

    if not waypoints:
        path, modes = get_path_and_modes(r_origin, r_dest)
        if not path:
            raise ValueError("No path found between given points")
        dist, dur = _segment_stats(graph, path, modes)
        steps = _build_segment_steps(graph, path, modes)
        vehicle = _segment_vehicle(steps)
        return {
            "totalDistance": dist,
            "totalDuration": dur,
            "order": [origin, destination],
            "segments": [{
                "distance": dist,
                "duration": dur,
                "vehicle": vehicle,
                "nodeIds": path,
                "steps": steps,
            }],
        }

    n_wp = len(waypoints)
    best_cost = float("inf")
    best_perm_idx: tuple[int, ...] = tuple(range(n_wp))

    for perm_idx in permutations(range(n_wp)):
        stops_r = [r_origin] + [r_wps[i] for i in perm_idx] + [r_dest]
        total = sum(get_cost(stops_r[i], stops_r[i + 1]) for i in range(len(stops_r) - 1))
        if total < best_cost:
            best_cost = total
            best_perm_idx = perm_idx

    if best_cost == float("inf"):
        raise ValueError("No path found between given points")

    stops_r = [r_origin] + [r_wps[i] for i in best_perm_idx] + [r_dest]
    stops_orig = [origin] + [waypoints[i] for i in best_perm_idx] + [destination]
    segments = []
    for i in range(len(stops_r) - 1):
        path, modes = get_path_and_modes(stops_r[i], stops_r[i + 1])
        dist, dur = _segment_stats(graph, path, modes)
        steps = _build_segment_steps(graph, path, modes)
        vehicle = _segment_vehicle(steps)
        segments.append({
            "distance": dist,
            "duration": dur,
            "vehicle": vehicle,
            "nodeIds": path,
            "steps": steps,
        })

    return {
        "totalDistance": sum(s["distance"] for s in segments),
        "totalDuration": sum(s["duration"] for s in segments),
        "order": stops_orig,
        "segments": segments,
    }
