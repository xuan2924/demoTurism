# Indoor Navigation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build backend-computed indoor navigation with multi-waypoint routing and H5/App Leaflet rendering from `Data/indoor/indoor.json`.

**Architecture:** Add a focused backend indoor data/algorithm layer, expose indoor building/map APIs plus `/api/route/indoor`, then adapt the existing frontend navigation flow for indoor point selection and floor-aware route rendering. Keep the first release on a single default building while preserving a `buildingId` contract for multiple buildings.

**Tech Stack:** FastAPI, Pydantic, pytest, Vue 3 Composition API, uni-app, Leaflet, Node test modules.

---

## File Structure

- Create `Backend/algorithm/indoor_navigation.py`: load indoor JSON, normalize building data, build a graph, run Dijkstra, optimize waypoint order, and split route steps by floor/elevator transitions.
- Modify `Backend/routers/router.py`: add Pydantic request model and `POST /api/route/indoor`.
- Create `Backend/routers/indoor.py`: add `GET /api/indoor/buildings` and `GET /api/indoor/buildings/{building_id}/map`.
- Modify `Backend/main.py`: mount the new indoor router.
- Create `Backend/test/test_indoor_navigation.py`: algorithm tests for same-floor, cross-floor, waypoint optimization, invalid ids, and unreachable data.
- Modify `Backend/test/test_api.py`: API envelope tests for indoor map and route errors.
- Create `frontend/src/utils/indoor-api.ts`: request and validation utilities for indoor endpoints.
- Create `frontend/src/utils/indoor-render.ts`: pure helpers for indexing, floor filtering, visible route extraction, and Leaflet rendering entry points.
- Create `frontend/src/utils/indoor-render.js`: ESM mirror of pure helper functions used by Node tests.
- Create `frontend/tests/indoor-render.test.mjs`: Node tests for pure indoor render helpers.
- Create `frontend/src/pages/navigation/indoor-select.vue`: indoor point selector with search, floor/type grouping, and event return.
- Modify `frontend/src/pages.json`: register `pages/navigation/indoor-select`.
- Modify `frontend/src/components/navigation/navigation.types.ts`: add indoor strategy and indoor path detail types only if the page needs stronger typing.
- Modify `frontend/src/pages/navigation/indoor.vue`: replace static content with API-driven indoor navigation, route calculation, floor switching, and Leaflet rendering.

## Implementation Tasks

### Task 1: Backend Indoor Algorithm

**Files:**
- Create: `Backend/algorithm/indoor_navigation.py`
- Test: `Backend/test/test_indoor_navigation.py`

- [ ] **Step 1: Write failing tests for indoor graph loading and routing**

Create `Backend/test/test_indoor_navigation.py` with these tests:

```python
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
    assert indoor_map["floors"] == ["1L", "2L", "3L"]
    assert len(indoor_map["nodes"]) == 31
    assert len(indoor_map["edges"]) == 35
    assert indoor_map["nodes"][0]["lat"] == pytest.approx(39.924045)
    assert indoor_map["nodes"][0]["lon"] == pytest.approx(116.518429)
    assert indoor_map["nodes"][0]["connectedEdgeIds"] == [0]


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
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
python -m pytest Backend/test/test_indoor_navigation.py -q
```

Expected: FAIL during import with `ModuleNotFoundError` or `ImportError` for `Backend.algorithm.indoor_navigation`.

- [ ] **Step 3: Implement indoor algorithm module**

Create `Backend/algorithm/indoor_navigation.py`:

