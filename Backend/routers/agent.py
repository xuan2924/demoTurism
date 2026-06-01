from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StrictStr
from sqlalchemy.ext.asyncio import AsyncSession

from Backend.config.db_config import get_db
from Backend.services.agent_service import (
    AgentConfigurationError,
    AgentInputError,
    AgentProviderError,
    process_navigate_request,
    process_trip_planning_request,
    transcribe_agent_audio,
)
from Backend.utils.response import success_response

router = APIRouter()


class AgentPlanReq(BaseModel):
    message: StrictStr = Field(min_length=1, max_length=500)


class AgentStopResp(BaseModel):
    internalPointId: int
    internalPointName: str
    displayOrder: int


class AgentSegmentResp(BaseModel):
    spotId: int
    spotName: str
    displayOrder: int
    stops: list[AgentStopResp]


class AgentDraftResp(BaseModel):
    title: str
    summary: str
    segments: list[AgentSegmentResp]


class AgentPlanResp(BaseModel):
    isTripPlan: bool
    message: str
    draft: AgentDraftResp | None = None


class AgentTranscribeReq(BaseModel):
    audioBase64: StrictStr = Field(min_length=1)
    mimeType: StrictStr = Field(min_length=1, max_length=120)
    durationMs: int = Field(gt=0, le=15000)


class AgentTranscribeResp(BaseModel):
    text: str


class NavigatePlanReq(BaseModel):
    message: StrictStr = Field(min_length=1, max_length=240)
    currentSpotName: Optional[str] = None


class NavigatePoint(BaseModel):
    id: int
    name: str


class NavigatePlanResp(BaseModel):
    spotId: int
    spotName: str
    origin: Optional[NavigatePoint] = None
    destination: NavigatePoint
    waypoints: list[NavigatePoint]


@router.post("/api/agent/plan", response_model=None)
async def plan_trip(
    req: AgentPlanReq,
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await process_trip_planning_request(req.message)
    except AgentConfigurationError as exc:
        raise HTTPException(
            status_code=502,
            detail="行程规划服务未完成模型配置，请检查后端环境变量。",
        ) from exc
    except AgentProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail="行程规划服务暂时不可用，请稍后再试。",
        ) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="行程规划服务异常，请稍后再试。") from exc

    return success_response(data=result.model_dump())


@router.post("/api/agent/transcribe", response_model=None)
async def transcribe_audio(req: AgentTranscribeReq):
    try:
        text = await transcribe_agent_audio(
            audio_base64=req.audioBase64,
            mime_type=req.mimeType,
            duration_ms=req.durationMs,
        )
    except AgentInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AgentConfigurationError as exc:
        raise HTTPException(
            status_code=502,
            detail="语音识别服务未完成模型配置，请检查后端环境变量。",
        ) from exc
    except AgentProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail="语音识别服务暂时不可用，请稍后再试。",
        ) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail="语音识别服务异常，请稍后再试。") from exc

    return success_response(data={"text": text})


@router.post("/api/agent/navigate", response_model=None)
async def navigate_plan(
    req: NavigatePlanReq,
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await process_navigate_request(
            message=req.message,
            current_spot_name=req.currentSpotName,
        )
    except AgentInputError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except AgentConfigurationError as exc:
        raise HTTPException(
            status_code=502,
            detail="导航识别服务未完成模型配置，请检查后端环境变量。",
        ) from exc
    except AgentProviderError as exc:
        raise HTTPException(
            status_code=502,
            detail="导航识别服务暂时不可用，请稍后再试。",
        ) from exc
    except Exception as exc:
        import logging
        logging.getLogger(__name__).error("Navigate endpoint error: %s", exc, exc_info=True)
        raise HTTPException(status_code=502, detail="导航识别服务异常，请稍后再试。") from exc

    return success_response(data=result.model_dump())
