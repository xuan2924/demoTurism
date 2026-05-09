"""
Unit tests for Backend.algorithm.navigation.navigate()

Test graph topology:
    1 --100m,50s-- 2 --100m,50s-- 3
    |                              |
    +--------250m,80s--------------+
    2 --100m,50s-- 4
    3 --100m,50s-- 4

Key properties:
    - 1->3 via 2:   distance=200m, time=100s  (shorter distance)
    - 1->3 direct:  distance=250m, time=80s   (shorter time)
    - 1->4 via 2:   distance=200m, time=100s
    - 1->4 via 3:   distance=350m, time=130s
"""

from unittest.mock import patch

import pytest

from Backend.algorithm.graph import Edge, Graph, Node
from Backend.algorithm.navigation import navigate


def _make_graph() -> Graph:
    g = Graph()
    for nid in [1, 2, 3, 4]:
        g.add_node(Node(id=nid, lat=0.0, lon=0.0))

    pairs = [
        (1, 2, 100, 50),
        (2, 3, 100, 50),
        (1, 3, 250, 80),
        (2, 4, 100, 50),
        (3, 4, 100, 50),
    ]
    for a, b, w, t in pairs:
        g.add_edge(a, b, w, t, {})
        g.add_edge(b, a, w, t, {})

    return g


def _make_graph_with_building_way() -> Graph:
    g = Graph()
    nodes = {
        1: (0.0, 0.0),
        2: (0.0, 0.001),
        3: (0.001, 0.001),
        4: (0.001, 0.0),
        10: (0.0002, 0.0002),
        11: (0.0002, 0.0003),
        12: (0.0003, 0.0003),
        13: (0.0003, 0.0002),
    }
    for nid, (lat, lon) in nodes.items():
        g.add_node(Node(id=nid, lat=lat, lon=lon))

    road_tags = {"highway": "footway"}
    building_tags = {"building": "yes"}
    road_pairs = [(1, 2), (2, 3), (3, 4), (4, 1)]
    for a, b in road_pairs:
        g.add_edge(a, b, 100, 50, road_tags)
        g.add_edge(b, a, 100, 50, road_tags)

    building_pairs = [(10, 11), (11, 12), (12, 13), (13, 10)]
    for a, b in building_pairs:
        g.add_edge(a, b, 20, 10, building_tags)
        g.add_edge(b, a, 20, 10, building_tags)

    return g


def _make_transport_graph() -> Graph:
    g = Graph()
    for nid in [1, 2, 3]:
        g.add_node(Node(id=nid, lat=0.0, lon=0.0))

    g.add_edge(1, 2, 100, 10, {}, modes={"walk"}, durations={"walk": 10})
    g.add_edge(2, 1, 100, 10, {}, modes={"walk"}, durations={"walk": 10})
    g.add_edge(2, 3, 100, 50, {}, modes={"walk", "bike"}, durations={"walk": 50, "bike": 10})
    g.add_edge(3, 2, 100, 50, {}, modes={"walk", "bike"}, durations={"walk": 50, "bike": 10})
    g.add_edge(1, 3, 150, 70, {}, modes={"walk", "bike"}, durations={"walk": 70, "bike": 30})
    g.add_edge(3, 1, 150, 70, {}, modes={"walk", "bike"}, durations={"walk": 70, "bike": 30})
    return g


def _make_distance_walk_only_graph() -> Graph:
    g = Graph()
    for nid in [1, 2, 3]:
        g.add_node(Node(id=nid, lat=0.0, lon=0.0))

    g.add_edge(1, 2, 100, 50, {}, modes={"walk"}, durations={"walk": 50})
    g.add_edge(2, 1, 100, 50, {}, modes={"walk"}, durations={"walk": 50})
    g.add_edge(2, 3, 100, 50, {}, modes={"walk"}, durations={"walk": 50})
    g.add_edge(3, 2, 100, 50, {}, modes={"walk"}, durations={"walk": 50})
    g.add_edge(1, 3, 50, 20, {}, modes={"bike"}, durations={"bike": 20})
    g.add_edge(3, 1, 50, 20, {}, modes={"bike"}, durations={"bike": 20})
    return g


