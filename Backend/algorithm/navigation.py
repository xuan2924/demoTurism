from __future__ import annotations

import heapq
from itertools import permutations
from typing import Union

from Backend.algorithm.graph import Graph, get_navigation_graph, _haversine
from Backend.crud.navigation import load_navigation_json_by_id


def _dijkstra_from(graph: Graph, source: int, use_time: bool) -> tuple[dict[int, float], dict[int, int]]:
    """Dijkstra from source to all reachable nodes. Returns (dist, prev)."""
    dist: dict[int, float] = {source: 0.0}
    prev: dict[int, int] = {}
    heap = [(0.0, source)]

    while heap:
        cost, u = heapq.heappop(heap)
        if cost > dist.get(u, float("inf")):
            continue
        for edge in graph.adj.get(u, []):
            w = edge.time if use_time else edge.weight
            new_cost = cost + w
            if new_cost < dist.get(edge.to_id, float("inf")):
                dist[edge.to_id] = new_cost
                prev[edge.to_id] = u
                heapq.heappush(heap, (new_cost, edge.to_id))

    return dist, prev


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


def _segment_stats(graph: Graph, node_ids: list[int]) -> tuple[int, int]:
    total_dist = 0.0
    total_time = 0
    for i in range(len(node_ids) - 1):
        u, v = node_ids[i], node_ids[i + 1]
        for edge in graph.adj.get(u, []):
            if edge.to_id == v:
                total_dist += edge.weight
                total_time += edge.time
                break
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
    if strategy == "distance":
        use_time = False
    elif strategy == "time":
        use_time = True
    elif strategy == "transport":
        use_time = False  # placeholder
    else:
        raise NotImplementedError(f"strategy '{strategy}' is not implemented")

    r_origin = _snap_to_road(graph, _resolve_way_to_node(graph, raw_json, origin))
    r_dest = _snap_to_road(graph, _resolve_way_to_node(graph, raw_json, destination))
    r_wps = [_snap_to_road(graph, _resolve_way_to_node(graph, raw_json, w)) for w in waypoints]

    key_nodes = list(dict.fromkeys([r_origin] + r_wps + [r_dest]))
    dijkstra_cache: dict[int, tuple[dict, dict]] = {}
    for node in key_nodes:
        dijkstra_cache[node] = _dijkstra_from(graph, node, use_time)

    def get_cost(a: int, b: int) -> float:
        return dijkstra_cache[a][0].get(b, float("inf"))

    def get_path(a: int, b: int) -> list[int]:
        _, prev = dijkstra_cache[a]
        return _reconstruct_path(prev, a, b)

    if not waypoints:
        path = get_path(r_origin, r_dest)
        if not path:
            raise ValueError("No path found between given points")
        dist, dur = _segment_stats(graph, path)
        return {
            "totalDistance": dist,
            "totalDuration": dur,
            "order": [origin, destination],
            "segments": [{"distance": dist, "duration": dur, "vehicle": "walk", "nodeIds": path}],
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
        path = get_path(stops_r[i], stops_r[i + 1])
        dist, dur = _segment_stats(graph, path)
        segments.append({"distance": dist, "duration": dur, "vehicle": "walk", "nodeIds": path})

    return {
        "totalDistance": sum(s["distance"] for s in segments),
        "totalDuration": sum(s["duration"] for s in segments),
        "order": stops_orig,
        "segments": segments,
    }
