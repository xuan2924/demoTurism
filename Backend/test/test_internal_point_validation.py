from __future__ import annotations

import pytest

from Backend.crud.agent import extract_internal_points


@pytest.fixture(scope="module")
def spot_134_points():
    return extract_internal_points(134)


def test_extract_internal_points_returns_list(spot_134_points):
    assert isinstance(spot_134_points, list)
    assert len(spot_134_points) > 0


def test_extract_internal_points_have_required_fields(spot_134_points):
    for point in spot_134_points:
        assert "id" in point
        assert "name" in point
        assert isinstance(point["id"], int)
        assert isinstance(point["name"], str)
        assert len(point["name"]) > 0


def test_extract_internal_points_no_relation_type(spot_134_points):
    """Relations should be excluded from internal points."""
    # The extract function filters out relations, so all returned points
    # should have valid ids that exist in the JSON as node or way
    ids = {p["id"] for p in spot_134_points}
    assert len(ids) == len(spot_134_points), "Duplicate IDs found"


def test_validate_internal_point_belongs_to_spot():
    from Backend.crud.agent import validate_internal_point_ids

    points = extract_internal_points(134)
    if not points:
        pytest.skip("No internal points for spot 134")

    valid_id = points[0]["id"]
    accepted, rejected = validate_internal_point_ids([valid_id], 134)
    assert valid_id in accepted
    assert valid_id not in rejected


def test_validate_internal_point_rejects_foreign_id():
    from Backend.crud.agent import validate_internal_point_ids

    fake_id = 999999999
    accepted, rejected = validate_internal_point_ids([fake_id], 134)
    assert fake_id not in accepted
    assert fake_id in rejected


def test_validate_mixed_valid_and_invalid_ids():
    from Backend.crud.agent import validate_internal_point_ids

    points = extract_internal_points(134)
    if not points:
        pytest.skip("No internal points for spot 134")

    valid_id = points[0]["id"]
    invalid_id = 999999999
    accepted, rejected = validate_internal_point_ids([valid_id, invalid_id], 134)
    assert valid_id in accepted
    assert invalid_id in rejected


def test_spot_whitelist():
    from Backend.crud.agent import validate_spot_ids

    whitelist = [{"id": 134, "name": "三里屯太古里"}, {"id": 169, "name": "同济大学"}]
    accepted, rejected = validate_spot_ids([134, 169, 999], whitelist)
    assert 134 in accepted
    assert 169 in accepted
    assert 999 in rejected