GRAPH = _make_graph()
GRAPH_WITH_BUILDING_WAY = _make_graph_with_building_way()
TRANSPORT_GRAPH = _make_transport_graph()
DISTANCE_WALK_ONLY_GRAPH = _make_distance_walk_only_graph()

# Minimal OSM JSON for _resolve_way_to_node (all test nodes are plain nodes in graph)
_RAW_JSON = {
    "elements": [
        {"type": "node", "id": nid, "lat": 0.0, "lon": 0.0} for nid in [1, 2, 3, 4]
    ]
}


@pytest.fixture(autouse=True)
def mock_graph():
    with (
        patch("Backend.algorithm.navigation.get_navigation_graph", return_value=GRAPH),
        patch("Backend.algorithm.navigation.load_navigation_json_by_id", return_value=_RAW_JSON),
    ):
        yield


# ---------------------------------------------------------------------------
# distance strategy
# ---------------------------------------------------------------------------

def test_distance_prefers_shorter_path():
    result = navigate(1, origin=1, destination=3, waypoints=[], strategy="distance")
    assert result["totalDistance"] == 200
    assert result["order"] == [1, 3]
    assert result["segments"][0]["nodeIds"] == [1, 2, 3]
    assert result["segments"][0]["vehicle"] == "walk"


def test_distance_direct_when_shorter():
    # 1->2 direct edge is the only 1-hop option, distance=100
    result = navigate(1, origin=1, destination=2, waypoints=[], strategy="distance")
    assert result["totalDistance"] == 100
    assert result["segments"][0]["nodeIds"] == [1, 2]


def test_distance_ignores_bike_only_shortcut():
    raw_json = {
        "elements": [
            {"type": "node", "id": nid, "lat": 0.0, "lon": 0.0} for nid in [1, 2, 3]
        ]
    }
    with (
        patch("Backend.algorithm.navigation.get_navigation_graph", return_value=DISTANCE_WALK_ONLY_GRAPH),
        patch("Backend.algorithm.navigation.load_navigation_json_by_id", return_value=raw_json),
    ):
        result = navigate(999, origin=1, destination=3, waypoints=[], strategy="distance")

    assert result["totalDistance"] == 200
    assert result["totalDuration"] == 100
    assert result["segments"][0]["nodeIds"] == [1, 2, 3]
    assert result["segments"][0]["vehicle"] == "walk"


# ---------------------------------------------------------------------------
# time strategy
# ---------------------------------------------------------------------------

def test_time_prefers_faster_path():
    result = navigate(1, origin=1, destination=3, waypoints=[], strategy="time")
    assert result["totalDuration"] == 80
    assert result["order"] == [1, 3]
    assert result["segments"][0]["nodeIds"] == [1, 3]


# ---------------------------------------------------------------------------
# transport strategy
# ---------------------------------------------------------------------------

def test_transport_prefers_fastest_mixed_modes():
    raw_json = {
        "elements": [
            {"type": "node", "id": nid, "lat": 0.0, "lon": 0.0} for nid in [1, 2, 3]
        ]
    }
    with (
        patch("Backend.algorithm.navigation.get_navigation_graph", return_value=TRANSPORT_GRAPH),
        patch("Backend.algorithm.navigation.load_navigation_json_by_id", return_value=raw_json),
    ):
        result = navigate(999, origin=1, destination=3, waypoints=[], strategy="transport")

    assert result["totalDistance"] == 200
    assert result["totalDuration"] == 20
    assert result["segments"][0]["nodeIds"] == [1, 2, 3]
    assert result["segments"][0]["vehicle"] == "mixed"
    assert result["segments"][0]["steps"] == [
        {"vehicle": "walk", "nodeIds": [1, 2], "distance": 100, "duration": 10},
        {"vehicle": "bike", "nodeIds": [2, 3], "distance": 100, "duration": 10},
    ]


