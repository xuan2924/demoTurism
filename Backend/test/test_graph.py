"""Unit tests for Backend.algorithm.graph._build_graph"""
import math

import pytest

from Backend.algorithm.graph import (
    _build_graph,
    _haversine,
    Edge,
    Graph,
    Node,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

def _two_node_data(
    oneway: str | None = None,
    highway: str = "footway",
    extra_tags: dict | None = None,
) -> dict:
    """Minimal OSM dict: 2 nodes connected by 1 way."""
    tags = {"highway": highway}
    if oneway:
        tags["oneway"] = oneway
    if extra_tags:
        tags.update(extra_tags)
    return {
        "elements": [
            {"type": "node", "id": 1, "lat": 0.0, "lon": 0.0, "tags": {}},
            {"type": "node", "id": 2, "lat": 0.0, "lon": 0.001, "tags": {}},
            {"type": "way", "id": 100, "nodes": [1, 2], "tags": tags},
        ]
    }


# ---------------------------------------------------------------------------
# _haversine
# ---------------------------------------------------------------------------

class TestHaversine:
    def test_same_point_is_zero(self):
        assert _haversine(39.9, 116.4, 39.9, 116.4) == pytest.approx(0.0)

    def test_known_distance(self):
        # ~111 km per degree latitude
        d = _haversine(0.0, 0.0, 1.0, 0.0)
        assert 110_000 < d < 112_000

    def test_symmetry(self):
        d1 = _haversine(39.9, 116.4, 40.0, 116.5)
        d2 = _haversine(40.0, 116.5, 39.9, 116.4)
        assert d1 == pytest.approx(d2)


# ---------------------------------------------------------------------------
# _build_graph – structure
# ---------------------------------------------------------------------------

class TestBuildGraphStructure:
    def test_empty_data_returns_empty_graph(self):
        g = _build_graph({})
        assert isinstance(g, Graph)
        assert len(g.nodes) == 0
        assert len(g.adj) == 0

    def test_nodes_only_no_edges(self):
        data = {
            "elements": [
                {"type": "node", "id": 1, "lat": 0.0, "lon": 0.0, "tags": {}},
                {"type": "node", "id": 2, "lat": 1.0, "lon": 1.0, "tags": {}},
            ]
        }
        g = _build_graph(data)
        assert len(g.nodes) == 2
        assert all(len(edges) == 0 for edges in g.adj.values())

    def test_node_lookup_by_id(self):
        data = {
            "elements": [
                {"type": "node", "id": 42, "lat": 39.9, "lon": 116.4, "tags": {"name": "A"}},
            ]
        }
        g = _build_graph(data)
        node = g.nodes[42]
        assert node.lat == pytest.approx(39.9)
        assert node.lon == pytest.approx(116.4)
        assert node.tags["name"] == "A"

    def test_way_with_missing_node_skipped(self):
        data = {
            "elements": [
                {"type": "node", "id": 1, "lat": 0.0, "lon": 0.0, "tags": {}},
                # node 2 is absent
                {"type": "way", "id": 100, "nodes": [1, 2], "tags": {}},
            ]
        }
        g = _build_graph(data)
        assert len(g.adj.get(1, [])) == 0

    def test_non_highway_way_is_excluded_from_navigation_graph(self):
        data = {
            "elements": [
                {"type": "node", "id": 1, "lat": 0.0, "lon": 0.0, "tags": {}},
                {"type": "node", "id": 2, "lat": 0.0, "lon": 0.001, "tags": {}},
                {"type": "way", "id": 100, "nodes": [1, 2], "tags": {"building": "yes", "name": "Test Building"}},
            ]
        }
        g = _build_graph(data)
        assert len(g.adj[1]) == 0
        assert len(g.adj[2]) == 0


# ---------------------------------------------------------------------------
# _build_graph – edge direction
# ---------------------------------------------------------------------------

class TestEdgeDirection:
    def test_bidirectional_creates_two_edges(self):
        g = _build_graph(_two_node_data())
        assert len(g.adj[1]) == 1
        assert len(g.adj[2]) == 1
        assert g.adj[1][0].to_id == 2
        assert g.adj[2][0].to_id == 1

    def test_oneway_yes_creates_one_edge(self):
        g = _build_graph(_two_node_data(oneway="yes"))
        assert len(g.adj[1]) == 1
        assert g.adj[1][0].to_id == 2
        assert len(g.adj.get(2, [])) == 0

    def test_oneway_minus1_creates_reverse_edge(self):
        g = _build_graph(_two_node_data(oneway="-1"))
        assert len(g.adj.get(1, [])) == 0
        assert len(g.adj[2]) == 1
        assert g.adj[2][0].to_id == 1


# ---------------------------------------------------------------------------
# _build_graph – edge weight / time
# ---------------------------------------------------------------------------

class TestEdgeValues:
    def test_weight_is_positive_float(self):
        g = _build_graph(_two_node_data())
        edge: Edge = g.adj[1][0]
        assert isinstance(edge.weight, float)
        assert edge.weight > 0.0

    def test_walk_duration_is_positive_int(self):
        g = _build_graph(_two_node_data())
        edge: Edge = g.adj[1][0]
        walk_duration = edge.duration_for("walk")
        assert isinstance(walk_duration, int)
        assert walk_duration >= 0

    def test_walk_duration_within_ideal_speed_range(self):
        g = _build_graph(_two_node_data())
        edge: Edge = g.adj[1][0]
        walk_duration = edge.duration_for("walk")
        # 理想速度 1.4，拥挤度 ∈ [0.3, 1.0]，真实速度 ∈ [0.42, 1.4]
        assert math.floor(edge.weight / 1.4) <= walk_duration <= math.ceil(edge.weight / 0.42)

    def test_bidirectional_weights_equal(self):
        g = _build_graph(_two_node_data())
        w_ab = g.adj[1][0].weight
        w_ba = g.adj[2][0].weight
        assert w_ab == pytest.approx(w_ba)

    def test_tags_preserved_on_edge(self):
        g = _build_graph(_two_node_data(oneway="yes"))
        assert g.adj[1][0].tags["highway"] == "footway"

    def test_footway_defaults_to_walk_only(self):
        g = _build_graph(_two_node_data())
        edge: Edge = g.adj[1][0]
        assert edge.supports("walk")
        assert not edge.supports("bike")
        assert not edge.supports("ebike")

    def test_residential_defaults_to_walk_and_bike(self):
        g = _build_graph(_two_node_data(highway="residential"))
        edge: Edge = g.adj[1][0]
        assert edge.duration_for("walk") >= 0
        bike_duration = edge.duration_for("bike")
        assert bike_duration > 0
        # bike 理想速度 ∈ [2.0, 5.0]，拥挤度 ∈ [0.3, 1.0]，真实速度 ∈ [0.6, 5.0]
        assert round(edge.weight / 5.0) <= bike_duration <= round(edge.weight / 0.6)

    def test_footway_with_bicycle_yes_supports_bike(self):
        g = _build_graph(_two_node_data(extra_tags={"bicycle": "yes"}))
        edge: Edge = g.adj[1][0]
        assert edge.supports("walk")
        assert edge.supports("bike")

    def test_scenic_spot_uses_ebike_on_allowed_road(self):
        g = _build_graph(_two_node_data(highway="residential"), navigation_id=3)
        edge: Edge = g.adj[1][0]
        assert edge.supports("walk")
        assert edge.supports("ebike")
        assert not edge.supports("bike")
        # ebike 理想速度 5.0，拥挤度 ∈ [0.3, 1.0]，真实速度 ∈ [1.5, 5.0]
        ebike_duration = edge.duration_for("ebike")
        assert round(edge.weight / 5.0) <= ebike_duration <= round(edge.weight / 1.5)