```python
from __future__ import annotations

import heapq
import json
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations
from pathlib import Path
from typing import Literal, cast

Strategy = Literal["distance", "time", "transport"]
DEFAULT_BUILDING_ID = "default"
DEFAULT_BUILDING_NAME = "默认室内建筑"
INDOOR_DATA_PATH = Path(__file__).resolve().parents[2] / "Data" / "indoor" / "indoor.json"


@dataclass(frozen=True)
class IndoorNode:
    id: int
    name: str
    type: str
    floor: str
    lat: float
    lon: float
    connected_edge_ids: tuple[int, ...]


@dataclass(frozen=True)
class IndoorEdge:
    id: int
    start_node: int
    end_node: int
    distance: float
    walk_speed: float
    bike_speed: float
    ebike_speed: float


@dataclass(frozen=True)
class IndoorGraph:
    nodes: dict[int, IndoorNode]
    edges: list[IndoorEdge]
    adj: dict[int, list[tuple[int, IndoorEdge]]]
    floors: list[str]


def _floor_sort_key(floor: str) -> tuple[int, str]:
    if floor.startswith("B") and floor[1:].isdigit():
        return (-int(floor[1:]), floor)
    number = "".join(ch for ch in floor if ch.isdigit())
    if number:
        return (int(number), floor)
    return (10_000, floor)


@lru_cache(maxsize=1)
def _load_raw_data() -> dict:
    with INDOOR_DATA_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


@lru_cache(maxsize=1)
def _get_graph() -> IndoorGraph:
    data = _load_raw_data()
    nodes = {
        int(node["id"]): IndoorNode(
            id=int(node["id"]),
            name=str(node["name"]),
            type=str(node["type"]),
            floor=str(node["floor"]),
            lat=float(node["latitude"]),
            lon=float(node["longitude"]),
            connected_edge_ids=tuple(int(edge_id) for edge_id in node.get("connected_edges", [])),
        )
        for node in data.get("nodes", [])
    }

    edges = [
        IndoorEdge(
            id=int(edge["id"]),
            start_node=int(edge["start_node"]),
            end_node=int(edge["end_node"]),
            distance=float(edge["distance"]),
            walk_speed=float(edge.get("walk_speed", 0)),
            bike_speed=float(edge.get("bike_speed", 0)),
            ebike_speed=float(edge.get("ebike_speed", 0)),
        )
        for edge in data.get("edges", [])
    ]

    adj: dict[int, list[tuple[int, IndoorEdge]]] = {node_id: [] for node_id in nodes}
    for edge in edges:
        if edge.start_node not in nodes or edge.end_node not in nodes:
            continue
        adj[edge.start_node].append((edge.end_node, edge))
        adj[edge.end_node].append((edge.start_node, edge))

    floors = sorted({node.floor for node in nodes.values()}, key=_floor_sort_key)
    return IndoorGraph(nodes=nodes, edges=edges, adj=adj, floors=floors)


def _assert_building(building_id: str) -> None:
    if building_id != DEFAULT_BUILDING_ID:
        raise KeyError(building_id)


def get_indoor_buildings() -> list[dict]:
    graph = _get_graph()
    return [{
        "id": DEFAULT_BUILDING_ID,
        "name": DEFAULT_BUILDING_NAME,
        "floors": graph.floors,
    }]


def get_indoor_map(building_id: str) -> dict:
    _assert_building(building_id)
    graph = _get_graph()
    return {
        "buildingId": DEFAULT_BUILDING_ID,
        "buildingName": DEFAULT_BUILDING_NAME,
        "floors": graph.floors,
        "nodes": [
            {
                "id": node.id,
                "name": node.name,
                "type": node.type,
                "floor": node.floor,
                "lat": node.lat,
                "lon": node.lon,
                "connectedEdgeIds": list(node.connected_edge_ids),
            }
            for node in graph.nodes.values()
        ],
        "edges": [
            {
                "id": edge.id,
                "startNode": edge.start_node,
                "endNode": edge.end_node,
                "distance": edge.distance,
                "walkSpeed": edge.walk_speed,
                "bikeSpeed": edge.bike_speed,
                "ebikeSpeed": edge.ebike_speed,
            }
            for edge in graph.edges
        ],
    }


def _edge_cost(edge: IndoorEdge, strategy: Strategy) -> float:
    if edge.walk_speed <= 0:
        return float("inf")
    if strategy == "distance":
        return edge.distance
    return edge.distance / edge.walk_speed


def _edge_duration(edge: IndoorEdge) -> int:
    if edge.walk_speed <= 0:
        return 0
    return max(1, round(edge.distance / edge.walk_speed))


def _dijkstra(graph: IndoorGraph, source: int, strategy: Strategy) -> tuple[dict[int, float], dict[int, int], dict[int, IndoorEdge]]:
    dist: dict[int, float] = {source: 0.0}
    prev: dict[int, int] = {}
    prev_edge: dict[int, IndoorEdge] = {}
    heap: list[tuple[float, int]] = [(0.0, source)]

    while heap:
        cost, node_id = heapq.heappop(heap)
        if cost > dist.get(node_id, float("inf")):
            continue
        for next_id, edge in graph.adj.get(node_id, []):
            edge_cost = _edge_cost(edge, strategy)
            if edge_cost == float("inf"):
                continue
            new_cost = cost + edge_cost
            if new_cost < dist.get(next_id, float("inf")):
                dist[next_id] = new_cost
                prev[next_id] = node_id
                prev_edge[next_id] = edge
                heapq.heappush(heap, (new_cost, next_id))

    return dist, prev, prev_edge


def _reconstruct(prev: dict[int, int], prev_edge: dict[int, IndoorEdge], source: int, target: int) -> tuple[list[int], list[IndoorEdge]]:
    if source == target:
        return [source], []
    nodes: list[int] = []
    edges: list[IndoorEdge] = []
    current = target
    while current != source:
        if current not in prev:
            return [], []
        nodes.append(current)
        edges.append(prev_edge[current])
        current = prev[current]
    nodes.append(source)
    nodes.reverse()
    edges.reverse()
    return nodes, edges


def _segment_stats(edges: list[IndoorEdge]) -> tuple[int, int]:
    return round(sum(edge.distance for edge in edges)), sum(_edge_duration(edge) for edge in edges)


def _flush_walk_step(graph: IndoorGraph, steps: list[dict], node_ids: list[int], edges: list[IndoorEdge]) -> None:
    if len(node_ids) < 2:
        return
    distance, duration = _segment_stats(edges)
    floor = graph.nodes[node_ids[0]].floor
    steps.append({
        "type": "walk",
        "fromFloor": floor,
        "toFloor": floor,
        "nodeIds": node_ids,
        "distance": distance,
        "duration": duration,
    })


def _build_steps(graph: IndoorGraph, node_ids: list[int], edges: list[IndoorEdge]) -> list[dict]:
    steps: list[dict] = []
    walk_nodes: list[int] = []
    walk_edges: list[IndoorEdge] = []

    for index, edge in enumerate(edges):
        a_id = node_ids[index]
        b_id = node_ids[index + 1]
        from_floor = graph.nodes[a_id].floor
        to_floor = graph.nodes[b_id].floor
        if from_floor != to_floor:
            _flush_walk_step(graph, steps, walk_nodes, walk_edges)
            walk_nodes = []
            walk_edges = []
            steps.append({
                "type": "elevator",
                "fromFloor": from_floor,
                "toFloor": to_floor,
                "nodeIds": [a_id, b_id],
                "distance": round(edge.distance),
                "duration": _edge_duration(edge),
            })
            continue

        if not walk_nodes:
            walk_nodes = [a_id, b_id]
        else:
            walk_nodes.append(b_id)
        walk_edges.append(edge)

    _flush_walk_step(graph, steps, walk_nodes, walk_edges)
    return steps


def _path_between(
    graph: IndoorGraph,
    cache: dict[int, tuple[dict[int, float], dict[int, int], dict[int, IndoorEdge]]],
    source: int,
    target: int,
) -> tuple[list[int], list[IndoorEdge]]:
    _, prev, prev_edge = cache[source]
    return _reconstruct(prev, prev_edge, source, target)


def _build_segment(graph: IndoorGraph, node_ids: list[int], edges: list[IndoorEdge]) -> dict:
    distance, duration = _segment_stats(edges)
    return {
        "distance": distance,
        "duration": duration,
        "vehicle": "walk",
        "nodeIds": node_ids,
        "steps": _build_steps(graph, node_ids, edges),
    }


def navigate_indoor(
    building_id: str,
    origin: int,
    destination: int,
    waypoints: list[int],
    strategy: str,
) -> dict:
    _assert_building(building_id)
    if strategy not in {"distance", "time", "transport"}:
        raise NotImplementedError(strategy)
    route_strategy = cast(Strategy, "time" if strategy == "transport" else strategy)
    graph = _get_graph()

    selected = [origin] + waypoints + [destination]
    for node_id in selected:
        if node_id not in graph.nodes:
            raise KeyError(node_id)

    key_nodes = list(dict.fromkeys(selected))
    cache = {node_id: _dijkstra(graph, node_id, route_strategy) for node_id in key_nodes}

    if origin == destination and not waypoints:
        return {
            "totalDistance": 0,
            "totalDuration": 0,
            "order": [origin, destination],
            "segments": [_build_segment(graph, [origin], [])],
        }

    def cost_between(a: int, b: int) -> float:
        return cache[a][0].get(b, float("inf"))

    best_waypoint_order = tuple(range(len(waypoints)))
    best_cost = float("inf")
    for order in permutations(range(len(waypoints))):
        stops = [origin] + [waypoints[index] for index in order] + [destination]
        total = sum(cost_between(stops[index], stops[index + 1]) for index in range(len(stops) - 1))
        if total < best_cost:
            best_cost = total
            best_waypoint_order = order

    if not waypoints:
        best_cost = cost_between(origin, destination)

    if best_cost == float("inf"):
        raise ValueError("No indoor path found")

    ordered_stops = [origin] + [waypoints[index] for index in best_waypoint_order] + [destination]
    segments = []
    for index in range(len(ordered_stops) - 1):
        node_ids, edges = _path_between(graph, cache, ordered_stops[index], ordered_stops[index + 1])
        if not node_ids:
            raise ValueError("No indoor path found")
        segments.append(_build_segment(graph, node_ids, edges))

    return {
        "totalDistance": sum(segment["distance"] for segment in segments),
        "totalDuration": sum(segment["duration"] for segment in segments),
        "order": ordered_stops,
        "segments": segments,
    }
```

