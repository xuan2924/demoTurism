"""
日记API - 包含全文搜索、压缩存储、评分等功能
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from api.auth import get_current_user
from models.database import get_db
from models.tables import Diary, ScenicArea, User
from schemas.dto import APIResponse, DiaryCreate, DiaryUpdate
from services import diary as diary_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/diary", tags=["diary"])


def initialize_search_index(db: Session):
    diary_service.initialize_search_index(db)


@router.post("/", response_model=APIResponse)
async def create_diary(
    diary_data: DiaryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录")
    if diary_data.scenic_id:
        scenic = db.query(ScenicArea).filter(ScenicArea.id == diary_data.scenic_id).first()
        if not scenic:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="景区不存在")
    result = diary_service.create_diary(
        db,
        user_id=current_user.id,
        title=diary_data.title,
        content=diary_data.content,
        scenic_id=diary_data.scenic_id,
        media_urls=diary_data.media_urls,
    )
    return APIResponse(code=201, msg="日记创建成功", data=result)

@router.get("/{diary_id}", response_model=APIResponse)
async def get_diary_detail(diary_id: int, db: Session = Depends(get_db)):
    result = diary_service.get_diary(db, diary_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="日记不存在")
    return APIResponse(code=200, msg="获取日记成功", data=result)

@router.put("/{diary_id}", response_model=APIResponse)
async def update_diary(
    diary_id: int,
    diary_data: DiaryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录")
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="日记不存在")
    if diary.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权修改他人日记")
    if diary_data.scenic_id:
        scenic = db.query(ScenicArea).filter(ScenicArea.id == diary_data.scenic_id).first()
        if not scenic:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="景区不存在")
    result = diary_service.update_diary(
        db,
        diary_id,
        title=diary_data.title,
        content=diary_data.content,
        scenic_id=diary_data.scenic_id,
        media_urls=diary_data.media_urls,
    )
    return APIResponse(code=200, msg="日记更新成功", data=result)

@router.delete("/{diary_id}", response_model=APIResponse)
async def delete_diary(
    diary_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not current_user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="未登录")
    diary = db.query(Diary).filter(Diary.id == diary_id).first()
    if not diary:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="日记不存在")
    if diary.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="无权删除他人日记")
    return APIResponse(code=200, msg="日记删除成功", data={"success": diary_service.delete_diary(db, diary_id)})

@router.get("/search/content", response_model=APIResponse)
@router.get("/search", response_model=APIResponse)
async def search_diaries(
    query: str = Query(..., description="搜索关键词"),
    use_heat: bool = Query(False, description="是否按热度排序"),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return APIResponse(code=200, msg="搜索成功", data=diary_service.search_diaries(db, query, use_heat=use_heat, top_k=limit))

@router.get("/trending", response_model=APIResponse)
async def get_trending_diaries(
    limit: int = Query(10, ge=1, le=50), db: Session = Depends(get_db)
):
    return APIResponse(code=200, msg="获取热门日记成功", data=diary_service.get_trending_diaries(db, limit))

@router.get("/user/{user_id}", response_model=APIResponse)
async def get_user_diaries(
    user_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return APIResponse(code=200, msg="获取日记列表成功", data=diary_service.get_user_diaries(db, user_id, skip, limit))

@router.get("/scenic/{scenic_id}", response_model=APIResponse)
@router.get("/place/{scenic_id}", response_model=APIResponse)
async def get_place_diaries(
    scenic_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return APIResponse(code=200, msg="获取景区日记成功", data=diary_service.get_place_diaries(db, scenic_id, skip, limit))

@router.post("/{diary_id}/rate", response_model=APIResponse)
@router.put("/{diary_id}/rating", response_model=APIResponse)
async def rate_diary(
    diary_id: int,
    rating: float = Query(..., ge=0, le=5),
    db: Session = Depends(get_db),
):
    result = diary_service.rate_diary(db, diary_id, rating)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="日记不存在")
    return APIResponse(code=200, msg="评分成功", data=result)


@router.get("/", response_model=APIResponse)
async def get_diaries(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    scenic_id: Optional[int] = Query(None),
    user_id: Optional[int] = Query(None),
    sort: str = Query("latest", pattern="^(latest|oldest|popular)$"),
    db: Session = Depends(get_db),
):
    query = db.query(Diary)
    if scenic_id:
        query = query.filter(Diary.scenic_id == scenic_id)
    if user_id:
        query = query.filter(Diary.user_id == user_id)
    if sort == "latest":
        query = query.order_by(Diary.created_at.desc())
    elif sort == "oldest":
        query = query.order_by(Diary.created_at.asc())
    else:
        query = query.order_by(Diary.views.desc())

    total = query.count()
    offset = (page - 1) * page_size
    diaries = query.offset(offset).limit(page_size).all()
    items = [
        {
            "id": diary.id,
            "user_id": diary.user_id,
            "scenic_id": diary.scenic_id,
            "title": diary.title,
            "views": diary.views,
            "rating": diary.rating,
            "created_at": diary.created_at.isoformat(),
        }
        for diary in diaries
    ]
    return APIResponse(data={"items": items, "total": total, "page": page, "page_size": page_size})
