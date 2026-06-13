# 日记结语单视频实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a single outro `mp4` upload flow to diary creation and play that video in diary detail without changing the rest of the diary media model.

**Architecture:** Extend the page-level travel note model with an optional `outroVideo` field, add a dedicated backend upload endpoint plus file storage directory for videos, and thread the value through the existing publish/detail flow. Keep validation minimal: frontend enforces `mp4`, `<=15s`, `<=100MB`; backend enforces login, `mp4`, and `<=100MB`.

**Tech Stack:** Vue 3 + uni-app, FastAPI, SQLAlchemy, pytest, existing uni-app upload APIs

---

## 文件结构

- Modify: `D:\Code\trip\Backend\model\travel_note.py`
- Modify: `D:\Code\trip\Database\schema.sql`
- Create: `D:\Code\trip\Database\migrations\2026-06-13-travel-note-outro-video.sql`
- Modify: `D:\Code\trip\Backend\main.py`
- Modify: `D:\Code\trip\Backend\routers\travel_notes.py`
- Modify: `D:\Code\trip\Backend\crud\travel_notes.py`
- Create: `D:\Code\trip\Backend\utils\travel_note_videos.py`
- Modify: `D:\Code\trip\Backend\test\test_travel_notes_api.py`
- Modify: `D:\Code\trip\Frontend\src\utils\diary-note.ts`
- Modify: `D:\Code\trip\Frontend\src\composables\useDiaryEditor.ts`
- Modify: `D:\Code\trip\Frontend\src\components\diary\DiaryOutroBlock.vue`
- Modify: `D:\Code\trip\Frontend\src\pages\diary\editor.vue`
- Modify: `D:\Code\trip\Frontend\src\pages\diary\detail.vue`
- Create: `D:\Code\trip\Frontend\tests\diary-video-validation.test.mjs`

## 成功标准

- 发布请求可携带 `outroVideo`
- 详情接口返回 `outroVideo`
- 视频上传接口可返回 `/comment-video/*.mp4`
- 前端在结语区只允许保留 1 个有效 `mp4`
- 详情页结语区可播放视频
- 现有无视频日记链路保持不变

## 任务 1：先补后端失败测试

**Files:**
- Modify: `D:\Code\trip\Backend\test\test_travel_notes_api.py`

- [ ] **Step 1: Write the failing tests for video upload and travel note payload support**

Add tests covering:

```python
@pytest.mark.asyncio
async def test_upload_travel_note_video_returns_mp4_url():
    ...

@pytest.mark.asyncio
async def test_upload_travel_note_video_rejects_non_mp4():
    ...

@pytest.mark.asyncio
async def test_create_travel_note_accepts_outro_video():
    ...

@pytest.mark.asyncio
async def test_get_travel_note_detail_returns_outro_video():
    ...
```

- [ ] **Step 2: Run backend tests to verify they fail for the expected missing behavior**

Run:

```powershell
pytest Backend/test/test_travel_notes_api.py -q
```

Expected:
- upload video route missing or returns wrong behavior
- `outroVideo` assertions fail because payload/serialization does not support it yet

- [ ] **Step 3: Implement minimal backend support**

Implement:

```python
# TravelNote model
outro_video: Mapped[str | None] = mapped_column(String(255), nullable=True, default=None)
```

```python
# upload route
@router.post("/api/travel-notes/videos")
async def upload_travel_note_video(...):
    ...
```

```python
# serializer
"outroVideo": note.outro_video or ""
```

- [ ] **Step 4: Run backend tests to verify they pass**

Run:

```powershell
pytest Backend/test/test_travel_notes_api.py -q
```

Expected:
- all travel note API tests pass

## 任务 2：补前端视频校验失败测试

**Files:**
- Create: `D:\Code\trip\Frontend\tests\diary-video-validation.test.mjs`
- Modify: `D:\Code\trip\Frontend\src\utils\diary-note.ts`

- [ ] **Step 1: Write the failing frontend validation tests**

Cover a pure helper API like:

```javascript
import {
  validateDiaryOutroVideoSelection,
  shouldUploadDiaryVideo,
} from '../src/utils/diary-note.ts'
```

Test cases:

```javascript
assert.equal(validateDiaryOutroVideoSelection({ path: 'demo.mp4', size: 10 }).valid, false)
assert.equal(validateDiaryOutroVideoSelection({ path: 'demo.mov', size: 10, durationSeconds: 5 }).valid, false)
assert.equal(validateDiaryOutroVideoSelection({ path: 'demo.mp4', size: 101 * 1024 * 1024, durationSeconds: 5 }).valid, false)
assert.equal(validateDiaryOutroVideoSelection({ path: 'demo.mp4', size: 10, durationSeconds: 16 }).valid, false)
assert.equal(validateDiaryOutroVideoSelection({ path: 'demo.mp4', size: 10, durationSeconds: 10 }).valid, true)
```

- [ ] **Step 2: Run the frontend test to verify it fails**

Run:

```powershell
node Frontend/tests/diary-video-validation.test.mjs
```

Expected:
- import or assertions fail because helper functions do not exist yet

- [ ] **Step 3: Implement minimal frontend helper support**

Add helper functions that:

```ts
export function validateDiaryOutroVideoSelection(input: {
  path: string
  sizeBytes: number
  durationSeconds: number
  mimeType?: string
}): { valid: boolean; message: string }
```

and:

```ts
export function shouldUploadDiaryVideo(path: string): boolean
```

- [ ] **Step 4: Run the frontend test to verify it passes**

Run:

```powershell
node Frontend/tests/diary-video-validation.test.mjs
```

Expected:
- `diary video validation tests passed`

## 任务 3：接通前端写日记页与发布链路

**Files:**
- Modify: `D:\Code\trip\Frontend\src\utils\diary-note.ts`
- Modify: `D:\Code\trip\Frontend\src\composables\useDiaryEditor.ts`
- Modify: `D:\Code\trip\Frontend\src\components\diary\DiaryOutroBlock.vue`
- Modify: `D:\Code\trip\Frontend\src\pages\diary\editor.vue`

- [ ] **Step 1: Extend draft/detail models with `outroVideo`**

Add:

```ts
export interface TravelNoteDraft {
  title: string
  coverImage: string
  intro: string
  outro: string
  outroVideo: string
  reviews: SpotReviewDraft[]
}
```

- [ ] **Step 2: Upload video during publish only when needed**

Add a dedicated uploader:

```ts
async function uploadDiaryVideo(filePath: string): Promise<string> {
  ...
}
```

and include it in draft asset upload.

- [ ] **Step 3: Add editor actions for choose/remove video**

Use:

```ts
uni.chooseVideo({
  compressed: true,
  sourceType: ['album', 'camera'],
  success: (res) => { ... }
})
```

- [ ] **Step 4: Render the outro video card in the editor**

Support:
- empty state upload CTA
- existing video preview/player
- delete action

- [ ] **Step 5: Verify the frontend still builds**

Run:

```powershell
npm run build:h5
```

Expected:
- build completes without type or template errors

## 任务 4：接通详情页播放

**Files:**
- Modify: `D:\Code\trip\Frontend\src\utils\diary-note.ts`
- Modify: `D:\Code\trip\Frontend\src\pages\diary\detail.vue`

- [ ] **Step 1: Map `outroVideo` from API and preview draft**

Ensure detail model always exposes:

```ts
outroVideo: resolveDiaryMediaUrl(note.outroVideo ?? '')
```

- [ ] **Step 2: Render a native video block in the outro section**

Show only when:

```vue
<view v-if="note.outroVideo" class="ending-video-block">
  <video :src="note.outroVideo" controls />
</view>
```

- [ ] **Step 3: Verify the no-video path still works**

Run:

```powershell
npm run build:h5
```

Expected:
- build still passes
- no conditional rendering errors

## 任务 5：收尾与验证

**Files:**
- Review only

- [ ] **Step 1: Run targeted backend tests**

Run:

```powershell
pytest Backend/test/test_travel_notes_api.py -q
```

Expected:
- pass

- [ ] **Step 2: Run targeted frontend tests**

Run:

```powershell
node Frontend/tests/diary-video-validation.test.mjs
```

Expected:
- pass

- [ ] **Step 3: Run frontend build**

Run:

```powershell
npm run build:h5
```

Expected:
- pass

- [ ] **Step 4: Inspect git diff for scope control**

Run:

```powershell
git diff -- Backend Frontend Database Docs/plans
```

Expected:
- only diary outro video related changes

## 验证清单

- Task 1 -> verify upload video route rejects unsupported files and travel note APIs now carry `outroVideo`
- Task 2 -> verify frontend helper rejects invalid `mp4` selections before UI writes state
- Task 3 -> verify editor can hold and publish exactly one outro video
- Task 4 -> verify detail page only renders the player when a video exists
- Task 5 -> verify backend tests, frontend tests, and build all pass

## 任务 6：补结语视频生成中的占位弹窗

**Files:**
- Modify: `D:\Code\trip\Frontend\src\components\diary\DiaryOutroBlock.vue`
- Create: `D:\Code\trip\Frontend\src\components\diary\DiaryOutroVideoGeneratingDialog.vue`
- Modify: `D:\Code\trip\Frontend\src\pages\diary\editor.vue`

- [ ] **Step 1: Expose an explicit click event from the outro video header button**

Keep `DiaryOutroBlock` presentational and emit:

```ts
'generate-ai-video': []
```

- [ ] **Step 2: Add a dedicated generating dialog component**

Render a fixed overlay with:
- title: `生成视频中`
- countdown / 3-minute expectation copy
- top-right close button
- looping spinner animation

- [ ] **Step 3: Keep the timer state in the editor page**

Add page-level state and actions:

```ts
function openOutroVideoGeneratingDialog() { ... }
function closeOutroVideoGeneratingDialog() { ... }
```

Behavior:
- click button -> open dialog
- if not closed manually -> auto close after 180 seconds
- if not closed manually and no outro video exists yet -> fill `/comment-video/1.mp4`
- page unload -> clear timer

- [ ] **Step 4: Verify the frontend still builds**

Run:

```powershell
npm run build:h5
```

Expected:
- build completes without template or type errors

## 交接说明

- 本计划按最小改动设计，不覆盖 Docker
- 若后续需要补强，优先顺序是：
  1. 后端补 15 秒强校验
  2. 删除游记时清理视频文件
  3. 历史游记编辑/替换视频
