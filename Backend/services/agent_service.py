from __future__ import annotations

import asyncio
import base64
import json
import logging
import operator
from binascii import Error as BinasciiError
from typing import Annotated, Literal, Optional, TypedDict

from Backend.config.agent_config import AUDIO_MODEL, LLM_API_BASE_URL, LLM_API_KEY, LLM_MODEL, LLM_TIMEOUT_SECONDS
from Backend.crud.agent import (
    build_candidate_prompt_context,
    get_all_spot_whitelist,
    get_internal_point_whitelist,
    validate_internal_point_ids,
    validate_spot_ids,
)

logger = logging.getLogger(__name__)

MAX_SPOTS_PER_PLAN = 5
MAX_STOPS_PER_SEGMENT = 7
LLM_REQUEST_TIMEOUT_BUFFER_SECONDS = 5


class AgentServiceError(RuntimeError):
    """Base class for trip planning service failures."""


class AgentConfigurationError(AgentServiceError):
    """Raised when the LLM client cannot be configured."""


class AgentProviderError(AgentServiceError):
    """Raised when the upstream LLM provider call fails."""


class AgentInputError(AgentServiceError):
    """Raised when the provided agent payload is invalid."""


# ── Pydantic models for structured output ──

from pydantic import BaseModel, Field


class AgentStop(BaseModel):
    internalPointId: int = Field(description="小景点的 OSM 元素 ID")
    internalPointName: str = Field(description="小景点名称")
    displayOrder: int = Field(description="在当前段内的排序，从 1 开始")


class AgentSegment(BaseModel):
    spotId: int = Field(description="景区 ID")
    spotName: str = Field(description="景区名称")
    displayOrder: int = Field(description="段排序，从 1 开始")
    stops: list[AgentStop] = Field(default_factory=list, description="该景区下的小景点列表")


class AgentTripDraft(BaseModel):
    title: str = Field(description="行程标题")
    summary: str = Field(description="给用户的简短行程说明")
    segments: list[AgentSegment] = Field(description="行程段列表，每段对应一个景区")


class AgentResponse(BaseModel):
    isTripPlan: bool = Field(description="是否为行程规划请求")
    message: str = Field(description="给用户的回复文本")
    draft: Optional[AgentTripDraft] = Field(default=None, description="行程草稿，仅当 isTripPlan=true 时有值")


# ── LangGraph State ──

class AgentState(TypedDict):
    user_message: str
    db_spots: list[dict]
    candidate_context: str
    is_trip_plan: bool
    draft_json: str
    draft: Optional[AgentTripDraft]
    validated_draft: Optional[AgentTripDraft]
    warnings: Annotated[list[str], operator.add]
    response: Optional[AgentResponse]


class NavigateState(TypedDict):
    user_message: str
    current_spot_name: Optional[str]
    db_spots: list[dict]
    target_spot_id: Optional[int]
    target_spot_name: Optional[str]
    internal_points: list[dict]
    route_json: str
    route: Optional[dict]
    validated_route: Optional[dict]
    warnings: Annotated[list[str], operator.add]
    error: Optional[str]
    response: Optional[dict]


# ── Prompts ──

TOPIC_DETECTION_PROMPT = """你是一个行程规划助手。你的唯一职责是根据用户需求生成行程草稿和游览安排建议。

判断用户的消息是否在请求行程规划（包括行程安排、景点推荐、游览顺序、行程建议等）。

回复 JSON 格式：
{{"isTripPlan": true}} 或 {{"isTripPlan": false}}

如果用户的消息与行程规划无关（例如问天气、历史知识、闲聊、技术问题等），回复 false。
如果用户在请求规划行程、推荐景点、安排游览顺序，回复 true。

只回复 JSON，不要回复其他内容。"""

