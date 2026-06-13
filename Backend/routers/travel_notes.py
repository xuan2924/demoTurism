from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, Path, Query, UploadFile
from pydantic import BaseModel, Field, StrictStr
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.config.db_config import get_db
from Backend.crud.travel_notes import (
    create_travel_note,
    delete_travel_note_for_user,
    delete_travel_note_rating,
    get_travel_note_detail,
    like_travel_note,
    list_liked_travel_notes,
    list_public_travel_notes,
    list_spot_reviews,
    list_travel_notes_by_spot,
    list_user_travel_notes,
    rate_travel_note,
    search_travel_notes,
    unlike_travel_note,
)
from Backend.model.user import User
from Backend.services.travel_note_ai_service import (
    TravelNoteAiConfigurationError,
    TravelNoteAiProviderError,
    generate_travel_note_review_content,
)
from Backend.utils.auth import get_current_user, get_optional_current_user
from Backend.utils.response import success_response
from Backend.utils.travel_note_images import save_uploaded_travel_note_image
from Backend.utils.travel_note_videos import save_uploaded_travel_note_video

router = APIRouter()


class TravelNoteReviewReq(BaseModel):
    spotId: int = Field(gt=0)
    navigationId: int | None = Field(default=None, gt=0)
    internalPointId: int | None = Field(default=None, gt=0)
    internalPointName: StrictStr | None = Field(default=None, max_length=100)
    score: int = Field(ge=1, le=5)
    content: StrictStr
    images: list[StrictStr] = Field(default_factory=list, max_length=9)
    displayOrder: int = Field(gt=0)


class TravelNoteCreateReq(BaseModel):
    title: StrictStr = Field(min_length=1, max_length=100)
    coverImage: StrictStr = Field(min_length=1, max_length=255)
    intro: StrictStr = Field(min_length=1)
    outro: StrictStr = Field(min_length=1)
    outroVideo: StrictStr = Field(default="", max_length=255)
    reviews: list[TravelNoteReviewReq] = Field(min_length=1)


class TravelNoteAiReviewReq(BaseModel):
    localId: StrictStr = Field(min_length=1, max_length=120)
    spotId: int = Field(gt=0)
    spotName: StrictStr = Field(min_length=1, max_length=100)
    internalPointName: StrictStr | None = Field(default=None, max_length=100)
    displayOrder: int = Field(gt=0)


class TravelNoteAiGenerateReq(BaseModel):
    title: str = Field(default="", max_length=100)
    intro: str = Field(default="", max_length=2000)
    reviews: list[TravelNoteAiReviewReq] = Field(min_length=1, max_length=30)


class TravelNoteRatingReq(BaseModel):
    score: int = Field(ge=1, le=5)