- [ ] **Step 4: Run indoor algorithm tests**

Run:

```bash
python -m pytest Backend/test/test_indoor_navigation.py -q
```

Expected: PASS all tests in `test_indoor_navigation.py`.

- [ ] **Step 5: Commit backend algorithm**

Run:

```bash
git add Backend/algorithm/indoor_navigation.py Backend/test/test_indoor_navigation.py
git commit -m "feat: add indoor navigation algorithm"
```

### Task 2: Backend Indoor APIs

**Files:**
- Create: `Backend/routers/indoor.py`
- Modify: `Backend/routers/router.py`
- Modify: `Backend/main.py`
- Test: `Backend/test/test_api.py`

- [ ] **Step 1: Write failing API tests**

Append these tests to `Backend/test/test_api.py`:

```python
@pytest.mark.asyncio
async def test_indoor_buildings_returns_default_building():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/indoor/buildings")

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"] == [{
        "id": "default",
        "name": "默认室内建筑",
        "floors": ["1L", "2L", "3L"],
    }]


@pytest.mark.asyncio
async def test_indoor_map_unknown_building_returns_404_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/indoor/buildings/unknown/map")

    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["data"] is None


@pytest.mark.asyncio
async def test_indoor_route_success():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/indoor",
            json={
                "buildingId": "default",
                "origin": 1,
                "destination": 5,
                "waypoints": [],
                "strategy": "distance",
            },
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert body["data"]["order"] == [1, 5]
    assert body["data"]["segments"][0]["nodeIds"] == [1, 2, 4, 5]


@pytest.mark.asyncio
async def test_indoor_route_waypoints_too_many_returns_400_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/indoor",
            json={
                "buildingId": "default",
                "origin": 1,
                "destination": 5,
                "waypoints": [1, 2, 3, 4, 5, 6],
                "strategy": "distance",
            },
        )

    assert resp.status_code == 400
    body = resp.json()
    assert body["code"] == 400
    assert body["data"] is None


@pytest.mark.asyncio
async def test_indoor_route_unknown_node_returns_404_with_envelope():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/api/route/indoor",
            json={
                "buildingId": "default",
                "origin": 999,
                "destination": 5,
                "waypoints": [],
                "strategy": "distance",
            },
        )

    assert resp.status_code == 404
    body = resp.json()
    assert body["code"] == 404
    assert body["data"] is None
```

- [ ] **Step 2: Run API tests to verify they fail**

Run:

```bash
python -m pytest Backend/test/test_api.py -q
```

Expected: FAIL for `/api/indoor/buildings` and `/api/route/indoor` returning `404`.

- [ ] **Step 3: Add indoor router**

Create `Backend/routers/indoor.py`:

```python
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from Backend.algorithm.indoor_navigation import get_indoor_buildings, get_indoor_map
from Backend.utils.response import success_response

router = APIRouter()


@router.get("/buildings")
async def buildings():
    return success_response(data=get_indoor_buildings())


@router.get("/buildings/{building_id}/map")
async def building_map(building_id: str):
    try:
        return success_response(data=get_indoor_map(building_id))
    except KeyError:
        raise HTTPException(status_code=404, detail="室内建筑不存在")
```

- [ ] **Step 4: Add indoor route endpoint**

Modify `Backend/routers/router.py`:

```python
from Backend.algorithm.indoor_navigation import navigate_indoor
```

Add this model and endpoint below `OutdoorRouteReq` and `outdoor`:

```python
class IndoorRouteReq(BaseModel):
    buildingId: str
    origin: int
    destination: int
    waypoints: list[int] = Field(default_factory=list, max_length=5)
    strategy: Literal["distance", "time", "transport"]


@router.post("/indoor")
async def indoor(req: IndoorRouteReq):
    try:
        data = navigate_indoor(req.buildingId, req.origin, req.destination, req.waypoints, req.strategy)
    except KeyError:
        raise HTTPException(status_code=404, detail="室内建筑或点位不存在")
    except NotImplementedError:
        raise HTTPException(status_code=400, detail="策略参数无效")
    except ValueError:
        raise HTTPException(status_code=422, detail="无可行室内路径")
    return success_response(data=data)
```

- [ ] **Step 5: Mount indoor router**

Modify `Backend/main.py`:

```python
from .routers import indoor
```

Add this router include near the other router registrations:

```python
app.include_router(indoor.router, prefix="/api/indoor", tags=["indoor"])
```

- [ ] **Step 6: Run backend API tests**

Run:

```bash
python -m pytest Backend/test/test_api.py Backend/test/test_indoor_navigation.py -q
```

Expected: PASS.

- [ ] **Step 7: Commit backend APIs**

Run:

```bash
git add Backend/routers/indoor.py Backend/routers/router.py Backend/main.py Backend/test/test_api.py
git commit -m "feat: expose indoor navigation APIs"
```

### Task 3: Frontend Indoor API Utilities

**Files:**
- Create: `frontend/src/utils/indoor-api.ts`

- [ ] **Step 1: Create indoor API utility**

Create `frontend/src/utils/indoor-api.ts`:

```ts
import { buildApiUrl } from './api-base'

export type IndoorStrategyType = 'distance' | 'time' | 'transport'

export interface IndoorBuilding {
  id: string
  name: string
  floors: string[]
}

export interface IndoorNode {
  id: number
  name: string
  type: string
  floor: string
  lat: number
  lon: number
  connectedEdgeIds: number[]
}

export interface IndoorEdge {
  id: number
  startNode: number
  endNode: number
  distance: number
  walkSpeed: number
  bikeSpeed: number
  ebikeSpeed: number
}

export interface IndoorMap {
  buildingId: string
  buildingName: string
  floors: string[]
  nodes: IndoorNode[]
  edges: IndoorEdge[]
}

export interface IndoorRouteRequest {
  buildingId: string
  origin: number
  destination: number
  waypoints?: number[]
  strategy: IndoorStrategyType
}

export interface IndoorRouteStep {
  type: 'walk' | 'elevator'
  fromFloor: string
  toFloor: string
  nodeIds: number[]
  distance: number
  duration: number
}

export interface IndoorRouteSegment {
  distance: number
  duration: number
  vehicle: 'walk'
  nodeIds: number[]
  steps: IndoorRouteStep[]
}

export interface IndoorRouteResponse {
  totalDistance: number
  totalDuration: number
  order: number[]
  segments: IndoorRouteSegment[]
}

interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

function requestJson<T>(options: UniApp.RequestOptions): Promise<T> {
  return new Promise((resolve, reject) => {
    uni.request({
      ...options,
      success: (res) => {
        const response = res.data as ApiResponse<T>
        if (response.code === 200 && response.data !== null) {
          resolve(response.data)
          return
        }
        reject(new Error(response.message || '请求失败'))
      },
      fail: () => reject(new Error('网络请求失败')),
    })
  })
}

export function requestIndoorBuildings(): Promise<IndoorBuilding[]> {
  return requestJson<IndoorBuilding[]>({
    url: buildApiUrl('/api/indoor/buildings'),
    method: 'GET',
  })
}

export function requestIndoorMap(buildingId: string): Promise<IndoorMap> {
  return requestJson<IndoorMap>({
    url: buildApiUrl(`/api/indoor/buildings/${encodeURIComponent(buildingId)}/map`),
    method: 'GET',
  })
}

export function requestIndoorRoute(request: IndoorRouteRequest): Promise<IndoorRouteResponse> {
  return requestJson<IndoorRouteResponse>({
    url: buildApiUrl('/api/route/indoor'),
    method: 'POST',
    data: request,
    header: {
      'Content-Type': 'application/json',
    },
  })
}

export function validateIndoorRouteRequest(request: IndoorRouteRequest): { valid: boolean; error?: string } {
  if (!request.buildingId || typeof request.buildingId !== 'string') {
    return { valid: false, error: '室内建筑不能为空' }
  }

  if (typeof request.origin !== 'number') {
    return { valid: false, error: '起点不能为空' }
  }

  if (typeof request.destination !== 'number') {
    return { valid: false, error: '终点不能为空' }
  }

  if (request.waypoints && (!Array.isArray(request.waypoints) || request.waypoints.length > 5)) {
    return { valid: false, error: '途经点数量不能超过 5 个' }
  }

  if (!['distance', 'time', 'transport'].includes(request.strategy)) {
    return { valid: false, error: '策略参数无效' }
  }

  return { valid: true }
}
```

- [ ] **Step 2: Run TypeScript build check**

Run:

```bash
cd frontend
npm run build:h5
```

Expected: build succeeds without TypeScript errors from `indoor-api.ts`.

- [ ] **Step 3: Commit frontend API utility**

Run:

```bash
git add frontend/src/utils/indoor-api.ts
git commit -m "feat: add indoor navigation API client"
```

### Task 4: Frontend Indoor Render Helpers

**Files:**
- Create: `frontend/src/utils/indoor-render.ts`
- Create: `frontend/src/utils/indoor-render.js`
- Test: `frontend/tests/indoor-render.test.mjs`

- [ ] **Step 1: Write failing render helper tests**

Create `frontend/tests/indoor-render.test.mjs`:

```js
import assert from 'node:assert/strict'
import test from 'node:test'

import {
  buildIndoorIndexes,
  getEdgesForFloor,
  getRouteNodeIdsForFloor,
  formatIndoorStepName,
} from '../src/utils/indoor-render.js'

const indoorMap = {
  nodes: [
    { id: 1, name: 'DIOR', type: '时尚品牌', floor: '1L', lat: 1, lon: 1, connectedEdgeIds: [1] },
    { id: 2, name: '麻六记', type: '餐厅', floor: '1L', lat: 2, lon: 2, connectedEdgeIds: [1, 2] },
    { id: 10, name: '2L电梯', type: '电梯', floor: '2L', lat: 3, lon: 3, connectedEdgeIds: [2] },
  ],
  edges: [
    { id: 1, startNode: 1, endNode: 2, distance: 20, walkSpeed: 1, bikeSpeed: 0, ebikeSpeed: 0 },
    { id: 2, startNode: 2, endNode: 10, distance: 0, walkSpeed: 1, bikeSpeed: 0, ebikeSpeed: 0 },
  ],
}

test('buildIndoorIndexes maps nodes and edges by id', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.equal(indexes.nodeMap.get(1).name, 'DIOR')
  assert.equal(indexes.edgeMap.get(2).endNode, 10)
})

test('getEdgesForFloor includes same-floor edges and cross-floor elevator edges touching floor', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.deepEqual(getEdgesForFloor(indoorMap, indexes, '1L').map((edge) => edge.id), [1, 2])
  assert.deepEqual(getEdgesForFloor(indoorMap, indexes, '2L').map((edge) => edge.id), [2])
})

test('getRouteNodeIdsForFloor keeps contiguous route nodes visible on the floor', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.deepEqual(getRouteNodeIdsForFloor([1, 2, 10], indexes, '1L'), [1, 2, 10])
  assert.deepEqual(getRouteNodeIdsForFloor([1, 2, 10], indexes, '2L'), [2, 10])
})

test('formatIndoorStepName formats walk and elevator steps', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.equal(
    formatIndoorStepName({ type: 'walk', fromFloor: '1L', toFloor: '1L', nodeIds: [1, 2], distance: 20, duration: 20 }, indexes),
    'DIOR -> 麻六记'
  )
  assert.equal(
    formatIndoorStepName({ type: 'elevator', fromFloor: '1L', toFloor: '2L', nodeIds: [2, 10], distance: 0, duration: 1 }, indexes),
    '乘电梯 1L -> 2L'
  )
})
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```bash
node frontend/tests/indoor-render.test.mjs
```

Expected: FAIL with module not found for `frontend/src/utils/indoor-render.js`.

- [ ] **Step 3: Implement JS pure helpers**

Create `frontend/src/utils/indoor-render.js`:

```js
export function buildIndoorIndexes(indoorMap) {
  return {
    nodeMap: new Map((indoorMap?.nodes || []).map((node) => [node.id, node])),
    edgeMap: new Map((indoorMap?.edges || []).map((edge) => [edge.id, edge])),
  }
}

export function getEdgesForFloor(indoorMap, indexes, floor) {
  return (indoorMap?.edges || []).filter((edge) => {
    const start = indexes.nodeMap.get(edge.startNode)
    const end = indexes.nodeMap.get(edge.endNode)
    return Boolean(start && end && (start.floor === floor || end.floor === floor))
  })
}

export function getRouteNodeIdsForFloor(nodeIds, indexes, floor) {
  const visible = []
  for (let index = 0; index < nodeIds.length; index += 1) {
    const current = indexes.nodeMap.get(nodeIds[index])
    const prev = indexes.nodeMap.get(nodeIds[index - 1])
    const next = indexes.nodeMap.get(nodeIds[index + 1])
    if (
      current?.floor === floor ||
      (prev?.floor === floor && current) ||
      (next?.floor === floor && current)
    ) {
      visible.push(nodeIds[index])
    }
  }
  return visible
}

