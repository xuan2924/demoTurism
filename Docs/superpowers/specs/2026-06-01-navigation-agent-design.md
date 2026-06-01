# Navigation Agent Design Spec

**Date:** 2026-06-01
**Status:** Draft
**Goal:** 让用户在导航页用自然语言描述目的地，AI 识别后直接填充景点选择和起终途经点。

---

## 1. Overview

用户在导航页底部的 AI 输入栏输入自然语言（如"从故宫大门到御花园，途经太和殿"），系统识别后直接填充导航面板的景点和起终途经点。

### Core Decisions

- **交互方式**：直接填充，无需确认卡片
- **默认大景点**：用户未提及时使用当前已选景区
- **后端架构**：复用现有 agent 服务，新增导航专用 LangGraph 流程
- **错误处理**：弹窗报错，允许 LLM 轻度纠错（模糊匹配近似名称）
- **途经点限制**：Prompt 中不限制个数，validate 节点校验超限直接报错

---

## 2. Data Flow

```
用户输入 "从故宫大门到御花园，途经太和殿"
    ↓
前端 POST /api/agent/navigate { message, currentSpotName? }
    ↓
后端 LangGraph 流程：
  1. detect_spot → LLM 识别大景点（用大景点白名单 + currentSpotName 兜底）
  2. load_internal_points → 加载该景区的小景点列表
  3. parse_route → LLM 解析起终途经点（用小景点列表匹配，允许模糊匹配）
  4. validate → 校验 ID 有效性 + waypoints ≤ 5 + 无重复
  5. retry_correction → 如有无效项，带错误信息重试 LLM 一次
  6. build_response → 返回结构化结果或错误
    ↓
前端收到结果：
  - 成功：填充 selectedSpotName + points 数组，自动计算路线
  - 失败：弹窗报错
```

---

## 3. API Design

### Request

`POST /api/agent/navigate`

```json
{
  "message": "从故宫大门到御花园，途经太和殿",
  "currentSpotName": "故宫"
}
```

- `message`: 1-240 字符，必填
- `currentSpotName`: 可选，当前已选景区名

### Success Response

```json
{
  "code": 200,
  "data": {
    "spotId": 3,
    "spotName": "故宫",
    "origin": { "id": 123456, "name": "午门" },
    "destination": { "id": 789012, "name": "御花园" },
    "waypoints": [{ "id": 345678, "name": "太和殿" }]
  }
}
```

### Error Response

```json
{
  "code": 400,
  "message": "景点\"XXX\"不在数据库中，请检查输入"
}
```

错误码映射：
- `AgentInputError` → 400
- `AgentConfigurationError` / `AgentProviderError` → 502
- 途经点超限 → 400

---

## 4. Backend Implementation

### 4.1 Files to Modify

| File | Change |
|------|--------|
| `Backend/routers/agent.py` | 新增 `POST /api/agent/navigate` 端点 |
| `Backend/services/agent_service.py` | 新增导航 LangGraph 流程 |

### 4.2 Data Models

```python
# Router (agent.py)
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

### 4.3 LangGraph State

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

### 4.4 Graph Nodes

**Node 1: detect_spot_node**
- LLM call with: user_message, current_spot_name, db_spots (大景点白名单)
- Output: target_spot_id, target_spot_name
- If no spot identified → set error, route to build_error_response

**Node 2: load_points_node** (pure logic, no LLM)
- Call `get_internal_point_whitelist(target_spot_id)`
- Output: internal_points

**Node 3: parse_route_node**
- LLM call with: user_message, internal_points, target_spot_name
- Output: route_json (raw JSON from LLM)

**Node 4: validate_route_node** (pure logic, no LLM)
- Validate destination is not null (required)
- Validate origin ID (if not null) exists in internal_points
- Validate destination ID exists in internal_points
- Validate waypoint IDs exist in internal_points
- Validate waypoints count ≤ 5
- Validate no duplicate IDs across origin/destination/waypoints
- All pass → validated_route
- Has invalid items → set warnings, route to retry_correction

**Node 5: retry_correction_node** (conditional, only if validation fails)
- LLM call with: user_message, internal_points, warnings (error details)
- Re-validate result
- Still invalid → set error

**Node 6: build_response_node**
- Success → return NavigatePlanResp
- Failure → return error message

### 4.5 Graph Flow

```
detect_spot → [spot_found?] → load_points → parse_route → validate
  ↓ (no spot)                                    ↓ (invalid)