PLANNING_SYSTEM_PROMPT = """你是一个行程规划助手。你的唯一职责是根据用户需求，从给定的景区和小景点候选清单中，生成一份行程草稿。

## 重要约束
1. 你只能使用候选清单中列出的景区和小景点，不得自行创造或编造任何景区/小景点。
2. 每个 segment 对应一个景区，每个景区下最多 {maxStops} 个小景点。
3. 最多规划 {maxSpots} 个景区段。
4. 规划依据可以来自你的知识或常识，但输出的实体必须严格来自候选清单。
5. 小景点的 internalPointId 和 internalPointName 必须与候选清单中的完全一致。

## 候选清单
{candidateContext}

## 输出格式
请以 JSON 格式回复，包含以下字段：
- title: 行程标题（简短有吸引力）
- summary: 给用户的简短说明（2-3 句话概括行程特色）
- segments: 行程段数组，每段包含：
  - spotId: 景区 ID（必须来自候选清单）
  - spotName: 景区名称（必须来自候选清单）
  - displayOrder: 从 1 开始的排序
  - stops: 小景点数组，每个包含：
    - internalPointId: 小景点 ID（必须来自候选清单）
    - internalPointName: 小景点名称（必须来自候选清单）
    - displayOrder: 从 1 开始的排序

只回复 JSON，不要回复其他内容。"""

NAV_SPOT_DETECTION_PROMPT = """你是一个导航助手。从用户消息中识别用户想去的景区名称。
如果用户没有提到景区，使用默认景区：{current_spot_name}
如果两者都没有，返回 null。

景区列表（id: name）：
{spot_list}

只回复 JSON：{{"spotId": <id>, "spotName": "<name>"}} 或 {{"spotId": null, "spotName": null}}"""

NAV_ROUTE_PARSING_PROMPT = """你是一个导航助手。根据用户描述，从小景点候选列表中匹配起点、终点和途经点。

景区：{spot_name}
小景点列表（id: name）：
{internal_points_list}

规则：
1. 只能使用候选列表中的小景点
2. 如果用户说"从A到B"，A是起点，B是终点
3. 如果用户说"途经C、D"，C和D是途经点
4. 如果用户只说了一个地名，作为终点，起点返回 null
5. 如果用户提到的名称与候选列表中的名称近似（如同音字、简称、别称），可以匹配最接近的候选景点
6. 如果确实无法匹配任何候选景点，该字段返回 null

只回复 JSON：
{
  "origin": {{"id": <id>, "name": "<name>"}} 或 null,
  "destination": {{"id": <id>, "name": "<name>"}} 或 null,
  "waypoints": [{{"id": <id>, "name": "<name>"}}]
}"""

NAV_CORRECTION_PROMPT = """上一次解析有错误，请重新解析。

错误信息：
{warnings}

用户原始描述：{user_message}
景区：{spot_name}
小景点列表（id: name）：
{internal_points_list}

请严格从候选列表中选择，不要使用不在列表中的景点。
只回复 JSON。"""


# ── Helpers ──

def _build_llm():
    from langchain_openai import ChatOpenAI

    if not LLM_API_KEY:
        raise AgentConfigurationError("行程规划服务未完成模型配置，请检查后端 LLM_API_KEY。")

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
        raise AgentConfigurationError("行程规划服务未完成模型配置，请检查后端模型连接参数。") from exc


def _build_audio_client():
    from openai import AsyncOpenAI

    if not LLM_API_KEY:
        raise AgentConfigurationError("语音识别服务未完成模型配置，请检查后端 LLM_API_KEY。")

    kwargs: dict = {
        "api_key": LLM_API_KEY,
        "timeout": LLM_TIMEOUT_SECONDS,
    }
    if LLM_API_BASE_URL:
        kwargs["base_url"] = LLM_API_BASE_URL
    try:
        return AsyncOpenAI(**kwargs)
    except Exception as exc:
        raise AgentConfigurationError("语音识别服务未完成模型配置，请检查后端模型连接参数。") from exc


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


def _build_candidate_context_for_spots(spot_ids: list[int], db_spots: list[dict]) -> str:
    spot_internal_map: dict[int, list[dict]] = {}
    filtered_spots: list[dict] = []
    for spot in db_spots:
        sid = spot["id"]
        if spot_ids and sid not in spot_ids:
            continue
        points = get_internal_point_whitelist(sid)
        spot_internal_map[sid] = points
        filtered_spots.append(spot)
    return build_candidate_prompt_context(filtered_spots, spot_internal_map)


def _normalize_audio_base64(audio_base64: str) -> str:
    normalized = audio_base64.strip()
    if "," in normalized and normalized.lower().startswith("data:"):
        normalized = normalized.split(",", 1)[1]
    return normalized