export function formatIndoorStepName(step, indexes) {
  if (step.type === 'elevator') {
    return `乘电梯 ${step.fromFloor} -> ${step.toFloor}`
  }
  const first = indexes.nodeMap.get(step.nodeIds[0])
  const last = indexes.nodeMap.get(step.nodeIds[step.nodeIds.length - 1])
  return `${first?.name || '起点'} -> ${last?.name || '终点'}`
}
```

- [ ] **Step 4: Implement TypeScript helper and Leaflet entry points**

Create `frontend/src/utils/indoor-render.ts`:

```ts
import type { FeatureGroup, Map as LeafletMap } from 'leaflet'
import type { IndoorMap, IndoorRouteResponse, IndoorRouteStep } from './indoor-api'

export interface IndoorIndexes {
  nodeMap: Map<number, IndoorMap['nodes'][number]>
  edgeMap: Map<number, IndoorMap['edges'][number]>
}

export function buildIndoorIndexes(indoorMap: Pick<IndoorMap, 'nodes' | 'edges'>): IndoorIndexes {
  return {
    nodeMap: new Map((indoorMap?.nodes || []).map((node) => [node.id, node])),
    edgeMap: new Map((indoorMap?.edges || []).map((edge) => [edge.id, edge])),
  }
}

export function getEdgesForFloor(indoorMap: Pick<IndoorMap, 'edges'>, indexes: IndoorIndexes, floor: string) {
  return (indoorMap?.edges || []).filter((edge) => {
    const start = indexes.nodeMap.get(edge.startNode)
    const end = indexes.nodeMap.get(edge.endNode)
    return Boolean(start && end && (start.floor === floor || end.floor === floor))
  })
}

export function getRouteNodeIdsForFloor(nodeIds: number[], indexes: IndoorIndexes, floor: string): number[] {
  const visible: number[] = []
  nodeIds.forEach((nodeId, index) => {
    const current = indexes.nodeMap.get(nodeId)
    const prev = indexes.nodeMap.get(nodeIds[index - 1])
    const next = indexes.nodeMap.get(nodeIds[index + 1])
    if (
      current?.floor === floor ||
      (prev?.floor === floor && current) ||
      (next?.floor === floor && current)
    ) {
      visible.push(nodeId)
    }
  })
  return visible
}

export function formatIndoorStepName(step: IndoorRouteStep, indexes: IndoorIndexes): string {
  if (step.type === 'elevator') {
    return `乘电梯 ${step.fromFloor} -> ${step.toFloor}`
  }
  const first = indexes.nodeMap.get(step.nodeIds[0])
  const last = indexes.nodeMap.get(step.nodeIds[step.nodeIds.length - 1])
  return `${first?.name || '起点'} -> ${last?.name || '终点'}`
}

export function getIndoorRouteFloorFragments(route: IndoorRouteResponse | null, indexes: IndoorIndexes, floor: string): number[][] {
  if (!route) return []
  return route.segments
    .map((segment) => getRouteNodeIdsForFloor(segment.nodeIds, indexes, floor))
    .filter((nodeIds) => nodeIds.length >= 2)
}

// #ifdef H5 || APP-PLUS
export function renderIndoorFloor(
  L: typeof import('leaflet'),
  map: LeafletMap,
  indoorMap: IndoorMap,
  floor: string,
  route: IndoorRouteResponse | null,
): FeatureGroup {
  const indexes = buildIndoorIndexes(indoorMap)
  const group = L.featureGroup()

  getEdgesForFloor(indoorMap, indexes, floor).forEach((edge) => {
    const start = indexes.nodeMap.get(edge.startNode)
    const end = indexes.nodeMap.get(edge.endNode)
    if (!start || !end) return
    L.polyline([[start.lat, start.lon], [end.lat, end.lon]], {
      color: start.floor === end.floor ? '#94a3b8' : '#64748b',
      weight: start.floor === end.floor ? 2 : 3,
      opacity: start.floor === end.floor ? 0.64 : 0.9,
      dashArray: start.floor === end.floor ? undefined : '4,6',
    }).addTo(group)
  })

  indoorMap.nodes
    .filter((node) => node.floor === floor)
    .forEach((node) => {
      L.circleMarker([node.lat, node.lon], {
        radius: node.type === '电梯' ? 6 : 4,
        color: node.type === '电梯' ? '#0f766e' : '#2563eb',
        fillColor: node.type === '电梯' ? '#14b8a6' : '#60a5fa',
        fillOpacity: 0.9,
        weight: 1,
      }).bindTooltip(node.name).addTo(group)
    })

  getIndoorRouteFloorFragments(route, indexes, floor).forEach((nodeIds) => {
    const points = nodeIds
      .map((nodeId) => indexes.nodeMap.get(nodeId))
      .filter(Boolean)
      .map((node) => [node!.lat, node!.lon] as [number, number])
    if (points.length >= 2) {
      L.polyline(points, {
        color: '#ef4444',
        weight: 5,
        opacity: 0.9,
      }).addTo(group)
    }
  })

  group.addTo(map)
  return group
}
// #endif
```

- [ ] **Step 5: Run render helper tests**

Run:

```bash
node frontend/tests/indoor-render.test.mjs
```

Expected: PASS.

- [ ] **Step 6: Run frontend build**

Run:

```bash
cd frontend
npm run build:h5
```

Expected: PASS.

- [ ] **Step 7: Commit render helpers**

Run:

```bash
git add frontend/src/utils/indoor-render.ts frontend/src/utils/indoor-render.js frontend/tests/indoor-render.test.mjs
git commit -m "feat: add indoor map render helpers"
```

### Task 5: Indoor Point Selector Page

**Files:**
- Create: `frontend/src/pages/navigation/indoor-select.vue`
- Modify: `frontend/src/pages.json`

- [ ] **Step 1: Add page route**

Modify `frontend/src/pages.json` and add this entry after `pages/navigation/internal-select`:

```json
{
  "path": "pages/navigation/indoor-select",
  "style": {
    "navigationStyle": "custom",
    "backgroundColor": "#FFFFFF"
  }
}
```

- [ ] **Step 2: Create indoor selector page**

Create `frontend/src/pages/navigation/indoor-select.vue`:

```vue
<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import type { IndoorMap, IndoorNode } from '../../utils/indoor-api'

const role = shallowRef<'origin' | 'destination' | 'waypoint'>('origin')
const index = shallowRef(0)
const keyword = shallowRef('')
const loading = shallowRef(true)
const indoorMap = shallowRef<IndoorMap | null>(null)

const nodes = computed(() => indoorMap.value?.nodes || [])
const filteredNodes = computed(() => {
  const value = keyword.value.trim().toLowerCase()
  if (!value) return nodes.value
  return nodes.value.filter((node) => (
    node.name.toLowerCase().includes(value) ||
    node.type.toLowerCase().includes(value) ||
    node.floor.toLowerCase().includes(value)
  ))
})

const groupedSections = computed(() => {
  const groups: Record<string, IndoorNode[]> = {}
  filteredNodes.value.forEach((node) => {
    const key = `${node.floor} · ${node.type}`
    if (!groups[key]) groups[key] = []
    groups[key].push(node)
  })
  return Object.keys(groups).map((title) => ({ title, nodes: groups[title] }))
})