def test_transport_single_bike_segment_still_reports_mixed_vehicle():
    graph = Graph()
    for nid in [1, 2]:
        graph.add_node(Node(id=nid, lat=0.0, lon=0.0))
    graph.add_edge(1, 2, 100, 40, {}, modes={"walk", "bike"}, durations={"walk": 40, "bike": 10})
    graph.add_edge(2, 1, 100, 40, {}, modes={"walk", "bike"}, durations={"walk": 40, "bike": 10})

    raw_json = {"elements": [{"type": "node", "id": nid, "lat": 0.0, "lon": 0.0} for nid in [1, 2]]}
    with (
        patch("Backend.algorithm.navigation.get_navigation_graph", return_value=graph),
        patch("Backend.algorithm.navigation.load_navigation_json_by_id", return_value=raw_json),
    ):
        result = navigate(999, origin=1, destination=2, waypoints=[], strategy="transport")

    assert result["segments"][0]["steps"] == [
        {"vehicle": "bike", "nodeIds": [1, 2], "distance": 100, "duration": 10},
    ]
    assert result["segments"][0]["vehicle"] == "mixed"


# ---------------------------------------------------------------------------
# same origin and destination
# ---------------------------------------------------------------------------

def test_same_origin_destination():
    result = navigate(1, origin=2, destination=2, waypoints=[], strategy="distance")
    assert result["totalDistance"] == 0
    assert result["totalDuration"] == 0
    assert result["order"] == [2, 2]
    assert len(result["segments"]) == 1
    assert result["segments"][0]["nodeIds"] == [2]
    assert result["segments"][0]["distance"] == 0
    assert result["segments"][0]["duration"] == 0


# ---------------------------------------------------------------------------
# waypoints
# ---------------------------------------------------------------------------

def test_single_waypoint():
    # origin=1, waypoint=[3], dest=4, strategy=distance
    # 1->3->4: 200+100=300m  (1->3 via 2 = 200m, then 3->4 = 100m)
    # 1->3 direct + 3->4: 250+100=350m  (but distance strategy picks 200m for 1->3)
    result = navigate(1, origin=1, destination=4, waypoints=[3], strategy="distance")
    assert result["totalDistance"] == 300
    assert result["order"] == [1, 3, 4]
    assert len(result["segments"]) == 2
    assert result["segments"][0]["nodeIds"] == [1, 2, 3]
    assert result["segments"][1]["nodeIds"] == [3, 4]


def test_waypoint_order_optimized():
    # origin=1, waypoints=[3,2], dest=4, strategy=distance
    # Order 1->2->3->4: 100+100+100 = 300m
    # Order 1->3->2->4: 200+100+100 = 400m  (1->3 via 2 costs 200m)
    # Optimal: [1,2,3,4]
    result = navigate(1, origin=1, destination=4, waypoints=[3, 2], strategy="distance")
    assert result["order"] == [1, 2, 3, 4]
    assert result["totalDistance"] == 300


# ---------------------------------------------------------------------------
# return structure
# ---------------------------------------------------------------------------

def test_result_structure():
    result = navigate(1, origin=1, destination=3, waypoints=[], strategy="distance")
    assert "totalDistance" in result
    assert "totalDuration" in result
    assert "order" in result
    assert "segments" in result
    seg = result["segments"][0]
    assert "distance" in seg
    assert "duration" in seg
    assert seg["vehicle"] == "walk"
    assert "nodeIds" in seg
    assert "steps" in seg


# ---------------------------------------------------------------------------
# unknown strategy
# ---------------------------------------------------------------------------

def test_unknown_strategy_raises():
    with pytest.raises(NotImplementedError):
        navigate(1, origin=1, destination=3, waypoints=[], strategy="foot")


def test_building_way_snaps_to_nearest_road_node():
    raw_json = {
        "elements": [
            {"type": "node", "id": nid, "lat": GRAPH_WITH_BUILDING_WAY.nodes[nid].lat, "lon": GRAPH_WITH_BUILDING_WAY.nodes[nid].lon}
            for nid in GRAPH_WITH_BUILDING_WAY.nodes
        ] + [
            {"type": "way", "id": 1000, "nodes": [10, 11, 12, 13, 10], "tags": {"building": "yes", "name": "Test Building"}},
        ]
    }

    with (
        patch("Backend.algorithm.navigation.get_navigation_graph", return_value=GRAPH_WITH_BUILDING_WAY),
        patch("Backend.algorithm.navigation.load_navigation_json_by_id", return_value=raw_json),
    ):
        result = navigate(1, origin=1000, destination=3, waypoints=[], strategy="distance")

    assert result["order"] == [1000, 3]
    assert result["segments"][0]["nodeIds"] == [1, 2, 3]