def _decode_audio_base64(audio_base64: str) -> bytes:
    normalized = _normalize_audio_base64(audio_base64)
    try:
        return base64.b64decode(normalized, validate=True)
    except (BinasciiError, ValueError) as exc:
        raise AgentInputError("语音数据格式无效。") from exc


_SUPPORTED_AUDIO_MIMES = frozenset({
    "audio/wav", "audio/x-wav", "audio/mp3", "audio/mpeg",
    "audio/m4a", "audio/mp4", "audio/ogg", "audio/flac",
})


def _convert_to_supported_format(audio_bytes: bytes, mime_type: str) -> tuple[bytes, str]:
    """Convert audio to a format supported by the API if needed.

    Returns (audio_bytes, mime_type).
    """
    normalized = mime_type.strip().lower().split(";", 1)[0]
    if normalized in _SUPPORTED_AUDIO_MIMES:
        return audio_bytes, normalized

    # WebM/Opus etc. → convert to WAV via ffmpeg
    import subprocess, tempfile
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as src:
        src.write(audio_bytes)
        src_path = src.name
    dst_path = src_path + ".wav"
    try:
        subprocess.run(
            ["ffmpeg", "-y", "-i", src_path, "-ar", "16000", "-ac", "1", dst_path],
            capture_output=True, check=True,
        )
        with open(dst_path, "rb") as f:
            return f.read(), "audio/wav"
    except Exception as exc:
        logger.warning("ffmpeg conversion failed, sending as-is: %s", exc)
        return audio_bytes, normalized
    finally:
        import os
        for p in (src_path, dst_path):
            try:
                os.unlink(p)
            except OSError:
                pass


def _build_spot_list_string(db_spots: list[dict]) -> str:
    return "\n".join(f'{s["id"]}: {s["name"]}' for s in db_spots)


def _build_internal_points_string(points: list[dict]) -> str:
    return "\n".join(f'{p["id"]}: {p["name"]}' for p in points)


# ── LangGraph Nodes ──

async def detect_topic_node(state: AgentState) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    messages = [
        SystemMessage(content=TOPIC_DETECTION_PROMPT),
        HumanMessage(content=state["user_message"]),
    ]
    try:
        llm = _build_llm()
        response = await asyncio.wait_for(
            llm.ainvoke(messages),
            timeout=LLM_TIMEOUT_SECONDS + LLM_REQUEST_TIMEOUT_BUFFER_SECONDS,
        )
        parsed = json.loads(_strip_code_fence(response.content))
        is_plan = bool(parsed.get("isTripPlan", False))
    except AgentConfigurationError:
        raise
    except TimeoutError:
        logger.warning("Topic detection timed out, defaulting to True", exc_info=True)
        is_plan = True
    except Exception:
        logger.warning("Topic detection failed, defaulting to True", exc_info=True)
        is_plan = True
    return {"is_trip_plan": is_plan}


def check_topic_node(state: AgentState) -> Literal["build_candidates", "reject"]:
    return "build_candidates" if state["is_trip_plan"] else "reject"


def reject_node(state: AgentState) -> dict:
    return {
        "response": AgentResponse(
            isTripPlan=False,
            message="我只能帮你做行程规划。请告诉我你想去哪座城市、玩多久、从哪里出发，以及你的节奏偏好，我来帮你整理一份行程草稿。",
        )
    }


def build_candidates_node(state: AgentState) -> dict:
    spot_ids = [s["id"] for s in state["db_spots"]]
    context = _build_candidate_context_for_spots(spot_ids, state["db_spots"])
    return {"candidate_context": context}


async def generate_plan_node(state: AgentState) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    system_prompt = PLANNING_SYSTEM_PROMPT.format(
        maxStops=MAX_STOPS_PER_SEGMENT,
        maxSpots=MAX_SPOTS_PER_PLAN,
        candidateContext=state["candidate_context"],
    )
    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=state["user_message"]),
    ]
    try:
        llm = _build_llm()
        response = await asyncio.wait_for(
            llm.ainvoke(messages),
            timeout=LLM_TIMEOUT_SECONDS + LLM_REQUEST_TIMEOUT_BUFFER_SECONDS,
        )
        raw = _strip_code_fence(response.content)
        return {"draft_json": raw}
    except AgentConfigurationError:
        raise
    except TimeoutError as exc:
        logger.error("LLM planning timed out", exc_info=True)
        raise AgentProviderError("行程规划服务响应超时，请稍后再试。") from exc
    except Exception:
        logger.error("LLM planning failed", exc_info=True)
        raise AgentProviderError("行程规划服务暂时不可用，请稍后再试。")


