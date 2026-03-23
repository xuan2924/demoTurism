"""
美食推荐API
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.auth import get_current_user
from models.database import get_db
from models.tables import Food, ScenicArea
from schemas.dto import APIResponse, FoodCreate, FoodUpdate
from services import food as food_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/food", tags=["food"])


@router.get("/", response_model=APIResponse)
async def get_foods(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    scenic_id: Optional[int] = Query(None),
    cuisine: Optional[str] = Query(None),
    price_range: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    skip = (page - 1) * page_size
    result = food_service.search_foods(
        db,
        keyword="",
        cuisine_filter=cuisine,
        price_range_filter=price_range,
        skip=skip,
        limit=page_size,
    )
    if scenic_id is not None:
        result = [item for item in result if item["scenic_id"] == scenic_id]
    return APIResponse(
        data={"items": result, "total": len(result), "page": page, "page_size": page_size}
    )


@router.get("/recommend", response_model=APIResponse)
async def get_recommended_foods(
    scenic_ids: str = Query(..., description="景区ID列表，逗号分隔"),
    k: int = Query(10, ge=1, le=50),
    cuisine_filter: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    scenic_id_list = [int(x.strip()) for x in scenic_ids.split(",") if x.strip()]
    result = food_service.get_recommended_foods(
        db, scenic_ids=scenic_id_list, k=k, cuisine_filter=cuisine_filter
    )
    return APIResponse(code=200, msg="获取推荐成功", data=result)


@router.get("/trending", response_model=APIResponse)
async def get_trending_foods(
    limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)
):
    return APIResponse(code=200, msg="获取热门美食成功", data=food_service.get_trending_foods(db, limit))


@router.get("/search", response_model=APIResponse)
async def search_foods(
    keyword: str = Query(...),
    cuisine_filter: Optional[str] = Query(None),
    price_range_filter: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    result = food_service.search_foods(
        db, keyword, cuisine_filter, price_range_filter, skip, limit
    )
    return APIResponse(code=200, msg="搜索成功", data=result)


@router.get("/scenic/{scenic_id}", response_model=APIResponse)
@router.get("/place/{scenic_id}", response_model=APIResponse)
async def get_food_at_place(
    scenic_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    result = food_service.get_food_at_place(db, scenic_id, skip, limit)
    return APIResponse(code=200, msg="获取景区美食成功", data=result)


@router.post("/{food_id}/rate", response_model=APIResponse)
@router.post("/{food_id}/rating", response_model=APIResponse)
async def rate_food(
    food_id: int,
    rating: float = Query(..., ge=0, le=5),
    db: Session = Depends(get_db),
):
    result = food_service.rate_food(db, food_id, rating)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="美食不存在")
    return APIResponse(code=200, msg="评分成功", data=result)


@router.get("/categories", response_model=APIResponse)
@router.get("/cuisines", response_model=APIResponse)
async def get_cuisines(db: Session = Depends(get_db)):
    return APIResponse(code=200, msg="获取菜系成功", data=food_service.get_cuisine_types(db))


@router.get("/prices", response_model=APIResponse)
async def get_price_ranges(db: Session = Depends(get_db)):
    return APIResponse(code=200, msg="获取价格范围成功", data=food_service.get_price_ranges(db))


@router.get("/{food_id}", response_model=APIResponse)
async def get_food_detail(food_id: int, db: Session = Depends(get_db)):
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="美食不存在")
    scenic = db.query(ScenicArea).filter(ScenicArea.id == food.scenic_id).first()
    return APIResponse(
        data={
            "id": food.id,
            "name": food.name,
            "scenic_id": food.scenic_id,
            "cuisine": food.cuisine,
            "price_range": food.price_range,
            "rating": food.rating,
            "rating_count": food.rating_count,
            "description": food.description,
            "image_url": food.image_url,
            "tags": food.tags,
            "scenic": {"id": scenic.id, "name": scenic.name} if scenic else None,
        }
    )


@router.post("/", response_model=APIResponse)
async def create_food(
    food_data: FoodCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    scenic = db.query(ScenicArea).filter(ScenicArea.id == food_data.scenic_id).first()
    if not scenic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="关联景区不存在")
    food = Food(**food_data.dict())
    db.add(food)
    db.commit()
    db.refresh(food)
    return APIResponse(data={"id": food.id, "name": food.name, "scenic_id": food.scenic_id})


@router.put("/{food_id}", response_model=APIResponse)
async def update_food(
    food_id: int,
    food_update: FoodUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="美食不存在")

    update_data = food_update.dict(exclude_unset=True)
    if "scenic_id" in update_data:
        scenic = db.query(ScenicArea).filter(ScenicArea.id == update_data["scenic_id"]).first()
        if not scenic:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="关联景区不存在")

    for field, value in update_data.items():
        setattr(food, field, value)
    db.commit()
    db.refresh(food)
    return APIResponse(data={"id": food.id, "name": food.name, "scenic_id": food.scenic_id})


@router.delete("/{food_id}", response_model=APIResponse)
async def delete_food(
    food_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="美食不存在")
    db.delete(food)
    db.commit()
    return APIResponse(data={"message": "美食删除成功"})
