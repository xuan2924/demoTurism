# Navigation Agent Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 让用户在导航页用自然语言描述目的地，AI 识别后直接填充景点选择和起终途经点。

**Architecture:** 复用现有 agent 服务，在 agent_service.py 中新增导航专用 LangGraph 流程（6 节点：detect_spot → load_points → parse_route → validate → retry_correction → build_response）。前端在 NavigationBottomDock 发送事件，outdoor.vue 处理并填充。

**Tech Stack:** FastAPI, LangGraph, LangChain ChatOpenAI, Pydantic, Vue 3 (uni-app)

**Spec:** `Docs/superpowers/specs/2026-06-01-navigation-agent-design.md`

---

## File Structure

| File | Responsibility |
|------|---------------|
| `Backend/routers/agent.py` | 新增 NavigatePlanReq/Resp 模型 + POST 端点 |
| `Backend/services/agent_service.py` | 新增 NavigateState + 6 个 LangGraph 节点 + 入口函数 |
| `Backend/test/test_agent_api.py` | 新增 navigate 端点测试 |
| `Frontend/src/utils/agent-api.ts` | 新增 NavigatePlanResult + requestAgentNavigate |
| `Frontend/src/components/navigation/NavigationBottomDock.vue` | 发送按钮 emit ai-navigate |
| `Frontend/src/pages/navigation/outdoor.vue` | 处理 ai-navigate 事件，调用 API，填充结果 |

---

### Task 1: Backend - Add Navigate Data Models and Endpoint to agent.py

**Files:**
- Modify: `Backend/routers/agent.py`

- [ ] **Step 1: Add NavigatePlanReq, NavigatePoint, NavigatePlanResp models**

Add these Pydantic models after the existing `AgentTranscribeResp` class (around line 57):

```python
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
```

- [ ] **Step 2: Add POST /api/agent/navigate endpoint**

Add the endpoint after the existing `transcribe_audio` endpoint (around line 105). Import `process_navigate_request` from the service module:

```python
from Backend.services.agent_service import (
    AgentConfigurationError,
    AgentInputError,
    AgentProviderError,
    process_navigate_request,
    process_trip_planning_request,
    transcribe_agent_audio,
)
```

Endpoint implementation:

```python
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
        raise HTTPException(status_code=502, detail="导航识别服务异常，请稍后再试。") from exc

    return success_response(data=result.model_dump())
```

- [ ] **Step 3: Verify the file compiles**

Run: `python -c "from Backend.routers.agent import router; print('OK')"`
Expected: OK

- [ ] **Step 4: Commit**

```bash
git add Backend/routers/agent.py
git commit -m "feat(agent): add navigate endpoint data models and route"
```

---

### Task 2: Backend - Add Navigation LangGraph Flow to agent_service.py

**Files:**
- Modify: `Backend/services/agent_service.py`

- [ ] **Step 1: Add NavigateState TypedDict**

Add after the existing `AgentState` class (around line 84):

```python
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
```

- [ ] **Step 2: Add navigation prompts**

Add after the existing `PLANNING_SYSTEM_PROMPT` (around line 126):

```python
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
```

- [ ] **Step 3: Add helper to build spot list string**

Add after the prompts:

```python
def _build_spot_list_string(db_spots: list[dict]) -> str:
    return "\n".join(f'{s["id"]}: {s["name"]}' for s in db_spots)


def _build_internal_points_string(points: list[dict]) -> str:
    return "\n".join(f'{p["id"]}: {p["name"]}' for p in points)
```

- [ ] **Step 4: Add detect_nav_spot_node**

```python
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
```

- [ ] **Step 5: Add check_nav_spot_node (conditional edge)**

```python
def check_nav_spot_node(state: NavigateState) -> Literal["load_points", "build_nav_error"]:
    return "load_points" if state.get("target_spot_id") is not None else "build_nav_error"
```

- [ ] **Step 6: Add load_nav_points_node (pure logic)**

```python
def load_nav_points_node(state: NavigateState) -> dict:
    spot_id = state["target_spot_id"]
    points = get_internal_point_whitelist(spot_id)
    return {"internal_points": points}
```

- [ ] **Step 7: Add parse_nav_route_node**

```python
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
```

- [ ] **Step 8: Add validate_nav_route_node (pure logic)**

```python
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
```

- [ ] **Step 9: Add check_nav_validation_node (conditional edge)**

```python
def check_nav_validation_node(state: NavigateState) -> Literal["build_nav_response", "retry_nav_correction", "build_nav_error"]:
    if state.get("error"):
        return "build_nav_error"
    if state.get("warnings"):
        return "retry_nav_correction"
    return "build_nav_response"
```

- [ ] **Step 10: Add retry_nav_correction_node**

```python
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
```

- [ ] **Step 11: Add build_nav_response_node and build_nav_error_node**

```python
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
```

- [ ] **Step 12: Add navigate graph builder and entry function**

Add after the existing `_get_graph()` function:

```python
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
```

