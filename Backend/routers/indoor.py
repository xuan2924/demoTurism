from __future__ import annotations

from fastapi import APIRouter, HTTPException

from Backend.algorithm.indoor_navigation import get_indoor_buildings, get_indoor_map
from Backend.utils.response import success_response

router = APIRouter()


@router.get("/buildings")
async def buildings():
    return success_response(data=get_indoor_buildings())


@router.get("/buildings/{building_id}/map")
async def building_map(building_id: str):
    try:
        data = get_indoor_map(building_id)
    except KeyError:
        raise HTTPException(status_code=404, detail="indoor building not found")
    return success_response(data=data)
