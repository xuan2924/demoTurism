from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from pydantic import BaseModel, Field, StrictStr
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.config.db_config import get_db
from Backend.crud.trips import (
    create_trip,
    delete_trip_for_user,
    get_trip_detail_for_user,
    list_user_trips,
    update_trip_stop_checkin,
)
from Backend.model.user import User
from Backend.utils.auth import get_current_user
from Backend.utils.response import success_response

router = APIRouter()


class TripStopCreateReq(BaseModel):
    internalPointId: int = Field(gt=0)
    internalPointName: StrictStr = Field(min_length=1, max_length=100)
    displayOrder: int = Field(gt=0)


class TripCreateReq(BaseModel):
    title: StrictStr = Field(min_length=1, max_length=100)
    spotId: int = Field(gt=0)
    spotName: StrictStr = Field(min_length=1, max_length=100)
    source: Literal["navigation", "manual"]
    strategy: Literal["distance", "time", "transport"] | None = None
    totalDistance: int | None = Field(default=None, ge=0)
    totalDuration: int | None = Field(default=None, ge=0)
    stops: list[TripStopCreateReq] = Field(min_length=1)


class TripStopCheckInReq(BaseModel):
    checkedIn: bool


def _normalize_non_empty(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise HTTPException(status_code=400, detail=f"{field_name} 不能为空")
    return normalized


def _validate_create_request(req: TripCreateReq) -> dict:
    title = _normalize_non_empty(req.title, "title")
    spot_name = _normalize_non_empty(req.spotName, "spotName")
    point_ids: set[int] = set()
    display_orders: set[int] = set()
    stops: list[dict] = []

    for stop in req.stops:
        point_name = _normalize_non_empty(stop.internalPointName, "internalPointName")
        if stop.internalPointId in point_ids:
            raise HTTPException(status_code=400, detail="行程点不能重复")
        if stop.displayOrder in display_orders:
            raise HTTPException(status_code=400, detail="displayOrder 不能重复")
        point_ids.add(stop.internalPointId)
        display_orders.add(stop.displayOrder)
        stops.append(
            {
                "internalPointId": stop.internalPointId,
                "internalPointName": point_name,
                "displayOrder": stop.displayOrder,
            }
        )

    return {
        "title": title,
        "spotId": req.spotId,
        "spotName": spot_name,
        "source": req.source,
        "strategy": req.strategy,
        "totalDistance": req.totalDistance,
        "totalDuration": req.totalDuration,
        "stops": stops,
    }


@router.post("/api/auth/me/trips")
async def create_my_trip(
    req: TripCreateReq,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        data = await create_trip(db, current_user.id, _validate_create_request(req))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return success_response(data=data)


@router.get("/api/auth/me/trips")
async def get_my_trips(
    page: int = Query(1, gt=0),
    pageSize: int = Query(10, gt=0, le=50),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await list_user_trips(db, current_user.id, page, pageSize)
    return success_response(data=data)


@router.get("/api/auth/me/trips/{trip_id}")
async def get_my_trip_detail(
    trip_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await get_trip_detail_for_user(db, trip_id, current_user.id)
    if data is None:
        raise HTTPException(status_code=404, detail="行程不存在")
    return success_response(data=data)


@router.patch("/api/auth/me/trips/{trip_id}/stops/{stop_id}")
async def update_my_trip_stop(
    req: TripStopCheckInReq,
    trip_id: int = Path(..., gt=0),
    stop_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await update_trip_stop_checkin(db, trip_id, stop_id, current_user.id, req.checkedIn)
    if data is None:
        raise HTTPException(status_code=404, detail="行程点不存在")
    return success_response(data=data)


@router.delete("/api/auth/me/trips/{trip_id}")
async def delete_my_trip(
    trip_id: int = Path(..., gt=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await delete_trip_for_user(db, current_user.id, trip_id)
    if data is None:
        raise HTTPException(status_code=404, detail="行程不存在")
    return success_response(data=data)