def parse_draft_node(state: AgentState) -> dict:
    raw = state.get("draft_json", "")
    if not raw:
        return {"draft": None}
    try:
        parsed = json.loads(raw)
        draft = AgentTripDraft.model_validate(parsed)
        return {"draft": draft}
    except Exception:
        logger.error("Failed to parse LLM output as draft", exc_info=True)
        return {"draft": None}


def validate_draft_node(state: AgentState) -> dict:
    draft = state.get("draft")
    if draft is None:
        return {"validated_draft": None, "warnings": ["无法解析行程方案"]}

    db_spots = state["db_spots"]
    valid_spot_map = {s["id"]: s["name"] for s in db_spots}
    warnings: list[str] = []
    validated_segments: list[AgentSegment] = []

    for seg in draft.segments:
        if seg.spotId not in valid_spot_map:
            warnings.append(f"景区 {seg.spotName}(id={seg.spotId}) 不在数据库中，已跳过")
            continue

        points = get_internal_point_whitelist(seg.spotId)
        valid_point_map = {p["id"]: p["name"] for p in points}

        validated_stops: list[AgentStop] = []
        for stop in seg.stops:
            if stop.internalPointId not in valid_point_map:
                warnings.append(
                    f"小景点 {stop.internalPointName}(id={stop.internalPointId}) "
                    f"不属于景区 {seg.spotName}，已跳过"
                )
                continue
            validated_stops.append(stop)

        if not validated_stops:
            warnings.append(f"景区 {seg.spotName} 下无有效小景点，已跳过整个景区段")
            continue

        for idx, stop in enumerate(validated_stops):
            stop.displayOrder = idx + 1
        seg.stops = validated_stops
        validated_segments.append(seg)

    for idx, seg in enumerate(validated_segments):
        seg.displayOrder = idx + 1

    return {
        "validated_draft": draft.model_copy(update={"segments": validated_segments}),
        "warnings": warnings,
    }


def build_response_node(state: AgentState) -> dict:
    validated = state.get("validated_draft")
    warnings = state.get("warnings", [])

    if validated is None or not validated.segments:
        return {
            "response": AgentResponse(
                isTripPlan=False,
                message="抱歉，无法根据你的描述生成有效的行程方案。请尝试更具体地描述你的需求。",
            )
        }

    warning_text = ""
    if warnings:
        warning_text = "\n\n注意：" + "；".join(warnings[:3])

    return {
        "response": AgentResponse(
            isTripPlan=True,
            message=validated.summary + warning_text,
            draft=validated,
        )
    }


# ── Build LangGraph ──

def _build_graph():
    from langgraph.graph import END, StateGraph

    graph = StateGraph(AgentState)

    graph.add_node("detect_topic", detect_topic_node)
    graph.add_node("reject", reject_node)
    graph.add_node("build_candidates", build_candidates_node)
    graph.add_node("generate_plan", generate_plan_node)
    graph.add_node("parse_draft", parse_draft_node)
    graph.add_node("validate_draft", validate_draft_node)
    graph.add_node("build_response", build_response_node)

    graph.set_entry_point("detect_topic")
    graph.add_conditional_edges("detect_topic", check_topic_node, {
        "build_candidates": "build_candidates",
        "reject": "reject",
    })
    graph.add_edge("build_candidates", "generate_plan")
    graph.add_edge("generate_plan", "parse_draft")
    graph.add_edge("parse_draft", "validate_draft")
    graph.add_edge("validate_draft", "build_response")
    graph.add_edge("build_response", END)
    graph.add_edge("reject", END)

    return graph


_compiled_graph = None


def _get_graph():
    global _compiled_graph
    if _compiled_graph is None:
        _compiled_graph = _build_graph().compile()
    return _compiled_graph