def _normalize_non_empty(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise HTTPException(status_code=400, detail=f"{field_name} 不能为空")
    return normalized


def _validate_create_request(req: TravelNoteCreateReq) -> dict:
    title = _normalize_non_empty(req.title, "title")
    cover_image = _normalize_non_empty(req.coverImage, "coverImage")
    intro = _normalize_non_empty(req.intro, "intro")
    outro = _normalize_non_empty(req.outro, "outro")
    outro_video = req.outroVideo.strip()

    reviews = []
    seen_spot_ids: set[int] = set()
    seen_internal_keys: set[tuple[int, int]] = set()
    seen_display_orders: set[int] = set()
    for review in req.reviews:
        content = _normalize_non_empty(review.content, "review.content")
        internal_point_name = None
        if review.internalPointName is not None:
            internal_point_name = _normalize_non_empty(review.internalPointName, "internalPointName")
        if review.internalPointId is not None and internal_point_name is None:
            raise HTTPException(status_code=400, detail="internalPointName 不能为空")
        internal_key = (review.navigationId or review.spotId, review.internalPointId or 0)
        if review.internalPointId is not None and internal_key in seen_internal_keys:
            raise HTTPException(status_code=409, detail="同一篇游记内同一内部点位只能添加一次")
        if review.internalPointId is None and review.spotId in seen_spot_ids:
            raise HTTPException(status_code=409, detail="同一篇游记内同一景点只能添加一次")
        if review.displayOrder in seen_display_orders:
            raise HTTPException(status_code=400, detail="displayOrder 不能重复")
        if review.internalPointId is None:
            seen_spot_ids.add(review.spotId)
        else:
            seen_internal_keys.add(internal_key)
        seen_display_orders.add(review.displayOrder)
        reviews.append(
            {
                "spotId": review.spotId,
                "navigationId": review.navigationId,
                "internalPointId": review.internalPointId,
                "internalPointName": internal_point_name,
                "score": review.score,
                "content": content,
                "images": list(review.images),
                "displayOrder": review.displayOrder,
            }
        )

    return {
        "title": title,
        "coverImage": cover_image,
        "intro": intro,
        "outro": outro,
        "outroVideo": outro_video,
        "reviews": reviews,
    }


def _validate_ai_generate_request(req: TravelNoteAiGenerateReq) -> dict:
    seen_local_ids: set[str] = set()
    seen_display_orders: set[int] = set()
    reviews: list[dict] = []

    for review in req.reviews:
        local_id = _normalize_non_empty(review.localId, "localId")
        spot_name = _normalize_non_empty(review.spotName, "spotName")
        internal_point_name = None
        if review.internalPointName is not None:
            internal_point_name = _normalize_non_empty(review.internalPointName, "internalPointName")
        if local_id in seen_local_ids:
            raise HTTPException(status_code=400, detail="localId 不能重复")
        if review.displayOrder in seen_display_orders:
            raise HTTPException(status_code=400, detail="displayOrder 不能重复")
        seen_local_ids.add(local_id)
        seen_display_orders.add(review.displayOrder)
        reviews.append(
            {
                "localId": local_id,
                "spotId": review.spotId,
                "spotName": spot_name,
                "internalPointName": internal_point_name,
                "displayOrder": review.displayOrder,
            }
        )

    return {
        "title": req.title.strip(),
        "intro": req.intro.strip(),
        "reviews": reviews,
    }


@router.post("/api/travel-notes/images")
async def upload_travel_note_image(
    current_user: User = Depends(get_current_user),
    file: UploadFile = File(...),
    usage: Literal["cover", "review"] | None = Form(None),
):
    try:
        url = await save_uploaded_travel_note_image(file, user_id=current_user.id, usage=usage)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return success_response(data={"url": url})


@router.post("/api/travel-notes/videos")
async def upload_travel_note_video(
    current_user: User = Depends(get_current_user),
    file: UploadFile = File(...),
):
    try:
        url = await save_uploaded_travel_note_video(file, user_id=current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return success_response(data={"url": url})


@router.post("/api/auth/me/travel-notes")
async def create_my_travel_note(
    req: TravelNoteCreateReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        data = await create_travel_note(db, current_user, _validate_create_request(req))
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return success_response(data=data)


@router.post("/api/auth/me/travel-notes/ai-review-content")
async def generate_my_travel_note_review_content(
    req: TravelNoteAiGenerateReq,
    current_user: User = Depends(get_current_user),
):
    _ = current_user
    try:
        data = await generate_travel_note_review_content(_validate_ai_generate_request(req))
    except TravelNoteAiConfigurationError as exc:
        raise HTTPException(
            status_code=502,
            detail="游记 AI 文案服务未完成模型配置，请检查后端环境变量。",
        ) from exc
    except TravelNoteAiProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return success_response(data=data)


@router.get("/api/auth/me/travel-notes")
async def get_my_travel_notes(
    page: int = Query(1, gt=0),
    pageSize: int = Query(10, gt=0, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await list_user_travel_notes(db, current_user.id, page, pageSize, current_user.id)
    return success_response(data=data)


@router.get("/api/auth/me/liked-travel-notes")
async def get_my_liked_travel_notes(
    page: int = Query(1, gt=0),
    pageSize: int = Query(10, gt=0, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await list_liked_travel_notes(db, current_user.id, page, pageSize, current_user.id)
    return success_response(data=data)


@router.get("/api/travel-notes")
async def get_public_travel_notes(
    page: int = Query(1, gt=0),
    current_user: User | None = Depends(get_optional_current_user),
    pageSize: int = Query(20, gt=0, le=50),
    db: AsyncSession = Depends(get_db),
):
    current_user_id = current_user.id if current_user else None
    current_user_tags = current_user.tag if current_user else None
    data = await list_public_travel_notes(db, page, pageSize, current_user_id, current_user_tags)
    return success_response(data=data)


@router.get("/api/travel-notes/search")
async def search_travel_notes_by_keyword(
    keyword: str = Query(..., min_length=1, max_length=100),
    page: int = Query(1, gt=0),
    pageSize: int = Query(10, gt=0, le=50),
    current_user: User | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """全文检索旅游日记"""
    current_user_id = current_user.id if current_user else None
    data = await search_travel_notes(db, keyword, page, pageSize, current_user_id)
    return success_response(data=data)


@router.get("/api/travel-notes/{note_id}")
async def get_note_detail(
    note_id: int = Path(..., gt=0),
    current_user: User | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await get_travel_note_detail(db, note_id, current_user.id if current_user else None)
    if data is None:
        raise HTTPException(status_code=404, detail="游记不存在")
    return success_response(data=data)


@router.post("/api/travel-notes/{note_id}/likes")
async def like_note(
    note_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await like_travel_note(db, note_id, current_user)
    if data is None:
        raise HTTPException(status_code=404, detail="游记不存在")
    return success_response(data=data)


@router.delete("/api/travel-notes/{note_id}/likes")
async def unlike_note(
    note_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await unlike_travel_note(db, note_id, current_user)
    if data is None:
        raise HTTPException(status_code=404, detail="游记不存在")
    return success_response(data=data)


@router.post("/api/travel-notes/{note_id}/ratings")
async def rate_note(
    req: TravelNoteRatingReq,
    note_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """对游记进行评分"""
    data = await rate_travel_note(db, note_id, current_user, req.score)
    if data is None:
        raise HTTPException(status_code=404, detail="游记不存在")
    return success_response(data=data)


@router.delete("/api/travel-notes/{note_id}/ratings")
async def delete_note_rating(
    note_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """取消游记评分"""
    data = await delete_travel_note_rating(db, note_id, current_user)
    if data is None:
        raise HTTPException(status_code=404, detail="游记不存在或未评分")
    return success_response(data=data)


@router.get("/api/spots/{spot_id}/reviews")
async def get_spot_review_list(
    spot_id: int = Path(..., gt=0),
    page: int = Query(1, gt=0),
    pageSize: int = Query(10, gt=0, le=50),
    db: AsyncSession = Depends(get_db),
):
    data = await list_spot_reviews(db, spot_id, page, pageSize)
    if data is None:
        raise HTTPException(status_code=404, detail="景点不存在")
    return success_response(data=data)


@router.get("/api/spots/{spot_id}/travel-notes")
async def get_spot_travel_notes(
    spot_id: int = Path(..., gt=0),
    page: int = Query(1, gt=0),
    pageSize: int = Query(10, gt=0, le=50),
    current_user: User | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
):
    """按目的地搜索旅游日记，根据热度和评分排序"""
    current_user_id = current_user.id if current_user else None
    data = await list_travel_notes_by_spot(db, spot_id, page, pageSize, current_user_id)
    if data is None:
        raise HTTPException(status_code=404, detail="景点不存在")
    return success_response(data=data)


@router.delete("/api/auth/me/travel-notes/{note_id}")
async def delete_my_travel_note(
    note_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await delete_travel_note_for_user(db, current_user.id, note_id)
    if data is None:
        raise HTTPException(status_code=404, detail="游记不存在")
    return success_response(data=data)
