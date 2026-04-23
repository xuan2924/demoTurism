from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.config.db_config import get_db
from Backend.crud.navigation import (
    get_all_spots,
    get_hot_spots,
    load_navigation_id_by_name,
    load_navigation_json_by_id,
)
from Backend.utils.response import success_response

router = APIRouter()


@router.get("/osm")
async def get_osm(name: str, db: AsyncSession = Depends(get_db)):
    spot_id = await load_navigation_id_by_name(name, db)
    if spot_id is None:
        raise HTTPException(status_code=404, detail="景点不存在")
    try:
        data = load_navigation_json_by_id(spot_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="景点不存在")
    return success_response(data=data)


@router.get("/hot")
async def get_hot(topK: int = 10, db: AsyncSession = Depends(get_db)):
    if topK < 1 or topK > 50:
        raise HTTPException(status_code=400, detail="topK 超出范围")
    names = await get_hot_spots(db, topK)
    return success_response(data=[{"name": n} for n in names])


@router.get("/all")
async def get_all(db: AsyncSession = Depends(get_db)):
    rows = await get_all_spots(db)
    return success_response(data=[{"name": n, "initial": i} for n, i in rows])
