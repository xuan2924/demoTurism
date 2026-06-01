from __future__ import annotations

import asyncio
import json
import logging
from typing import Optional

from pydantic import BaseModel, Field

from Backend.config.agent_config import LLM_API_BASE_URL, LLM_API_KEY, LLM_MODEL, LLM_TIMEOUT_SECONDS

logger = logging.getLogger(__name__)

LLM_REQUEST_TIMEOUT_BUFFER_SECONDS = 5


class TravelNoteAiServiceError(RuntimeError):
    """Base class for travel note AI copy generation failures."""


class TravelNoteAiConfigurationError(TravelNoteAiServiceError):
    """Raised when the LLM client cannot be configured."""


class TravelNoteAiProviderError(TravelNoteAiServiceError):
    """Raised when the upstream LLM provider call fails."""


class TravelNoteAiReviewInput(BaseModel):
    localId: str = Field(min_length=1, max_length=120)
    spotId: int = Field(gt=0)
    spotName: str = Field(min_length=1, max_length=100)
    internalPointName: Optional[str] = Field(default=None, max_length=100)
    displayOrder: int = Field(gt=0)


class TravelNoteAiGenerateInput(BaseModel):
    title: str = Field(default="", max_length=100)
    intro: str = Field(default="", max_length=2000)
    reviews: list[TravelNoteAiReviewInput] = Field(min_length=1, max_length=30)


class TravelNoteAiReviewOutput(BaseModel):
    localId: str = Field(min_length=1, max_length=120)
    content: str = Field(min_length=1, max_length=400)


class TravelNoteAiGenerateOutput(BaseModel):
    reviews: list[TravelNoteAiReviewOutput] = Field(default_factory=list)


TRAVEL_NOTE_AI_SYSTEM_PROMPT = """你是一个游记写作助手。你的唯一职责是为用户已经选好的景点段落生成中文正文。

## 任务边界
1. 只生成景点段落正文，不生成标题、导语、结语。
2. 只生成文字，不生成图片、配图说明、图片提示词或任何 Markdown。
3. 每个景点段落写成 1 段自然中文，适合直接放进游记正文。
4. 文风像真实出游记录，兼顾现场感受、游览节奏和简短建议。
5. 不要编造门票、营业时间、餐饮安排、导航能力、交通换乘等未提供信息。
6. 如果提供了 internalPointName，就优先围绕该点位展开；否则围绕 spotName 展开。
7. 每段控制在 70 到 140 个中文字符左右。

## 输出格式
严格返回 JSON：
{
  "reviews": [
    {
      "localId": "原样返回输入里的 localId",
      "content": "对应景点段落正文"
    }
  ]
}

只返回 JSON，不要返回其他解释。"""


def _build_llm():
    from langchain_openai import ChatOpenAI

    if not LLM_API_KEY:
        raise TravelNoteAiConfigurationError("游记 AI 文案服务未完成模型配置，请检查后端 LLM_API_KEY。")

    kwargs: dict = {
        "model": LLM_MODEL,
        "timeout": LLM_TIMEOUT_SECONDS,
        "max_retries": 0,
    }
    kwargs["api_key"] = LLM_API_KEY
    if LLM_API_BASE_URL:
        kwargs["base_url"] = LLM_API_BASE_URL

    try:
        return ChatOpenAI(**kwargs)
    except Exception as exc:
        raise TravelNoteAiConfigurationError("游记 AI 文案服务未完成模型配置，请检查后端模型连接参数。") from exc


def _strip_code_fence(content: str) -> str:
    content = content.strip()
    if content.startswith("```"):
        lines = content.split("\n")
        end = len(lines)
        for i in range(len(lines) - 1, 0, -1):
            if lines[i].strip() == "```":
                end = i
                break
        content = "\n".join(lines[1:end])
    return content.strip()


def _build_user_prompt(payload: TravelNoteAiGenerateInput) -> str:
    serialized = {
        "title": payload.title.strip(),
        "intro": payload.intro.strip(),
        "reviews": [
            {
                "localId": review.localId,
                "displayOrder": review.displayOrder,
                "spotName": review.spotName,
                "internalPointName": review.internalPointName or "",
            }
            for review in payload.reviews
        ],
    }
    return json.dumps(serialized, ensure_ascii=False)