function closePage() {
  uni.navigateBack()
}

function selectNode(node: IndoorNode) {
  const eventData = {
    id: node.id,
    name: node.name,
    role: role.value,
    index: index.value,
  }
  uni.$emit('indoorSpotSelected', eventData)
  uni.setStorageSync('pendingIndoorSpotSelection', eventData)
  uni.navigateBack()
}

onLoad((options) => {
  if (options.role) {
    role.value = options.role as 'origin' | 'destination' | 'waypoint'
  }
  if (options.index) {
    index.value = Number.parseInt(String(options.index), 10) || 0
  }
})

onMounted(() => {
  try {
    const stored = uni.getStorageSync('currentIndoorMap') as IndoorMap | undefined
    indoorMap.value = stored?.nodes?.length ? stored : null
    if (!indoorMap.value) {
      uni.showToast({ title: '请先加载室内地图', icon: 'none' })
    }
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <view class="page">
    <view class="nav-bar">
      <text class="nav-title">选择室内点位</text>
      <view class="nav-close" @click="closePage">
        <text class="nav-close-icon">×</text>
      </view>
    </view>

    <view class="search-wrap">
      <view class="search-box">
        <text class="search-icon">⌕</text>
        <input
          v-model="keyword"
          class="search-input"
          placeholder="搜索店铺/设施/楼层"
          placeholder-class="search-placeholder"
          confirm-type="search"
        />
      </view>
    </view>

    <scroll-view scroll-y show-scrollbar="false" class="scroll-area">
      <view v-for="section in groupedSections" :key="section.title" class="section">
        <view class="section-head">
          <text class="section-title">{{ section.title }}</text>
        </view>
        <view class="node-grid">
          <view v-for="node in section.nodes" :key="node.id" class="node-chip" @click="selectNode(node)">
            <text class="node-name">{{ node.name }}</text>
            <text class="node-meta">{{ node.floor }} · {{ node.type }}</text>
          </view>
        </view>
      </view>

      <view v-if="!loading && groupedSections.length === 0" class="empty-result">
        <text class="empty-text">未找到匹配的室内点位</text>
      </view>

      <view v-if="loading" class="empty-result">
        <text class="empty-text">加载中...</text>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  height: 100vh;
  overflow: hidden;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.nav-bar {
  position: relative;
  height: 88rpx;
  padding-top: var(--status-bar-height);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: content-box;
}

.nav-title {
  font-size: 34rpx;
  font-weight: 700;
  color: #111827;
  line-height: 1;
}

.nav-close {
  position: absolute;
  right: 28rpx;
  top: calc(var(--status-bar-height) + 18rpx);
  width: 52rpx;
  height: 52rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-close-icon {
  font-size: 42rpx;
  color: #334155;
  line-height: 1;
}

.search-wrap {
  padding: 16rpx 32rpx 24rpx;
}

.search-box {
  height: 76rpx;
  border-radius: 999rpx;
  background: #f2f5f8;
  display: flex;
  align-items: center;
  padding: 0 28rpx;
  gap: 16rpx;
}

.search-icon {
  font-size: 32rpx;
  color: #64748b;
  line-height: 1;
}

.search-input {
  flex: 1;
  height: 100%;
  font-size: 28rpx;
  color: #0f172a;
}

.search-placeholder {
  color: #94a3b8;
}

.scroll-area {
  flex: 1;
  min-height: 0;
  padding: 0 32rpx 48rpx;
  box-sizing: border-box;
}

.section {
  margin-top: 28rpx;
}

.section-head {
  margin-bottom: 18rpx;
}

.section-title {
  font-size: 28rpx;
  font-weight: 700;
  color: #0f172a;
}

.node-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16rpx;
}

.node-chip {
  min-height: 104rpx;
  border-radius: 18rpx;
  background: #f8fafc;
  border: 1rpx solid #e2e8f0;
  padding: 16rpx;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 10rpx;
  box-sizing: border-box;
}

.node-name {
  font-size: 28rpx;
  color: #111827;
  font-weight: 700;
  line-height: 1.25;
  word-break: break-all;
}

.node-meta {
  font-size: 22rpx;
  color: #64748b;
  line-height: 1.2;
}

.empty-result {
  padding: 80rpx 0;
  text-align: center;
}

.empty-text {
  font-size: 28rpx;
  color: #94a3b8;
}
</style>
```

- [ ] **Step 3: Run frontend build**

Run:

```bash
cd frontend
npm run build:h5
```

Expected: PASS.

- [ ] **Step 4: Commit selector page**

Run:

```bash
git add frontend/src/pages/navigation/indoor-select.vue frontend/src/pages.json
git commit -m "feat: add indoor point selector"
```

### Task 6: Indoor Navigation Page Integration

**Files:**
- Modify: `frontend/src/pages/navigation/indoor.vue`

- [ ] **Step 1: Replace indoor page script with API-driven state**

In `frontend/src/pages/navigation/indoor.vue`, replace the existing `<script setup lang="ts">` block with a script that:

```ts
import { computed, getCurrentInstance, nextTick, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { onBackPress, onShow } from '@dcloudio/uni-app'
import NavigationBottomDock from '../../components/navigation/NavigationBottomDock.vue'
import NavigationSceneSwitch from '../../components/navigation/NavigationSceneSwitch.vue'
import OutdoorPathList from '../../components/navigation/OutdoorPathList.vue'
import OutdoorPlannerPanel from '../../components/navigation/OutdoorPlannerPanel.vue'
import OutdoorRouteSummary from '../../components/navigation/OutdoorRouteSummary.vue'
import type { NavigationTabItem, PathListItem, RoutePoint, StrategyType } from '../../components/navigation/navigation.types'
import {
  requestIndoorBuildings,
  requestIndoorMap,
  requestIndoorRoute,
  validateIndoorRouteRequest,
  type IndoorMap,
  type IndoorRouteResponse,
  type IndoorRouteStep,
} from '../../utils/indoor-api'
import { buildIndoorIndexes, formatIndoorStepName } from '../../utils/indoor-render'

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { renderIndoorFloor } from '../../utils/indoor-render'
// #endif

const pageInstance = getCurrentInstance()
const MAX_WAYPOINTS = 5
const SEGMENT_COLORS = ['#3b82f6', '#f97316', '#10b981', '#8b5cf6', '#ef4444', '#14b8a6']

const buildingId = shallowRef('default')
const buildingName = shallowRef('默认室内建筑')
const indoorMap = shallowRef<IndoorMap | null>(null)
const currentFloor = shallowRef('')
const strategyType = shallowRef<StrategyType>('distance')
const routeResult = shallowRef<IndoorRouteResponse | null>(null)
const points = ref<RoutePoint[]>([
  { name: '选择起点', closable: false, role: 'origin' },
  { name: '选择终点', closable: false, role: 'destination' },
])
let debounceTimer: ReturnType<typeof setTimeout> | null = null

const navigationTabs: NavigationTabItem[] = [
  { key: 'home', label: '首页', icon: '/static/icons/home.svg', url: '/pages/index/index' },
  { key: 'navigation', label: '导航', icon: '/static/icons/nav-active.svg', activeIcon: '/static/icons/nav-active.svg', url: '/pages/navigation/outdoor' },
  { key: 'trip', label: '我的行程', icon: '/static/icons/trip.svg', url: '/pages/trip/index' },
  { key: 'discovery', label: '探索', icon: '/static/icons/location.svg', url: '/pages/diary/index' },
]

const floors = computed(() => indoorMap.value?.floors || [])
const indexes = computed(() => indoorMap.value ? buildIndoorIndexes(indoorMap.value) : null)
const pathList = computed<PathListItem[]>(() => {
  if (!routeResult.value || !indexes.value) return []
  const items: PathListItem[] = []
  routeResult.value.segments.forEach((segment, segmentIndex) => {
    segment.steps.forEach((step: IndoorRouteStep, stepIndex: number) => {
      items.push({
        idx: items.length + 1,
        name: formatIndoorStepName(step, indexes.value!),
        meta: `${step.distance}m · ${step.duration < 60 ? '<1min' : `${Math.round(step.duration / 60)}min`}`,
        color: SEGMENT_COLORS[(segmentIndex + stepIndex) % SEGMENT_COLORS.length],
      })
    })
  })
  return items
})

function formatDistance(distance?: number) {
  if (!distance) return '--'
  return `${distance}m`
}

function formatTime(duration?: number) {
  if (!duration) return '--'
  if (duration < 60) return '<1min'
  return `${Math.round(duration / 60)}min`
}

function goOutdoor() {
  uni.switchTab({ url: '/pages/navigation/outdoor' })
}

function goTab(url: string) {
  uni.switchTab({ url })
}

function selectPoint(point: RoutePoint) {
  uni.navigateTo({ url: `/pages/navigation/indoor-select?role=${point.role}&index=${point.index ?? 0}` })
}

function addPoint() {
  const count = points.value.filter((point) => point.role === 'waypoint').length
  if (count >= MAX_WAYPOINTS) {
    uni.showToast({ title: '最多添加 5 个途经点', icon: 'none' })
    return
  }
  points.value.splice(points.value.length - 1, 0, {
    name: '选择途经点',
    closable: true,
    role: 'waypoint',
    index: count,
  })
  syncWaypointIndexes()
  selectPoint(points.value[points.value.length - 2])
}

function removePoint(index: number) {
  if (points.value[index]?.role !== 'waypoint') return
  points.value.splice(index, 1)
  syncWaypointIndexes()
  debouncedCalculateRoute()
}

function syncWaypointIndexes() {
  let waypointIndex = 0
  points.value.forEach((point) => {
    if (point.role === 'waypoint') {
      point.index = waypointIndex
      point.closable = true
      waypointIndex += 1
    } else {
      point.index = undefined
      point.closable = false
    }
  })
}

function switchStrategy(strategy: StrategyType) {
  if (strategyType.value === strategy) return
  strategyType.value = strategy
  debouncedCalculateRoute()
}

function resetRouteResult() {
  routeResult.value = null
  rerenderIndoorMap()
}

function getSelectedRouteRequest() {
  const origin = points.value.find((point) => point.role === 'origin')
  const destination = points.value.find((point) => point.role === 'destination')
  if (!origin?.id || !destination?.id) return null
  return {
    buildingId: buildingId.value,
    origin: origin.id,
    destination: destination.id,
    waypoints: points.value.filter((point) => point.role === 'waypoint' && point.id).map((point) => point.id!),
    strategy: strategyType.value,
  }
}

function handleIndoorSpotSelected(data: { id: number; name: string; role: string; index: number }) {
  let targetIndex = -1
  if (data.role === 'origin') targetIndex = points.value.findIndex((point) => point.role === 'origin')
  if (data.role === 'destination') targetIndex = points.value.findIndex((point) => point.role === 'destination')
  if (data.role === 'waypoint') targetIndex = points.value.findIndex((point) => point.role === 'waypoint' && point.index === data.index)
  if (targetIndex < 0) return
  points.value[targetIndex] = { ...points.value[targetIndex], id: data.id, name: data.name }
  const selectedNode = indexes.value?.nodeMap.get(data.id)
  if (selectedNode) currentFloor.value = selectedNode.floor
  debouncedCalculateRoute()
}

function debouncedCalculateRoute() {
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(calculateRoute, 300)
}

async function calculateRoute() {
  const request = getSelectedRouteRequest()
  if (!request) {
    resetRouteResult()
    return
  }
  const validation = validateIndoorRouteRequest(request)
  if (!validation.valid) {
    uni.showToast({ title: validation.error, icon: 'none' })
    resetRouteResult()
    return
  }
  try {
    uni.showLoading({ title: '计算室内路线中...' })
    routeResult.value = await requestIndoorRoute(request)
    uni.hideLoading()
    rerenderIndoorMap()
  } catch (error) {
    uni.hideLoading()
    uni.showToast({ title: error instanceof Error ? error.message : '室内路线计算失败', icon: 'none' })
    resetRouteResult()
  }
}

async function loadIndoorData() {
  try {
    const buildings = await requestIndoorBuildings()
    const building = buildings[0]
    if (!building) {
      uni.showToast({ title: '暂无室内地图', icon: 'none' })
      return
    }
    buildingId.value = building.id
    buildingName.value = building.name
    indoorMap.value = await requestIndoorMap(building.id)
    currentFloor.value = indoorMap.value.floors[0] || ''
    uni.setStorageSync('currentIndoorMap', indoorMap.value)
    rerenderIndoorMap()
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '室内地图加载失败', icon: 'none' })
  }
}

function setFloor(floor: string) {
  currentFloor.value = floor
  rerenderIndoorMap()
}

// #ifdef H5 || APP-PLUS
let leafletMap: L.Map | null = null
let indoorLayer: L.FeatureGroup | null = null

function initLeafletMap() {
  if (leafletMap) return
  leafletMap = L.map('indoor-leaflet-map', { zoomControl: false, attributionControl: false })
  leafletMap.setView([39.924, 116.519], 18)
}

function rerenderIndoorMap() {
  nextTick(() => {
    if (!leafletMap || !indoorMap.value || !currentFloor.value) return
    if (indoorLayer) {
      leafletMap.removeLayer(indoorLayer)
      indoorLayer = null
    }
    indoorLayer = renderIndoorFloor(L, leafletMap, indoorMap.value, currentFloor.value, routeResult.value)
    const bounds = indoorLayer.getBounds()
    if (bounds.isValid()) leafletMap.fitBounds(bounds, { padding: [28, 28], maxZoom: 20 })
  })
}
// #endif

// #ifndef H5 || APP-PLUS
function rerenderIndoorMap() {}
// #endif

onMounted(() => {
  // #ifdef H5 || APP-PLUS
  initLeafletMap()
  // #endif
  uni.$on('indoorSpotSelected', handleIndoorSpotSelected)
  loadIndoorData()
})

onBeforeUnmount(() => {
  if (debounceTimer) clearTimeout(debounceTimer)
  uni.$off('indoorSpotSelected', handleIndoorSpotSelected)
  // #ifdef H5 || APP-PLUS
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
  }
  indoorLayer = null
  // #endif
})

onShow(() => {
  const pending = uni.getStorageSync('pendingIndoorSpotSelection')
  if (pending) {
    uni.removeStorageSync('pendingIndoorSpotSelection')
    handleIndoorSpotSelected(pending)
  }
})

onBackPress(() => {
  uni.switchTab({ url: '/pages/navigation/outdoor' })
  return true
})
```

- [ ] **Step 2: Replace indoor template with real components**

In `frontend/src/pages/navigation/indoor.vue`, replace the template with:

```vue
<template>
  <view class="page">
    <view class="map-area">
      <!-- #ifdef H5 || APP-PLUS -->
      <view id="indoor-leaflet-map" class="leaflet-map"></view>
      <!-- #endif -->
      <!-- #ifndef H5 || APP-PLUS -->
      <view class="map-texture"></view>
      <!-- #endif -->

      <NavigationSceneSwitch
        active="indoor"
        @change-scene="goOutdoor"
        @profile-click="uni.navigateTo({ url: '/pages/profile/index' })"
      />

      <view v-if="floors.length" class="floor-nav">
        <view
          v-for="floor in floors"
          :key="floor"
          class="floor-item"
          :class="{ active: floor === currentFloor }"
          @click="setFloor(floor)"
        >
          <text class="floor-text">{{ floor }}</text>
        </view>
      </view>
    </view>

    <view class="content-area">
      <scroll-view scroll-y show-scrollbar="false" class="content-scroll">
        <view class="content-scroll-inner">
          <OutdoorPlannerPanel
            :points="points"
            :selected-spot-name="buildingName"
            :strategy="strategyType"
            @select-spot="loadIndoorData"
            @add-point="addPoint"
            @remove-point="removePoint"
            @select-point="selectPoint"
            @swap-route="calculateRoute"
            @change-strategy="switchStrategy"
          />

          <OutdoorRouteSummary
            :distance="formatDistance(routeResult?.totalDistance)"
            :duration="formatTime(routeResult?.totalDuration)"
          />

          <OutdoorPathList :items="pathList" />
        </view>
      </scroll-view>
    </view>

    <NavigationBottomDock
      active-key="navigation"
      :tabs="navigationTabs"
      @tab-click="goTab"
    />
  </view>
</template>
```

- [ ] **Step 3: Replace indoor styles with floor-aware layout**

Keep reusable visual styling from the existing page, but ensure these selectors exist:

```css
.page {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: linear-gradient(180deg, #dfe9f7 0%, #ecf2fb 44%, #f5f8fd 100%);
}

.map-area {
  position: relative;
  height: 58vh;
  min-height: 520rpx;
  overflow: hidden;
  background: #e6ece8;
}

.leaflet-map,
.map-texture {
  position: absolute;
  inset: 0;
}

.map-texture {
  background:
    linear-gradient(26deg, rgba(236, 185, 88, 0.52) 2rpx, transparent 2rpx) 0 0 / 180rpx 96rpx,
    linear-gradient(90deg, rgba(224, 169, 74, 0.46) 2rpx, transparent 2rpx) 0 0 / 120rpx 132rpx,
    linear-gradient(0deg, rgba(88, 154, 106, 0.22) 2rpx, transparent 2rpx) 0 0 / 148rpx 148rpx,
    #dfe7dc;
}

.floor-nav {
  position: absolute;
  top: 50%;
  right: 28rpx;
  transform: translateY(-50%);
  width: 78rpx;
  padding: 8rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 12rpx 28rpx rgba(15, 23, 42, 0.16);
  z-index: 20;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.floor-item {
  height: 54rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.floor-item.active {
  background: #dbeafe;
}

.floor-text {
  font-size: 24rpx;
  color: #64748b;
  font-weight: 700;
}

.floor-item.active .floor-text {
  color: #2563eb;
}

.content-area {
  position: absolute;
  left: 0;
  right: 0;
  bottom: calc(150rpx + env(safe-area-inset-bottom));
  height: 44vh;
  min-height: 420rpx;
  z-index: 30;
  padding: 0 28rpx;
  box-sizing: border-box;
}

.content-scroll {
  height: 100%;
}

.content-scroll-inner {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  padding-bottom: 24rpx;
}
```

- [ ] **Step 4: Run frontend build**

Run:

```bash
cd frontend
npm run build:h5
```

Expected: PASS.

- [ ] **Step 5: Commit indoor page integration**

Run:

```bash
git add frontend/src/pages/navigation/indoor.vue
git commit -m "feat: wire indoor navigation page"
```

### Task 7: End-to-End Verification

**Files:**
- Verify only unless failures require focused fixes in files touched by earlier tasks.

- [ ] **Step 1: Run backend test suite**

Run:

```bash
python -m pytest Backend/test -q
```

Expected: PASS all backend tests.

- [ ] **Step 2: Run frontend helper tests**

Run:

```bash
node frontend/tests/route-render.test.mjs
node frontend/tests/navigation-destination.test.mjs
node frontend/tests/indoor-render.test.mjs
```

Expected: PASS all three Node test files.

- [ ] **Step 3: Run H5 build**

Run:

```bash
cd frontend
npm run build:h5
```

Expected: build completes successfully.

- [ ] **Step 4: Start H5 dev server for manual verification**

Run:

```bash
cd frontend
npm run dev:h5
```

Expected: dev server prints a local URL. Open the URL, navigate to indoor navigation, confirm the default indoor map appears, floor buttons switch visible points/edges, selecting DIOR to 3L电梯 computes a cross-floor route, and the route list includes an elevator step.

- [ ] **Step 5: Commit verification fixes if any**

If verification required fixes, run:

```bash
git add Backend frontend
git commit -m "fix: stabilize indoor navigation verification"
```

If verification required no fixes, do not create an empty commit.

## Self-Review Checklist

- Spec coverage: backend data loading, multi-building contract, route API, Dijkstra, waypoint optimization, Leaflet rendering, floor switching, indoor selector, error handling, backend tests, frontend helper tests, and H5 verification are covered.
- Placeholder scan: this plan contains no red-flag placeholders, no unfinished implementation markers, and no step that asks the worker to invent a missing design.
- Type consistency: route request uses `buildingId`, node coordinates use `lat` and `lon`, route segments use `nodeIds`, and indoor selection events use `{ id, name, role, index }` throughout.
