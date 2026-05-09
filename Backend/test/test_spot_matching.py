from __future__ import annotations

import asyncio
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from Backend.crud import navigation as navigation_crud


class _FakeResult:
    def __init__(self, rows):
        self._rows = rows

    def all(self):
        return self._rows


class _FakeDb:
    def __init__(self, rows):
        self._rows = rows

    async def execute(self, _stmt):
        return _FakeResult(self._rows)


@pytest.fixture(autouse=True)
def reset_spot_location_caches():
    navigation_crud._spot_centers_cache = None
    navigation_crud._spot_location_profiles_cache = None
    yield
    navigation_crud._spot_centers_cache = None
    navigation_crud._spot_location_profiles_cache = None


def test_nearest_spot_matches_when_point_is_inside_spot_bounds():
    rows = [SimpleNamespace(id=1, name="Large Campus")]
    db = _FakeDb(rows)
    raw_json = {
        "elements": [
            {"type": "node", "id": 1, "lat": 40.0000, "lon": 116.0300},
            {"type": "node", "id": 2, "lat": 40.0000, "lon": 116.0000},
            {"type": "node", "id": 3, "lat": 40.0020, "lon": 116.0000},
            {"type": "node", "id": 4, "lat": 40.0020, "lon": 116.0300},
        ]
    }

    with patch("Backend.crud.navigation.load_navigation_json_by_id", return_value=raw_json):
        matched = asyncio.run(navigation_crud.get_nearest_spot(40.0010, 116.0005, db))

    assert matched == "Large Campus"


def test_nearest_spot_returns_none_when_outside_all_supported_areas():
    rows = [SimpleNamespace(id=1, name="Compact Spot")]
    db = _FakeDb(rows)
    raw_json = {
        "elements": [
            {"type": "node", "id": 1, "lat": 40.0000, "lon": 116.0000},
            {"type": "node", "id": 2, "lat": 40.0000, "lon": 116.0010},
            {"type": "node", "id": 3, "lat": 40.0010, "lon": 116.0010},
            {"type": "node", "id": 4, "lat": 40.0010, "lon": 116.0000},
        ]
    }

    with patch("Backend.crud.navigation.load_navigation_json_by_id", return_value=raw_json):
        matched = asyncio.run(navigation_crud.get_nearest_spot(40.0300, 116.0300, db))

    assert matched is None