async def process_trip_planning_request(
    user_message: str,
    db_spots: list[dict] | None = None,
) -> AgentResponse:
    from Backend.config.db_config import AsyncSessionLocal

    if db_spots is None:
        async with AsyncSessionLocal() as db:
            db_spots = await get_all_spot_whitelist(db)

    graph = _get_graph()
    initial_state: AgentState = {
        "user_message": user_message,
        "db_spots": db_spots,
        "candidate_context": "",
        "is_trip_plan": False,
        "draft_json": "",
        "draft": None,
        "validated_draft": None,
        "warnings": [],
        "response": None,
    }

    final_state = await graph.ainvoke(initial_state)
    return final_state["response"]


# ── Navigation LangGraph Nodes ──

async def detect_nav_spot_node(state: NavigateState) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    current = state.get("current_spot_name") or "无"
    spot_list = _build_spot_list_string(state["db_spots"])
    prompt = NAV_SPOT_DETECTION_PROMPT.format(
        current_spot_name=current,
        spot_list=spot_list,
    )
    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content=state["user_message"]),
    ]
    try:
        llm = _build_llm()
        response = await asyncio.wait_for(
            llm.ainvoke(messages),
            timeout=LLM_TIMEOUT_SECONDS + LLM_REQUEST_TIMEOUT_BUFFER_SECONDS,
        )
        parsed = json.loads(_strip_code_fence(response.content))
        spot_id = parsed.get("spotId")
        spot_name = parsed.get("spotName")
        if spot_id is None or spot_name is None:
            return {"error": "无法识别目标景区，请在描述中包含景区名称，或先在地图上选择景区。"}
        return {"target_spot_id": int(spot_id), "target_spot_name": str(spot_name)}
    except AgentConfigurationError:
        raise
    except TimeoutError as exc:
        raise AgentProviderError("导航识别服务响应超时，请稍后再试。") from exc
    except Exception as exc:
        logger.error("Nav spot detection failed", exc_info=True)
        raise AgentProviderError("导航识别服务暂时不可用，请稍后再试。") from exc


def check_nav_spot_node(state: NavigateState) -> Literal["load_points", "build_nav_error"]:
    return "load_points" if state.get("target_spot_id") is not None else "build_nav_error"


def load_nav_points_node(state: NavigateState) -> dict:
    spot_id = state["target_spot_id"]
    points = get_internal_point_whitelist(spot_id)
    return {"internal_points": points}


async def parse_nav_route_node(state: NavigateState) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    points_str = _build_internal_points_string(state["internal_points"])
    prompt = NAV_ROUTE_PARSING_PROMPT.format(
        spot_name=state["target_spot_name"],
        internal_points_list=points_str,
    )
    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content=state["user_message"]),
    ]
    try:
        llm = _build_llm()
        response = await asyncio.wait_for(
            llm.ainvoke(messages),
            timeout=LLM_TIMEOUT_SECONDS + LLM_REQUEST_TIMEOUT_BUFFER_SECONDS,
        )
        raw = _strip_code_fence(response.content)
        return {"route_json": raw}
    except AgentConfigurationError:
        raise
    except TimeoutError as exc:
        raise AgentProviderError("导航识别服务响应超时，请稍后再试。") from exc
    except Exception as exc:
        logger.error("Nav route parsing failed", exc_info=True)
        raise AgentProviderError("导航识别服务暂时不可用，请稍后再试。") from exc


MAX_NAV_WAYPOINTS = 5


def _parse_route_json(raw: str) -> Optional[dict]:
    try:
        return json.loads(raw)
    except Exception:
        return None


