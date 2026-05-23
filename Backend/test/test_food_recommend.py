from __future__ import annotations

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from httpx import ASGITransport, AsyncClient

from Backend.algorithm.food_recommend import FoodCatalog, get_food_recommendations, search_foods
from Backend.main import app


def _sample_foods() -> list[dict]:
    return [
        {
            "id": "a",
            "name": "麻辣香锅",
            "spotName": "北京邮电大学",
            "cuisine": "川湘菜",
            "restaurant": "学二食堂",
            "window": "川味窗口",
            "popularity": 3200,
            "rating": 4.7,
            "ratingCount": 820,
            "distanceMeters": 260,
            "description": "麻辣鲜香，适合结伴分餐。",
            "avgPrice": 25,
            "keywords": ["麻辣", "下饭"],
        },
        {
            "id": "b",
            "name": "小笼包",
            "spotName": "北京邮电大学",
            "cuisine": "江浙菜",
            "restaurant": "风味食堂",
            "window": "包点窗口",
            "popularity": 3150,
            "rating": 4.8,
            "ratingCount": 760,
            "distanceMeters": 420,
            "description": "汤汁饱满，早餐和午间都适合。",
            "avgPrice": 16,
            "keywords": ["早餐", "包点"],
        },
        {
            "id": "c",
            "name": "意式咖啡",
            "spotName": "北京邮电大学",
            "cuisine": "饮品甜点",
            "restaurant": "校园咖啡",
            "window": "咖啡吧",
            "popularity": 1780,
            "rating": 4.5,
            "ratingCount": 300,
            "distanceMeters": 120,
            "description": "现磨咖啡，适合游览间隙休息。",
            "avgPrice": 15,
            "keywords": ["咖啡", "提神"],
        },
    ]


def test_recommendations_use_top_k_with_cuisine_and_distance_sort():
    catalog = FoodCatalog(_sample_foods())

    result = get_food_recommendations(
        catalog,
        spot_name="北京邮电大学",
        cuisine="all",
        sort_by="distance",
        top_k=2,
    )

    assert [item["id"] for item in result] == ["c", "a"]
    assert len(result) == 2


def test_search_foods_matches_name_cuisine_restaurant_and_window():
    catalog = FoodCatalog(_sample_foods())

    by_window = search_foods(catalog, keyword="川味", spot_name="北京邮电大学", top_k=10)
    by_cuisine = search_foods(catalog, keyword="江浙", spot_name="北京邮电大学", top_k=10)
    by_restaurant = search_foods(catalog, keyword="校园咖啡", spot_name="北京邮电大学", top_k=10)

    assert [item["id"] for item in by_window] == ["a"]
    assert [item["id"] for item in by_cuisine] == ["b"]
    assert [item["id"] for item in by_restaurant] == ["c"]


@pytest.mark.asyncio
async def test_food_recommend_api_returns_enveloped_items():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(
            "/api/food/recommend",
            params={"spotName": "北京邮电大学", "sortBy": "popularity", "topK": 3},
        )

    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    assert isinstance(body["data"]["items"], list)
    assert body["data"]["topK"] == 3
