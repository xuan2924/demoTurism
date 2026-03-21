from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Optional
from models.database import get_db
from models.tables import Food, Place
from schemas.dto import (
    FoodResponse, FoodCreate, FoodUpdate, APIResponse,
    PaginatedResponse
)
from algorithms.heap import top_k_recommend

router = APIRouter(prefix="/food", tags=["food"])


def get_current_user_placeholder():
    """临时占位符，后续可以替换为真实的用户认证"""
    return None


@router.get("/", response_model=APIResponse)
async def get_foods(
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        place_id: Optional[int] = Query(None),
        cuisine: Optional[str] = Query(None),
        price_range: Optional[str] = Query(None, pattern="^[$]{1,4}$"),
        db: Session = Depends(get_db)
):
    """获取美食列表（分页）"""
    query = db.query(Food).join(Place)

    # 过滤条件
    if place_id:
        query = query.filter(Food.place_id == place_id)
    if cuisine:
        query = query.filter(Food.cuisine == cuisine)
    if price_range:
        query = query.filter(Food.price_range == price_range)

    # 按评分倒序
    query = query.order_by(desc(Food.rating))

    # 计算总数
    total = query.count()

    # 分页
    offset = (page - 1) * page_size
    foods = query.offset(offset).limit(page_size).all()

    food_responses = [FoodResponse.from_orm(food) for food in foods]

    paginated_response = PaginatedResponse(
        items=food_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )

    return APIResponse(data=paginated_response.dict())


@router.get("/{food_id}", response_model=APIResponse)
async def get_food_detail(food_id: int, db: Session = Depends(get_db)):
    """获取美食详情"""
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="美食不存在"
        )

    food_response = FoodResponse.from_orm(food)
    return APIResponse(data=food_response.dict())


@router.get("/recommend", response_model=APIResponse)
async def recommend_foods(
        place_id: Optional[int] = Query(None),
        sort_by: str = Query("rating", pattern="^(rating|price|distance)$"),
        cuisine: Optional[str] = Query(None),
        k: int = Query(10, ge=1, le=50),
        db: Session = Depends(get_db)
):
    """获取美食推荐"""
    query = db.query(Food).join(Place)

    # 过滤条件
    if place_id:
        query = query.filter(Food.place_id == place_id)
    if cuisine:
        query = query.filter(Food.cuisine == cuisine)

    foods = query.all()

    # 定义评分函数
    def score_fn(food):
        if sort_by == "rating":
            return food.rating * food.rating_count  # 加权评分
        elif sort_by == "price":
            # 价格越低分数越高（$=4分, $$=3分, $$$=2分, $$$$=1分）
            price_scores = {"$": 4, "$$": 3, "$$$": 2, "$$$$": 1}
            return price_scores.get(food.price_range, 0)
        elif sort_by == "distance" and place_id:
            # 这里简化处理，实际应该使用地理位置计算距离
            return food.rating  # 暂时用评分代替
        return food.rating

    # 使用Top-K算法推荐
    recommended_foods = top_k_recommend(foods, k, score_fn)
    food_responses = [FoodResponse.from_orm(food) for food in recommended_foods]

    return APIResponse(data=food_responses)


@router.get("/place/{place_id}", response_model=APIResponse)
async def get_foods_by_place(
        place_id: int,
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        sort_by: str = Query("rating", pattern="^(rating|price)$"),
        db: Session = Depends(get_db)
):
    """获取指定景点的美食"""
    # 验证景点是否存在
    place = db.query(Place).filter(Place.id == place_id).first()
    if not place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="景点不存在"
        )

    query = db.query(Food).filter(Food.place_id == place_id)

    # 排序
    if sort_by == "rating":
        query = query.order_by(desc(Food.rating))
    elif sort_by == "price":
        # 按价格排序（从便宜到贵）
        price_order = func.case(
            (Food.price_range == "$", 1),
            (Food.price_range == "$$", 2),
            (Food.price_range == "$$$", 3),
            (Food.price_range == "$$$$", 4),
            else_=5
        )
        query = query.order_by(price_order)

    # 计算总数
    total = query.count()

    # 分页
    offset = (page - 1) * page_size
    foods = query.offset(offset).limit(page_size).all()

    food_responses = [FoodResponse.from_orm(food) for food in foods]

    paginated_response = PaginatedResponse(
        items=food_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )

    return APIResponse(data=paginated_response.dict())


