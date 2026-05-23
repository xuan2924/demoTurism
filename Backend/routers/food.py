from __future__ import annotations

from functools import lru_cache
from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from Backend.algorithm.food_recommend import (
    FoodCatalog,
    get_food_recommendations,
    load_food_catalog,
    search_foods,
)
from Backend.utils.response import success_response

router = APIRouter()

SortBy = Literal["popularity", "rating", "distance"]


@lru_cache(maxsize=1)
def get_catalog() -> FoodCatalog:
    return load_food_catalog()


def _validate_top_k(top_k: int) -> None:
    if top_k < 1 or top_k > 50:
        raise HTTPException(status_code=400, detail="topK 超出范围")


@router.get("/recommend")
async def recommend_foods(
    spotName: str | None = Query(None, description="景点或学校名称"),
    cuisine: str | None = Query("all", description="菜系，all 表示全部"),
    sortBy: SortBy = Query("popularity", description="popularity/rating/distance"),
    topK: int = Query(10, description="返回前 K 个美食"),
):
    _validate_top_k(topK)
    catalog = get_catalog()
    items = get_food_recommendations(
        catalog,
        spot_name=spotName,
        cuisine=cuisine,
        sort_by=sortBy,
        top_k=topK,
    )
    return success_response(
        data={
            "spotName": spotName,
            "cuisine": cuisine or "all",
            "sortBy": sortBy,
            "topK": topK,
            "total": len(items),
            "items": items,
            "algorithm": "top-k-min-heap",
        }
    )


@router.get("/search")
async def search_food(
    keyword: str = Query(..., min_length=1, description="美食名称、菜系、饭店或窗口关键词"),
    spotName: str | None = Query(None, description="景点或学校名称"),
    cuisine: str | None = Query("all", description="菜系，all 表示全部"),
    sortBy: SortBy = Query("popularity", description="popularity/rating/distance"),
    topK: int = Query(10, description="返回前 K 个美食"),
):
    _validate_top_k(topK)
    catalog = get_catalog()
    items = search_foods(
        catalog,
        keyword=keyword,
        spot_name=spotName,
        cuisine=cuisine,
        sort_by=sortBy,
        top_k=topK,
    )
    return success_response(
        data={
            "keyword": keyword,
            "spotName": spotName,
            "cuisine": cuisine or "all",
            "sortBy": sortBy,
            "topK": topK,
            "total": len(items),
            "items": items,
            "algorithm": "ngram-inverted-index + top-k-min-heap",
        }
    )


@router.get("/cuisines")
async def get_cuisines(spotName: str | None = Query(None, description="景点或学校名称")):
    catalog = get_catalog()
    return success_response(data={"spotName": spotName, "items": catalog.cuisines_for_spot(spotName)})
