from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.algorithm.recommend import get_hot_ranking_spots, get_recommend_ranking_spots
from Backend.config.db_config import get_db
from Backend.model.user import User
from Backend.utils.auth import get_current_user
from Backend.utils.response import success_response

router = APIRouter()

MAX_HOME_HOT_RANKING_TOP_K = 500
MAX_HOME_RECOMMEND_RANKING_TOP_K = 500


@router.get("/hot-ranking")
async def get_home_hot_ranking(topK: int = 3, db: AsyncSession = Depends(get_db)):
    if topK < 1 or topK > MAX_HOME_HOT_RANKING_TOP_K:
        raise HTTPException(status_code=400, detail="topK 超出范围")
    return success_response(data=await get_hot_ranking_spots(db, topK))


@router.get("/recommend-ranking")
async def get_home_recommend_ranking(
    topK: int = 3,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if topK < 1 or topK > MAX_HOME_RECOMMEND_RANKING_TOP_K:
        raise HTTPException(status_code=400, detail="topK 超出范围")
    return success_response(data=await get_recommend_ranking_spots(db, current_user.tag or [], topK))