@router.get("/cuisines", response_model=APIResponse)
async def get_cuisines(db: Session = Depends(get_db)):
    """获取美食分类列表"""
    cuisines = db.query(Food.cuisine).distinct().all()
    cuisine_list = [cuisine[0] for cuisine in cuisines]

    return APIResponse(data=cuisine_list)


@router.get("/popular", response_model=APIResponse)
async def get_popular_foods(
        limit: int = Query(10, ge=1, le=50),
        db: Session = Depends(get_db)
):
    """获取热门美食"""
    foods = db.query(Food).order_by(desc(Food.rating * Food.rating_count)).limit(limit).all()
    food_responses = [FoodResponse.from_orm(food) for food in foods]

    return APIResponse(data=food_responses)


@router.get("/search", response_model=APIResponse)
async def search_foods(
        q: str = Query(..., min_length=1),
        sort_by: str = Query("relevance", pattern="^(relevance|rating|price)$"),
        page: int = Query(1, ge=1),
        page_size: int = Query(20, ge=1, le=100),
        db: Session = Depends(get_db)
):
    """搜索美食"""
    # 构建搜索条件
    search_condition = (
            Food.name.contains(q) |
            Food.cuisine.contains(q) |
            Food.description.contains(q)
    )

    query = db.query(Food).filter(search_condition)

    # 排序
    if sort_by == "rating":
        query = query.order_by(desc(Food.rating))
    elif sort_by == "price":
        # 按价格排序（从便宜到贵）
        price_order = func.case(
            (Food.price_range == "$", 1),
            (Food.price_range == "$$", 2),
            (Food.price_range == "$$$", 3),
            (Food.price_range == "$$$$", 4),
            else_=5
        )
        query = query.order_by(price_order)
    else:  # relevance
        query = query.order_by(Food.name)

    # 计算总数
    total = query.count()

    # 分页
    offset = (page - 1) * page_size
    foods = query.offset(offset).limit(page_size).all()

    food_responses = [FoodResponse.from_orm(food) for food in foods]

    paginated_response = PaginatedResponse(
        items=food_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )

    return APIResponse(data=paginated_response.dict())


@router.post("/{food_id}/rating", response_model=APIResponse)
async def rate_food(
        food_id: int,
        rating: float = Query(..., ge=0, le=5),
        db: Session = Depends(get_db)
):
    """美食评分"""
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="美食不存在"
        )

    # 更新加权评分
    total_score = food.rating * food.rating_count + rating
    food.rating_count += 1
    food.rating = total_score / food.rating_count

    db.commit()

    return APIResponse(data={
        "rating": food.rating,
        "rating_count": food.rating_count
    })


# 管理员接口（需要权限验证）
@router.post("/", response_model=APIResponse)
async def create_food(
        food_data: FoodCreate,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user_placeholder)
):
    """创建美食（管理员）"""
    # 验证景点是否存在
    place = db.query(Place).filter(Place.id == food_data.place_id).first()
    if not place:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="关联景点不存在"
        )

    food = Food(**food_data.dict())
    db.add(food)
    db.commit()
    db.refresh(food)

    food_response = FoodResponse.from_orm(food)
    return APIResponse(data=food_response.dict())


@router.put("/{food_id}", response_model=APIResponse)
async def update_food(
        food_id: int,
        food_update: FoodUpdate,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user_placeholder)
):
    """更新美食信息（管理员）"""
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="美食不存在"
        )

    update_data = food_update.dict(exclude_unset=True)

    # 验证景点是否存在
    if "place_id" in update_data:
        place = db.query(Place).filter(Place.id == update_data["place_id"]).first()
        if not place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="关联景点不存在"
            )

    for field, value in update_data.items():
        setattr(food, field, value)

    db.commit()
    db.refresh(food)

    food_response = FoodResponse.from_orm(food)
    return APIResponse(data=food_response.dict())


@router.delete("/{food_id}", response_model=APIResponse)
async def delete_food(
        food_id: int,
        db: Session = Depends(get_db),
        current_user=Depends(get_current_user_placeholder)
):
    """删除美食（管理员）"""
    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="美食不存在"
        )

    db.delete(food)
    db.commit()

    return APIResponse(data={"message": "美食删除成功"})