- [ ] **Step 13: Verify the file compiles**

Run: `python -c "from Backend.services.agent_service import process_navigate_request; print('OK')"`
Expected: OK

- [ ] **Step 14: Commit**

```bash
git add Backend/services/agent_service.py
git commit -m "feat(agent): add navigation LangGraph flow with 6 nodes"
```

---

### Task 3: Backend - Tests for Navigate Endpoint

**Files:**
- Modify: `Backend/test/test_agent_api.py`

- [ ] **Step 1: Add test for successful navigate**

Add at the end of the file:

```python
@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_success(mock_navigate):
    mock_navigate.return_value = SimpleNamespace(
        model_dump=lambda: {
            "spotId": 3,
            "spotName": "故宫",
            "origin": {"id": 123456, "name": "午门"},
            "destination": {"id": 789012, "name": "御花园"},
            "waypoints": [{"id": 345678, "name": "太和殿"}],
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={
            "message": "从午门到御花园，途经太和殿",
            "currentSpotName": "故宫",
        })
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 200
    data = body["data"]
    assert data["spotId"] == 3
    assert data["spotName"] == "故宫"
    assert data["origin"]["name"] == "午门"
    assert data["destination"]["name"] == "御花园"
    assert len(data["waypoints"]) == 1
```

- [ ] **Step 2: Add test for navigate with no current spot**

```python
@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_without_current_spot(mock_navigate):
    mock_navigate.return_value = SimpleNamespace(
        model_dump=lambda: {
            "spotId": 3,
            "spotName": "故宫",
            "origin": None,
            "destination": {"id": 789012, "name": "御花园"},
            "waypoints": [],
        }
    )

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": "去御花园"})
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["origin"] is None
    assert data["destination"]["name"] == "御花园"
```

- [ ] **Step 3: Add test for navigate input error**

```python
@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_input_error(mock_navigate):
    mock_navigate.side_effect = AgentInputError("无法识别目标景区")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": "随便逛逛"})
    assert resp.status_code == 400
    assert "无法识别" in resp.json()["message"]
```

- [ ] **Step 4: Add test for navigate empty message**

```python
@pytest.mark.asyncio
async def test_navigate_empty_message():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": ""})
    assert resp.status_code == 400
```

- [ ] **Step 5: Add test for navigate configuration error**

```python
@pytest.mark.asyncio
@patch("Backend.routers.agent.process_navigate_request")
async def test_navigate_configuration_error(mock_navigate):
    mock_navigate.side_effect = AgentConfigurationError("Missing credentials")

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post("/api/agent/navigate", json={"message": "去故宫"})
    assert resp.status_code == 502
    assert "模型配置" in resp.json()["message"]
```

- [ ] **Step 6: Run all tests**

Run: `cd d:\Code\trip && python -m pytest Backend/test/test_agent_api.py -v`
Expected: All tests pass (existing + new)

- [ ] **Step 7: Commit**

```bash
git add Backend/test/test_agent_api.py
git commit -m "test(agent): add navigate endpoint tests"
```

---

### Task 4: Frontend - Add requestAgentNavigate to agent-api.ts

**Files:**
- Modify: `Frontend/src/utils/agent-api.ts`

- [ ] **Step 1: Add NavigatePlanResult interface**

Add after the existing `AgentTranscriptionResult` interface (around line 33):

```typescript
export interface NavigatePlanResult {
  spotId: number
  spotName: string
  origin: { id: number; name: string } | null
  destination: { id: number; name: string }
  waypoints: { id: number; name: string }[]
}
```

- [ ] **Step 2: Add requestAgentNavigate function**

Add after the existing `requestAgentTranscription` function (around line 78):

```typescript
export async function requestAgentNavigate(payload: {
  message: string
  currentSpotName?: string
}): Promise<NavigatePlanResult> {
  const token = getAuthToken()
  const res = await new Promise<ApiResponse<NavigatePlanResult>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/agent/navigate'),
      method: 'POST',
      data: payload,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: token } : {}),
      },
      success: (response) => resolve(response.data as ApiResponse<NavigatePlanResult>),
      fail: () => reject(new Error('网络请求失败')),
    })
  })
  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '导航识别请求失败')
  }
  return res.data
}
```

- [ ] **Step 3: Verify TypeScript compiles**

Run: `cd d:\Code\trip\Frontend && npx vue-tsc --noEmit --skipLibCheck 2>&1 | head -20`
Expected: No errors in agent-api.ts

- [ ] **Step 4: Commit**

```bash
git add Frontend/src/utils/agent-api.ts
git commit -m "feat(agent-api): add requestAgentNavigate function"
```

---

### Task 5: Frontend - Wire Up NavigationBottomDock.vue Send Button

**Files:**
- Modify: `Frontend/src/components/navigation/NavigationBottomDock.vue`

- [ ] **Step 1: Add ai-navigate emit to defineEmits**

Modify the `defineEmits` (around line 12) to add the new event:

```typescript
const emit = defineEmits<{
  (event: 'tab-click', url: string): void
  (event: 'ai-navigate', message: string): void
}>()
```

- [ ] **Step 2: Add handleSend function**

Add after the `handleVoiceClick` function (around line 51):

```typescript
function handleSend() {
  const text = draftText.value.trim()
  if (!text) return
  emit('ai-navigate', text)
  draftText.value = ''
  isExpanded.value = false
}
```

- [ ] **Step 3: Wire send button click to handleSend**

In the template, find the send button (around line 92-94) and add `@click="handleSend"`:

```html
<view class="round-btn round-btn-solid" @click="handleSend">
  <image class="round-svg" src="/static/icons/send.svg" mode="aspectFit" />
</view>
```

- [ ] **Step 4: Commit**

```bash
git add Frontend/src/components/navigation/NavigationBottomDock.vue
git commit -m "feat(nav-dock): wire send button to emit ai-navigate event"
```

---

### Task 6: Frontend - Handle AI Navigate in outdoor.vue

**Files:**
- Modify: `Frontend/src/pages/navigation/outdoor.vue`

- [ ] **Step 1: Import requestAgentNavigate**

Add to the imports section (around line 98):

```typescript
import { requestAgentNavigate } from '../../utils/agent-api'
```

- [ ] **Step 2: Add ai-navigate event handler on NavigationBottomDock**

In the template, find the `NavigationBottomDock` component (around line 61-65) and add the event handler:

```html
<NavigationBottomDock
  active-key="navigation"
  :tabs="navigationTabs"
  @tab-click="goTab"
  @ai-navigate="handleAiNavigate"
/>
```

- [ ] **Step 3: Add handleAiNavigate function**

Add after the `switchStrategy` function (around line 536). This is the core logic:

```typescript
async function handleAiNavigate(message: string) {
  if (!message.trim()) return

  try {
    uni.showLoading({ title: 'AI 识别中...' })
    const result = await requestAgentNavigate({
      message: message.trim(),
      currentSpotName: selectedSpotName.value || undefined,
    })

    // Update major spot if changed
    if (result.spotName !== selectedSpotName.value) {
      selectedSpotName.value = result.spotName
      uni.setStorageSync('selectedSpot', result.spotName)
      // #ifdef H5 || APP-PLUS
      await loadSpotOsm(result.spotName)
      // #endif
    }

    // Build points array
    const newPoints: RoutePoint[] = []

    // Origin
    if (result.origin) {
      newPoints.push({
        id: result.origin.id,
        name: result.origin.name,
        closable: false,
        role: 'origin',
      })
    } else {
      newPoints.push({ name: '选择起点', closable: false, role: 'origin' })
    }

    // Waypoints
    result.waypoints.forEach((wp, index) => {
      newPoints.push({
        id: wp.id,
        name: wp.name,
        closable: true,
        role: 'waypoint',
        index,
      })
    })

    // Destination
    newPoints.push({
      id: result.destination.id,
      name: result.destination.name,
      closable: false,
      role: 'destination',
    })

    points.value = newPoints
    idToName.value = new Map(
      newPoints.filter((p) => p.id).map((p) => [p.id!, p.name]),
    )

    uni.hideLoading()

    // Auto-calculate route if endpoints are ready
    if (hasReadyEndpoints()) {
      await calculateRoute()
    }
  } catch (error) {
    uni.hideLoading()
    uni.showModal({
      title: '识别失败',
      content: error instanceof Error ? error.message : '无法识别目的地，请重试',
      showCancel: false,
    })
  }
}
```

- [ ] **Step 4: Verify TypeScript compiles**

Run: `cd d:\Code\trip\Frontend && npx vue-tsc --noEmit --skipLibCheck 2>&1 | head -20`
Expected: No errors in outdoor.vue

- [ ] **Step 5: Commit**

```bash
git add Frontend/src/pages/navigation/outdoor.vue
git commit -m "feat(nav): handle ai-navigate event and fill route points"
```

---

### Task 7: Integration Verification

- [ ] **Step 1: Run all backend tests**

Run: `cd d:\Code\trip && python -m pytest Backend/test/test_agent_api.py -v`
Expected: All tests pass

- [ ] **Step 2: Run frontend type check**

Run: `cd d:\Code\trip\Frontend && npx vue-tsc --noEmit --skipLibCheck`
Expected: No errors

- [ ] **Step 3: Manual verification scenarios**

Test each scenario from the spec verification checklist:
1. 输入"从午门到御花园" → 填充起点=午门，终点=御花园
2. 输入"去御花园"（不提景区）→ 使用当前景区，填充终点=御花园
3. 输入"从XXX到御花园"（XXX不存在）→ 弹窗报错
4. 输入含 6 个途经点 → 弹窗"途经点数量不能超过5个"
5. 语音输入 → 复用现有 voice input，正常工作

- [ ] **Step 4: Final commit with all verification**

```bash
git add -A
git commit -m "feat: navigation agent - AI natural language route filling"
```