def _validate_nav_route(route: dict, valid_points: list[dict]) -> tuple[Optional[dict], list[str]]:
    valid_ids = {p["id"] for p in valid_points}
    valid_map = {p["id"]: p["name"] for p in valid_points}
    warnings: list[str] = []

    destination = route.get("destination")
    if not destination or not isinstance(destination, dict):
        return None, ["未识别到终点"]

    dest_id = destination.get("id")
    if dest_id is None or dest_id not in valid_ids:
        dest_name = destination.get("name", "未知")
        return None, [f"终点 \"{dest_name}\" 不在该景区范围内"]

    origin = route.get("origin")
    origin_valid = None
    if origin and isinstance(origin, dict):
        origin_id = origin.get("id")
        if origin_id is not None:
            if origin_id in valid_ids:
                origin_valid = {"id": origin_id, "name": valid_map[origin_id]}
            else:
                origin_name = origin.get("name", "未知")
                warnings.append(f"起点 \"{origin_name}\" 不在该景区范围内，已忽略")

    waypoints_raw = route.get("waypoints", [])
    if not isinstance(waypoints_raw, list):
        waypoints_raw = []

    valid_waypoints: list[dict] = []
    for wp in waypoints_raw:
        if not isinstance(wp, dict):
            continue
        wp_id = wp.get("id")
        if wp_id is not None and wp_id in valid_ids:
            valid_waypoints.append({"id": wp_id, "name": valid_map[wp_id]})
        else:
            wp_name = wp.get("name", "未知")
            warnings.append(f"途经点 \"{wp_name}\" 不在该景区范围内，已忽略")

    if len(valid_waypoints) > MAX_NAV_WAYPOINTS:
        return None, [f"途经点数量不能超过{MAX_NAV_WAYPOINTS}个"]

    seen_ids: set[int] = set()
    deduped_waypoints: list[dict] = []
    for wp in valid_waypoints:
        if wp["id"] not in seen_ids:
            seen_ids.add(wp["id"])
            deduped_waypoints.append(wp)

    result = {
        "origin": origin_valid,
        "destination": {"id": dest_id, "name": valid_map[dest_id]},
        "waypoints": deduped_waypoints,
    }
    return result, warnings


def validate_nav_route_node(state: NavigateState) -> dict:
    raw = state.get("route_json", "")
    route = _parse_route_json(raw)
    if route is None:
        return {"error": "无法解析导航路线，请尝试更具体的描述。"}

    validated, warnings = _validate_nav_route(route, state["internal_points"])
    if validated is None:
        return {"error": warnings[0] if warnings else "导航路线校验失败"}

    return {"validated_route": validated, "warnings": warnings}


def check_nav_validation_node(state: NavigateState) -> Literal["build_nav_response", "retry_nav_correction", "build_nav_error"]:
    if state.get("error"):
        return "build_nav_error"
    if state.get("warnings"):
        return "retry_nav_correction"
    return "build_nav_response"


async def retry_nav_correction_node(state: NavigateState) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    points_str = _build_internal_points_string(state["internal_points"])
    warnings_text = "\n".join(state.get("warnings", []))
    prompt = NAV_CORRECTION_PROMPT.format(
        warnings=warnings_text,
        user_message=state["user_message"],
        spot_name=state["target_spot_name"],
        internal_points_list=points_str,
    )
    messages = [
        SystemMessage(content=prompt),
        HumanMessage(content=state["user_message"]),
    ]
    try:
        llm = _build_llm()
        response = await asyncio.wait_for(
            llm.ainvoke(messages),
            timeout=LLM_TIMEOUT_SECONDS + LLM_REQUEST_TIMEOUT_BUFFER_SECONDS,
        )
        raw = _strip_code_fence(response.content)
        route = _parse_route_json(raw)
        if route is None:
            return {"error": "纠错后仍无法解析路线，请尝试更具体的描述。"}

        validated, new_warnings = _validate_nav_route(route, state["internal_points"])
        if validated is None:
            return {"error": new_warnings[0] if new_warnings else "纠错后路线仍无效"}

        return {"validated_route": validated, "warnings": []}
    except AgentConfigurationError:
        raise
    except TimeoutError as exc:
        raise AgentProviderError("导航识别服务响应超时，请稍后再试。") from exc
    except Exception as exc:
        logger.error("Nav correction failed", exc_info=True)
        raise AgentProviderError("导航识别服务暂时不可用，请稍后再试。") from exc


def build_nav_response_node(state: NavigateState) -> dict:
    validated = state.get("validated_route")
    if validated is None:
        return {"response": {"error": "无法生成有效导航路线"}}

    return {
        "response": {
            "spotId": state["target_spot_id"],
            "spotName": state["target_spot_name"],
            "origin": validated.get("origin"),
            "destination": validated["destination"],
            "waypoints": validated.get("waypoints", []),
        }
    }


def build_nav_error_node(state: NavigateState) -> dict:
    error_msg = state.get("error", "导航识别失败")
    return {"response": {"error": error_msg}}


# ── Build Navigate LangGraph ──

_navigate_graph = None


