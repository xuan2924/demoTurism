from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.algorithm.indoor_navigation import navigate_indoor
from Backend.algorithm.navigation import navigate
from Backend.config.db_config import get_db
from Backend.crud.navigation import load_navigation_id_by_name
from Backend.utils.response import success_response

router = APIRouter()


class OutdoorRouteReq(BaseModel):
    spot: str
    origin: int
    destination: int
    waypoints: list[int] = Field(default_factory=list, max_length=5)
    strategy: Literal["distance", "time", "transport"]


class IndoorRouteReq(BaseModel):
    buildingId: str = "default"
    origin: int
    destination: int
    waypoints: list[int] = Field(default_factory=list, max_length=5)
    strategy: Literal["distance", "time", "transport"] = "distance"


@router.post("/outdoor")
async def outdoor(req: OutdoorRouteReq, db: AsyncSession = Depends(get_db)):
    spot_id = await load_navigation_id_by_name(req.spot, db)
    if spot_id is None:
        raise HTTPException(status_code=404, detail="景区不存在")
    try:
        data = navigate(spot_id, req.origin, req.destination, req.waypoints, req.strategy)
    except KeyError:
        raise HTTPException(status_code=404, detail="id 不在景区 OSM 数据中")
    except ValueError:
        raise HTTPException(status_code=422, detail="无可行路径")
    return success_response(data=data)


@router.post("/indoor")
async def indoor(req: IndoorRouteReq):
    try:
        data = navigate_indoor(
            req.buildingId,
            req.origin,
            req.destination,
            req.waypoints,
            req.strategy,
        )
    except KeyError:
        raise HTTPException(status_code=404, detail="indoor building or node not found")
    except NotImplementedError:
        raise HTTPException(status_code=400, detail="unsupported indoor route strategy")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return success_response(data=data)