build_error_response ←──────────────────── retry_correction → [valid?]
                                                      ↓ (still invalid)
                                               build_error_response
```

### 4.6 LLM Prompts

**Spot Detection Prompt:**
```
你是一个导航助手。从用户消息中识别用户想去的景区名称。
如果用户没有提到景区，使用默认景区：{current_spot_name}
如果两者都没有，返回 null。

景区列表（id: name）：
{spot_list}

只回复 JSON：{"spotId": <id>, "spotName": "<name>"} 或 {"spotId": null, "spotName": null}
```

**Route Parsing Prompt:**
```
你是一个导航助手。根据用户描述，从小景点候选列表中匹配起点、终点和途经点。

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
  "origin": {"id": <id>, "name": "<name>"} 或 null,
  "destination": {"id": <id>, "name": "<name>"} 或 null,
  "waypoints": [{"id": <id>, "name": "<name>"}]
}
```

**Correction Prompt (retry):**
```
上一次解析有错误，请重新解析。

错误信息：
{warnings}

用户原始描述：{user_message}
景区：{spot_name}
小景点列表（id: name）：
{internal_points_list}

请严格从候选列表中选择，不要使用不在列表中的景点。
只回复 JSON。
```

---

## 5. Frontend Implementation

### 5.1 Files to Modify

| File | Change |
|------|--------|
| `Frontend/src/components/navigation/NavigationBottomDock.vue` | 发送按钮 emit 事件 |
| `Frontend/src/pages/navigation/outdoor.vue` | 处理 AI 导航事件，调用 API，填充结果 |
| `Frontend/src/utils/agent-api.ts` | 新增 `requestAgentNavigate` 函数 |

### 5.2 NavigationBottomDock.vue Changes

- 发送按钮点击 → `emit('ai-navigate', draftText.value)`
- 清空输入框，收起展开状态

### 5.3 outdoor.vue Changes

新增 `handleAiNavigate(message)` 函数：

1. 调用 `requestAgentNavigate({ message, currentSpotName: selectedSpotName.value })`
2. 成功后：
   - 更新 `selectedSpotName`（如果变化）
   - 等待 `loadSpotOsm` 完成
   - 填充 `points` 数组：
     - origin 为 null → 保持默认 `{ name: '选择起点', closable: false, role: 'origin' }`
     - destination 为 null → 保持默认 `{ name: '选择终点', closable: false, role: 'destination' }`
     - waypoints → 逐个填充，带 id 和 name
   - 更新 `idToName` Map（只记录有 id 的点）
   - 起点和终点都有 id 时自动调用 `calculateRoute()`
3. 失败后：
   - `uni.showModal` 弹窗显示错误信息

### 5.4 agent-api.ts Changes

新增接口和函数：

```typescript
export interface NavigatePlanResult {
  spotId: number
  spotName: string
  origin: { id: number; name: string } | null
  destination: { id: number; name: string }
  waypoints: { id: number; name: string }[]
}

export async function requestAgentNavigate(payload: {
  message: string
  currentSpotName?: string
}): Promise<NavigatePlanResult>
```

---

## 6. Error Handling

| 场景 | 处理方式 |
|------|----------|
| 景点不在数据库 | 弹窗："景点"XXX"不在数据库中" |
| 小景点不在景区范围 | LLM 纠错重试，仍失败则弹窗 |
| 途经点 > 5 个 | 弹窗："途经点数量不能超过5个" |
| 起点/终点为 null | 仅填充有值的字段，缺失的保持默认"选择起点/终点" |
| LLM 超时/异常 | 弹窗："AI 识别服务暂时不可用" |
| 网络错误 | 弹窗："网络请求失败" |

---

## 7. Verification Checklist

- [ ] 用户输入"从故宫大门到御花园"，AI 正确识别景区和起终点
- [ ] 用户不提景区时，使用当前已选景区
- [ ] 用户提到不存在的景点，弹窗报错
- [ ] 途经点超过 5 个，弹窗报错
- [ ] 用户输入近似名称（如"太和殿"vs"太和殿（Hall of Supreme Harmony）"），LLM 能模糊匹配
- [ ] 填充后自动计算路线并在地图上显示
- [ ] 语音输入也能正常工作（复用现有 voice input）
- [ ] 大景点切换时正确重载 OSM 数据

---

## 8. Non-Goals

- 不支持多景区段导航（一次只处理一个景区）
- 不支持跨景区路线规划
- 不修改现有行程创建流程
- 不修改现有 agent plan 端点