def _build_navigate_graph():
    from langgraph.graph import END, StateGraph

    graph = StateGraph(NavigateState)

    graph.add_node("detect_spot", detect_nav_spot_node)
    graph.add_node("load_points", load_nav_points_node)
    graph.add_node("parse_route", parse_nav_route_node)
    graph.add_node("validate", validate_nav_route_node)
    graph.add_node("retry_correction", retry_nav_correction_node)
    graph.add_node("build_response", build_nav_response_node)
    graph.add_node("build_error", build_nav_error_node)

    graph.set_entry_point("detect_spot")
    graph.add_conditional_edges("detect_spot", check_nav_spot_node, {
        "load_points": "load_points",
        "build_nav_error": "build_error",
    })
    graph.add_edge("load_points", "parse_route")
    graph.add_edge("parse_route", "validate")
    graph.add_conditional_edges("validate", check_nav_validation_node, {
        "build_nav_response": "build_response",
        "retry_nav_correction": "retry_correction",
        "build_nav_error": "build_error",
    })
    graph.add_edge("retry_correction", "build_response")
    graph.add_edge("build_response", END)
    graph.add_edge("build_error", END)

    return graph


def _get_navigate_graph():
    global _navigate_graph
    if _navigate_graph is None:
        _navigate_graph = _build_navigate_graph().compile()
    return _navigate_graph


async def process_navigate_request(
    message: str,
    current_spot_name: Optional[str] = None,
) -> dict:
    from Backend.config.db_config import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        db_spots = await get_all_spot_whitelist(db)

    graph = _get_navigate_graph()
    initial_state: NavigateState = {
        "user_message": message,
        "current_spot_name": current_spot_name,
        "db_spots": db_spots,
        "target_spot_id": None,
        "target_spot_name": None,
        "internal_points": [],
        "route_json": "",
        "route": None,
        "validated_route": None,
        "warnings": [],
        "error": None,
        "response": None,
    }

    final_state = await graph.ainvoke(initial_state)
    response = final_state["response"]

    if "error" in response:
        raise AgentInputError(response["error"])

    from pydantic import BaseModel

    class NavigateResult(BaseModel):
        spotId: int
        spotName: str
        origin: Optional[dict] = None
        destination: dict
        waypoints: list[dict]

    return NavigateResult(**response)


async def transcribe_agent_audio(
    audio_base64: str,
    mime_type: str,
    duration_ms: int,
) -> str:
    from openai import APIConnectionError, APIStatusError, APITimeoutError

    if duration_ms <= 0 or duration_ms > 15000:
        raise AgentInputError("语音时长超出限制。")
    if not mime_type.strip():
        raise AgentInputError("语音类型不能为空。")

    audio_bytes = _decode_audio_base64(audio_base64)
    if not audio_bytes:
        raise AgentInputError("语音内容不能为空。")

    converted_bytes, converted_mime = _convert_to_supported_format(audio_bytes, mime_type)
    data_uri = f"data:{converted_mime};base64,{base64.b64encode(converted_bytes).decode('ascii')}"

    logger.info("Transcribing audio: model=%s, mime=%s, data_uri_prefix=%s", AUDIO_MODEL, converted_mime, data_uri[:60])
    client = _build_audio_client()
    try:
        response = await client.chat.completions.create(
            model=AUDIO_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_audio",
                            "input_audio": {
                                "data": data_uri,
                            },
                        },
                        {
                            "type": "text",
                            "text": "请将上述语音内容逐字转录为文字，只输出转录结果，不要添加任何解释或标点以外的额外内容。",
                        },
                    ],
                },
            ],
            max_tokens=1024,
            timeout=LLM_TIMEOUT_SECONDS + LLM_REQUEST_TIMEOUT_BUFFER_SECONDS,
        )
    except APITimeoutError as exc:
        logger.error("LLM transcription timed out", exc_info=True)
        raise AgentProviderError("语音识别服务响应超时，请稍后再试。") from exc
    except (APIConnectionError, APIStatusError) as exc:
        logger.error("LLM transcription request failed", exc_info=True)
        raise AgentProviderError("语音识别服务暂时不可用，请稍后再试。") from exc
    except Exception as exc:
        logger.error("LLM transcription failed", exc_info=True)
        raise AgentProviderError("语音识别服务暂时不可用，请稍后再试。") from exc
    finally:
        await client.close()

    transcript_text = (response.choices[0].message.content or "").strip()
    if not transcript_text:
        raise AgentProviderError("语音识别失败，请稍后再试。")
    return transcript_text
