from __future__ import annotations

import pytest

from Backend.algorithm.indoor_navigation import (
    get_indoor_buildings,
    get_indoor_map,
    navigate_indoor,
)


def test_default_building_map_contains_floors_nodes_and_edges():
    buildings = get_indoor_buildings()

    assert buildings == [{
        "id": "default",
        "name": "默认室内建筑",
        "floors": ["1L", "2L", "3L"],
    }]

    indoor_map = get_indoor_map("default")

    assert indoor_map["buildingId"] == "default"
    assert indoor_map["buildingName"] == "默认室内建筑"
    assert indoor_map["floors"] == ["1L", "2L", "3L"]
    assert len(indoor_map["nodes"]) == 31
    assert len(indoor_map["edges"]) == 35
    assert indoor_map["nodes"][0]["lat"] == pytest.approx(39.924045)
    assert indoor_map["nodes"][0]["lon"] == pytest.approx(116.518429)
    assert indoor_map["nodes"][0]["connectedEdgeIds"] == [0, 32, 34]


def test_node_connected_edge_ids_are_derived_from_returned_edges():
    indoor_map = get_indoor_map("default")
    incidence: dict[int, list[int]] = {}

    for edge in indoor_map["edges"]:
        incidence.setdefault(edge["startNode"], []).append(edge["id"])
        incidence.setdefault(edge["endNode"], []).append(edge["id"])

    for node in indoor_map["nodes"]:
        assert sorted(node["connectedEdgeIds"]) == sorted(incidence.get(node["id"], []))

    nodes_by_id = {node["id"]: node for node in indoor_map["nodes"]}
    assert nodes_by_id[0]["connectedEdgeIds"] == [0, 32, 34]
    assert nodes_by_id[10]["connectedEdgeIds"] == [11, 32, 33]


def test_same_floor_distance_route_uses_shortest_path():
    result = navigate_indoor("default", origin=1, destination=5, waypoints=[], strategy="distance")

    assert result["order"] == [1, 5]
    assert result["segments"][0]["nodeIds"] == [1, 2, 4, 5]
    assert result["segments"][0]["distance"] == 57
    assert result["segments"][0]["duration"] == 57
    assert result["segments"][0]["steps"] == [{
        "type": "walk",
        "fromFloor": "1L",
        "toFloor": "1L",
        "nodeIds": [1, 2, 4, 5],
        "distance": 57,
        "duration": 57,
    }]


def test_cross_floor_route_splits_elevator_step():
    result = navigate_indoor("default", origin=1, destination=20, waypoints=[], strategy="distance")

    assert result["order"] == [1, 20]
    assert result["segments"][0]["nodeIds"] == [1, 0, 20]
    assert result["segments"][0]["steps"] == [
        {
            "type": "walk",
            "fromFloor": "1L",
            "toFloor": "1L",
            "nodeIds": [1, 0],
            "distance": 25,
            "duration": 25,
        },
        {
            "type": "elevator",
            "fromFloor": "1L",
            "toFloor": "3L",
            "nodeIds": [0, 20],
            "distance": 0,
            "duration": 1,
        },
    ]


def test_waypoints_are_optimized_by_total_distance():
    result = navigate_indoor("default", origin=1, destination=5, waypoints=[9, 4], strategy="distance")

    assert result["order"] == [1, 4, 9, 5]
    assert len(result["segments"]) == 3
    assert result["totalDistance"] == 79


def test_same_origin_destination_returns_zero_segment():
    result = navigate_indoor("default", origin=1, destination=1, waypoints=[], strategy="distance")

    assert result["totalDistance"] == 0
    assert result["totalDuration"] == 0
    assert result["segments"] == [{
        "distance": 0,
        "duration": 0,
        "vehicle": "walk",
        "nodeIds": [1],
        "steps": [],
    }]


def test_unknown_building_raises_key_error():
    with pytest.raises(KeyError):
        get_indoor_map("unknown")


def test_unknown_node_raises_key_error():
    with pytest.raises(KeyError):
        navigate_indoor("default", origin=999, destination=1, waypoints=[], strategy="distance")


def test_invalid_strategy_raises_not_implemented():
    with pytest.raises(NotImplementedError):
        navigate_indoor("default", origin=1, destination=2, waypoints=[], strategy="fastest")