def _build_focus_name(review: TravelNoteAiReviewInput) -> str:
    if review.internalPointName and review.internalPointName.strip():
        if review.internalPointName.strip() == review.spotName.strip():
            return review.spotName.strip()
        return f"{review.spotName.strip()}的{review.internalPointName.strip()}"
    return review.spotName.strip()


def _build_fallback_review_content(
    review: TravelNoteAiReviewInput,
    total_reviews: int,
    title: str,
    intro: str,
) -> str:
    focus_name = _build_focus_name(review)
    has_intro = bool(intro.strip())
    has_title = bool(title.strip())

    if total_reviews == 1:
        return (
            f"这次行程主要落在{focus_name}这一站，适合作为整篇游记的核心段落来写。"
            f"现场更值得记录的是一路走到这里时看到的环境变化、停下来的第一感受，"
            f"以及自己最后最想推荐给别人的那个细节。"
        )

    if review.displayOrder == 1:
        return (
            f"这篇行程从{focus_name}开场会比较自然，刚到时的第一眼印象和周围氛围都很适合先写下来。"
            f"{'它和前面导语的节奏能接得上，' if has_intro else ''}"
            f"正文里可以先交代为什么把这一站放在前面，再补一两句现场最容易记住的细节。"
        )

    if review.displayOrder == total_reviews:
        return (
            f"把{focus_name}放在最后一段，会让整篇游记的收尾更稳一些。"
            f"这里适合写临近结束时的状态变化、最想回看的局部，"
            f"再补一句离开前的感受，这样这篇{title.strip() if has_title else '游记'}读起来会更完整。"
        )

    return (
        f"走到{focus_name}这一段时，整篇行程的层次会更完整一些。"
        f"这里可以重点写看到的空间变化、停留时的真实感受，"
        f"再补一句自己会不会建议多停一会儿，这样这一段就不会只像简单打卡记录。"
    )


def _build_fallback_reviews(payload: TravelNoteAiGenerateInput) -> dict:
    return {
        "reviews": [
            {
                "localId": review.localId,
                "content": _build_fallback_review_content(
                    review,
                    len(payload.reviews),
                    payload.title,
                    payload.intro,
                ),
            }
            for review in payload.reviews
        ]
    }


async def generate_travel_note_review_content(payload: dict) -> dict:
    normalized = TravelNoteAiGenerateInput.model_validate(payload)

    try:
        from langchain_core.messages import HumanMessage, SystemMessage

        messages = [
            SystemMessage(content=TRAVEL_NOTE_AI_SYSTEM_PROMPT),
            HumanMessage(content=_build_user_prompt(normalized)),
        ]
        llm = _build_llm()
        response = await asyncio.wait_for(
            llm.ainvoke(messages),
            timeout=LLM_TIMEOUT_SECONDS + LLM_REQUEST_TIMEOUT_BUFFER_SECONDS,
        )
        raw = _strip_code_fence(response.content)
        parsed = json.loads(raw)
        generated = TravelNoteAiGenerateOutput.model_validate(parsed)
    except TravelNoteAiConfigurationError:
        logger.warning("Travel note AI configuration missing, using fallback copy generation", exc_info=True)
        return _build_fallback_reviews(normalized)
    except TimeoutError:
        logger.warning("Travel note AI generation timed out, using fallback copy generation", exc_info=True)
        return _build_fallback_reviews(normalized)
    except Exception as exc:
        logger.warning("Travel note AI generation failed, using fallback copy generation", exc_info=True)
        if isinstance(exc, TravelNoteAiProviderError):
            return _build_fallback_reviews(normalized)
        return _build_fallback_reviews(normalized)

    generated_map = {
        item.localId: item.content.strip()
        for item in generated.reviews
        if item.localId and item.content.strip()
    }
    ordered_reviews = [
        {
            "localId": review.localId,
            "content": generated_map.get(
                review.localId,
                _build_fallback_review_content(
                    review,
                    len(normalized.reviews),
                    normalized.title,
                    normalized.intro,
                ),
            ),
        }
        for review in normalized.reviews
    ]

    return {"reviews": ordered_reviews}
