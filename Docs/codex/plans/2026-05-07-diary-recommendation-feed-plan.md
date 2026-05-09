# Diary Recommendation Feed Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `superpowers:subagent-driven-development` (recommended) or `superpowers:executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add recommended ordering, authenticated like gating, infinite 20-item paging, and pull-to-refresh behavior to the diary feed.

**Architecture:** Keep ranking on the backend so pagination is based on the same canonical order seen by every client. The public diary API stays anonymously accessible and uses optional authentication to switch ranking from popularity-only to personalized tag-match-first ordering. The frontend manages a local paged feed cache with dedupe, bottom append, and pull-refresh prepend, while preventing unauthenticated likes before any network call.

**Tech Stack:** FastAPI, SQLAlchemy async, MySQL JSON functions, pytest/httpx, uni-app Vue 3 SFC with `<script setup lang="ts">`.

---

## Scope

- Update API documentation before code changes.
- Backend public diary list sorting:
  - Logged in: sort by current user `tag` intersecting diary author's `User.tag` count descending.
  - Tie breaker 1: diary `likeCount` descending.
  - Tie breaker 2: `TravelNote.created_at desc`, then `TravelNote.id desc` for stable pagination.
  - Not logged in: sort by `likeCount desc`, then `created_at desc`, then `id desc`.
- Default public diary page size becomes `20`; still keep upper bound `50`.
- Frontend diary page loads batches of 20.
- Frontend diary page appends more items when scrolling to the bottom.
- Frontend diary page supports pull-down refresh by fetching the first 20 ranked items, patching existing overlapping cards, and prepending unseen cards to the top.
- Unauthenticated users cannot like or unlike from list/detail; tapping like shows exactly `未登录无法点赞` and must not navigate to login.

## Non-Goals

- Do not add a new recommendation endpoint; reuse `GET /api/travel-notes`.
- Do not add new database tables.
- Do not implement cursor pagination unless offset pagination proves broken in verification.
- Do not redesign the diary card UI.
- Do not change diary editor authentication behavior.
- Do not add automatic diary content tag extraction.

## Current Facts And Constraints

- `Backend/routers/travel_notes.py` already exposes `GET /api/travel-notes` with `get_optional_current_user`.
- `Backend/crud/travel_notes.py` already joins `TravelNote`, `User`, spot counts, like counts, and liked-by-me state for public diary summaries.
- Public diary summaries currently sort by `TravelNote.created_at desc, TravelNote.id desc`.
- `Backend/model/user.py` stores interest tags in `User.tag` as nullable JSON.
- `Backend/model/travel_note.py` already has `TravelNoteLike` with unique `(travel_note_id, user_id)` and indexes.
- `Frontend/src/utils/diary-note.ts` currently returns only `TravelNoteSummary[]` for public list calls, which is insufficient for `hasMore` without preserving `total`.
- `Frontend/src/pages/diary/index.vue` currently reloads the list on every `onShow`, fetches default 10 items, and redirects to login if like APIs throw `请先登录`.
- The diary page uses an inner `scroll-view`, so bottom loading should use `@scrolltolower`, not page-level `onReachBottom`.
- Pull-to-refresh on uni-app `scroll-view` should use `refresher-enabled`, `refresher-triggered`, and `@refresherrefresh`.
- Vue work must follow Vue 3 Composition API with `<script setup lang="ts">` because the project already uses that style.

## Files To Modify

- `Docs/api-spec.md`: document sorting rules, default `pageSize=20`, and refresh/pagination client expectations.
- `Docs/日记功能完成情况.md`: update implementation status after backend/frontend work is complete.
- `Backend/crud/travel_notes.py`: add author-tag match ranking expression and change public list ordering.
- `Backend/routers/travel_notes.py`: pass optional current user tags into CRUD and change public list default `pageSize` to 20.
- `Backend/test/test_travel_notes_api.py`: update/add route-level tests for default page size, optional tag forwarding, and anonymous behavior.
- `Frontend/src/utils/diary-note.ts`: expose paged public list result and make like/unlike unauthenticated errors use `未登录无法点赞`.
- `Frontend/src/pages/diary/index.vue`: implement 20-item pagination, bottom append, pull-refresh prepend, dedupe, auth-gated likes, and token-change reload.
- `Frontend/src/pages/diary/detail.vue`: implement auth-gated likes without redirect.
- `Docs/codex/current-state.md`: keep task state aligned.
- `Docs/codex/handoff-log.md`: append progress entries after each meaningful cycle.

## Phase 1: Documentation First

### Task 1: Update API Spec For Diary Recommendation Feed

**Files:**
- Modify: `Docs/api-spec.md`
- Modify: `Docs/codex/current-state.md`
- Modify: `Docs/codex/handoff-log.md`

- [ ] **Step 1: Edit `GET /api/travel-notes` docs**

Change the public diary list section so it states:

```markdown
- **接口说明**: 返回公开游记摘要列表，用于发现页“日记广场 / 日记 Feed 流”展示。该接口允许匿名访问；若请求头中携带有效 token，则会额外返回当前用户对应的 `likedByMe` 状态，并按个性化推荐规则排序。
```

- [ ] **Step 2: Update query parameter default**

Change `pageSize` default from `10` to `20` in the parameter table and request example:

```markdown
| pageSize | int | 否 | 每页数量，默认 `20`，最大 `50` |
```

```http
GET /api/travel-notes?page=1&pageSize=20
```

- [ ] **Step 3: Replace sorting supplement**

Replace the existing `列表按 createdAt desc, id desc 排序` bullet with:

```markdown
- 已登录时，排序规则为：先按当前用户 `tag` 与游记作者 `tag` 的匹配数量倒序；若匹配数量相同，再按 `likeCount` 倒序；若仍相同，再按 `createdAt desc, id desc` 稳定排序。
- 未登录时，排序规则为：按 `likeCount` 倒序；若点赞数相同，再按 `createdAt desc, id desc` 稳定排序。
- 客户端首次加载和向下滚动加载均应使用 `pageSize=20`。
- 客户端下拉刷新应重新请求 `page=1&pageSize=20`，将未出现在当前本地列表中的条目前插到列表顶部，并用响应中的重叠条目更新本地点赞态等摘要字段。
```

- [ ] **Step 4: Record documentation cycle handoff**

Append to `Docs/codex/handoff-log.md`:

```markdown
## 2026-05-07 HH:mm:ss +08:00

- task: `diary recommendation feed docs`
- current_state: `done`
- files_touched: `Docs/api-spec.md`, `Docs/codex/current-state.md`, `Docs/codex/handoff-log.md`
- verification_run: `manual doc inspection of GET /api/travel-notes section`
- next_step: implement backend public diary sorting and pageSize default
- blockers: `none`
```

- [ ] **Step 5: Commit docs**

Run:

```bash
git add Docs/api-spec.md Docs/codex/current-state.md Docs/codex/handoff-log.md
git commit -m "docs: specify diary recommendation feed behavior"
```

Expected: commit succeeds. If the user does not want commits, skip commit and keep the file list for final summary.

## Phase 2: Backend Implementation

### Task 2: Add Public Diary Recommendation Sorting

**Files:**
- Modify: `Backend/crud/travel_notes.py`
- Test: `Backend/test/test_travel_notes_api.py`

- [ ] **Step 1: Write route tests for public list parameter forwarding**

Add tests that verify `get_public_travel_notes` passes `pageSize=20` by default and forwards current user tags when logged in.

Test intent:

```python
@pytest.mark.asyncio
async def test_list_public_travel_notes_defaults_to_twenty_items():
    with patch("Backend.routers.travel_notes.list_public_travel_notes", return_value={"page": 1, "pageSize": 20, "total": 0, "items": []}) as mock_list:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/travel-notes")

    assert resp.status_code == 200
    mock_list.assert_awaited_once()
    _, args, _ = mock_list.mock_calls[0]
    assert args[1] == 1
    assert args[2] == 20
```

Add a second test using `_make_user(tag=["自然风光", "摄影出片"])` or update `_make_user` to accept `tag`, then assert the mocked CRUD call receives `current_user.id` and normalized tags.

- [ ] **Step 2: Run tests and confirm failure**

Run:

```bash
conda run -n trip python -m pytest Backend\test\test_travel_notes_api.py -q
```

Expected: fails because the router still defaults to `pageSize=10` and CRUD signature does not accept current user tags.

- [ ] **Step 3: Add tag normalization helper**

In `Backend/crud/travel_notes.py`, add a helper near existing query helpers:

```python
def _normalize_tag_list(raw_tags: object) -> list[str]:
    if not isinstance(raw_tags, list):
        return []
    seen: set[str] = set()
    normalized: list[str] = []
    for tag in raw_tags:
        if not isinstance(tag, str):
            continue
        value = tag.strip()
        if not value or value in seen:
            continue
        seen.add(value)
        normalized.append(value)
    return normalized
```

- [ ] **Step 4: Add author match count SQL expression**

Import `bindparam` and `case` from SQLAlchemy. Add helper:

```python
def _build_author_tag_match_expression(current_user_tags: list[str] | None):
    normalized_tags = _normalize_tag_list(current_user_tags)
    if not normalized_tags:
        return None

    clauses = []
    for index, tag in enumerate(normalized_tags):
        tag_param = bindparam(f"current_user_tag_{index}", tag)
        clauses.append(
            case(
                (
                    func.json_contains(
                        func.coalesce(User.tag, func.json_array()),
                        func.json_quote(tag_param),
                    ) == 1,
                    1,
                ),
                else_=0,
            )
        )
    return sum(clauses).label("matching_tag_count")
```

Reasoning: the current user's tags are known constants for the request; for each tag, MySQL checks whether the diary author's JSON tag array contains it. The sum becomes the match count used for ranking before pagination.

- [ ] **Step 5: Update `list_public_travel_notes` signature and select columns**

Change signature to:

```python
async def list_public_travel_notes(
    db: AsyncSession,
    page: int,
    page_size: int,
    current_user_id: int | None = None,
    current_user_tags: list[str] | None = None,
) -> dict:
```

Before building `stmt`, compute:

```python
matching_tag_expression = _build_author_tag_match_expression(current_user_tags)
select_columns = [
    TravelNote.id,
    TravelNote.title,
    TravelNote.cover_image,
    TravelNote.created_at,
    User.id.label("author_user_id"),
    User.nickname.label("author_nickname"),
    func.coalesce(spot_count_subquery.c.spot_count, 0).label("spot_count"),
    func.coalesce(like_count_subquery.c.like_count, 0).label("like_count"),
]
if matching_tag_expression is not None:
    select_columns.append(matching_tag_expression)
```

Use `select(*select_columns)`.

- [ ] **Step 6: Update order-by rules**

Replace public list `.order_by(desc(TravelNote.created_at), desc(TravelNote.id))` with:

```python
order_by_columns = []
if matching_tag_expression is not None:
    order_by_columns.append(desc("matching_tag_count"))
order_by_columns.extend([
    desc("like_count"),
    desc(TravelNote.created_at),
    desc(TravelNote.id),
])
stmt = stmt.order_by(*order_by_columns)
```

If SQLAlchemy string labels do not compile cleanly in the local version, use the expression objects directly:

```python
if matching_tag_expression is not None:
    order_by_columns.append(matching_tag_expression.desc())
like_count_order = func.coalesce(like_count_subquery.c.like_count, 0).desc()
```

- [ ] **Step 7: Run backend tests for CRUD syntax and route behavior**

Run:

```bash
python -m compileall Backend\crud\travel_notes.py Backend\routers\travel_notes.py
conda run -n trip python -m pytest Backend\test\test_travel_notes_api.py -q
```

Expected: compile passes and travel note API tests pass after router changes in Task 3.

### Task 3: Pass Optional User Tags From Router

**Files:**
- Modify: `Backend/routers/travel_notes.py`
- Test: `Backend/test/test_travel_notes_api.py`

- [ ] **Step 1: Update public list default `pageSize`**

Change:

```python
pageSize: int = Query(10, gt=0, le=50),
```

to:

```python
pageSize: int = Query(20, gt=0, le=50),
```

- [ ] **Step 2: Normalize optional current user tags in router**

In `get_public_travel_notes`, call CRUD like this:

```python
current_user_id = current_user.id if current_user else None
current_user_tags = current_user.tag if current_user else None
data = await list_public_travel_notes(db, page, pageSize, current_user_id, current_user_tags)
```

Do not reject anonymous requests.

- [ ] **Step 3: Run route tests**

Run:

```bash
conda run -n trip python -m pytest Backend\test\test_travel_notes_api.py -q
```

Expected: public list tests pass, including anonymous access and authenticated liked-by-me behavior.

- [ ] **Step 4: Backend smoke verification against existing tests**

Run:

```bash
conda run -n trip python -m pytest Backend\test\test_travel_notes_api.py Backend\test\test_home_api.py Backend\test\test_recommend.py -q
```

Expected: all tests pass. This checks diary changes did not break existing home recommendation ranking logic.

- [ ] **Step 5: Commit backend**

Run:

```bash
git add Backend/crud/travel_notes.py Backend/routers/travel_notes.py Backend/test/test_travel_notes_api.py
git commit -m "feat: rank diary feed by tags and likes"
```

Expected: commit succeeds unless user requested no commits.

## Phase 3: Frontend Interface And Page Implementation

### Task 4: Add Paged Public Diary API Wrapper

**Files:**
- Modify: `Frontend/src/utils/diary-note.ts`

- [ ] **Step 1: Add exported page size and page type**

Add near list interfaces:

```ts
export const PUBLIC_TRAVEL_NOTES_PAGE_SIZE = 20

export interface TravelNotePage {
  page: number
  pageSize: number
  total: number
  items: TravelNoteSummary[]
}
```

- [ ] **Step 2: Add `fetchPublicTravelNotesPage`**

Replace the current public fetch internals with:

```ts
export async function fetchPublicTravelNotesPage(
  page: number = 1,
  pageSize: number = PUBLIC_TRAVEL_NOTES_PAGE_SIZE,
): Promise<TravelNotePage> {
  const token = getOptionalToken()
  const res = await request<TravelNoteListApi>('/api/travel-notes', {
    method: 'GET',
    data: { page, pageSize },
    token: token || undefined,
  })

  if (res.code !== 200 || !res.data) {
    handleUnauthorized(res.code)
    throw new Error(res.message || '游记列表加载失败')
  }

  return {
    page: res.data.page,
    pageSize: res.data.pageSize,
    total: res.data.total,
    items: (res.data.items || []).map((item) => mapTravelNoteSummaryFromApi(item)),
  }
}
```

Keep backward compatibility:

```ts
export async function fetchPublicTravelNotes(page: number = 1, pageSize: number = PUBLIC_TRAVEL_NOTES_PAGE_SIZE): Promise<TravelNoteSummary[]> {
  return (await fetchPublicTravelNotesPage(page, pageSize)).items
}
```

- [ ] **Step 3: Change like/unlike unauthenticated message**

In `likeTravelNote` and `unlikeTravelNote`, replace `const token = ensureToken()` with:

```ts
const token = getAuthToken()
if (!token) {
  throw new Error('未登录无法点赞')
}
```

Do not change `publishDiaryNote`, image upload, or delete behavior; those should still require login normally.

- [ ] **Step 4: Run frontend type/build check**

Run:

```bash
cd Frontend
npm run build:h5
```

Expected: build passes after page changes in Task 5 and Task 6.

### Task 5: Implement Diary Feed Pagination And Pull Refresh

**Files:**
- Modify: `Frontend/src/pages/diary/index.vue`

- [ ] **Step 1: Update imports**

Use:

```ts
import { computed, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import { ensureAuthenticated, getAuthToken, getCurrentUserFromStorage } from '../../utils/auth-api'
import {
  fetchPublicTravelNotesPage,
  likeTravelNote,
  PUBLIC_TRAVEL_NOTES_PAGE_SIZE,
  unlikeTravelNote,
  type TravelNoteSummary,
} from '../../utils/diary-note'
```

- [ ] **Step 2: Add paging state**

Add near existing feed state:

```ts
const currentPage = shallowRef(0)
const totalPublishedCount = shallowRef(0)
const hasMorePublishedCards = shallowRef(true)
const loadingMorePublishedCards = shallowRef(false)
const refreshingPublishedCards = shallowRef(false)
const initialFeedLoaded = shallowRef(false)
const lastFeedToken = shallowRef(getAuthToken())
```

- [ ] **Step 3: Add dedupe helpers**

Add helpers:

```ts
function getLoadedNoteIds(): Set<string> {
  return new Set(publishedCards.value.map((card) => card.noteId || card.id))
}

function patchExistingCards(notes: TravelNoteSummary[]) {
  if (!notes.length) {
    return
  }
  const nextById = new Map(notes.map((note, index) => [note.id, buildPublishedCard(note, index)]))
  publishedCards.value = publishedCards.value.map((card) => {
    const nextCard = nextById.get(card.noteId || card.id)
    return nextCard ? { ...card, ...nextCard, coverHeight: card.coverHeight } : card
  })
}

function appendUniqueCards(notes: TravelNoteSummary[], startIndex: number) {
  const loadedIds = getLoadedNoteIds()
  const nextCards = notes
    .filter((note) => !loadedIds.has(note.id))
    .map((note, index) => buildPublishedCard(note, startIndex + index))
  publishedCards.value = [...publishedCards.value, ...nextCards]
}

function prependUniqueCards(notes: TravelNoteSummary[]) {
  const loadedIds = getLoadedNoteIds()
  const nextCards = notes
    .filter((note) => !loadedIds.has(note.id))
    .map((note, index) => buildPublishedCard(note, index))
  publishedCards.value = [...nextCards, ...publishedCards.value]
}
```

- [ ] **Step 4: Replace initial refresh logic**

Replace `refreshPublishedCards` with an initial-load function:

```ts
async function loadInitialPublishedCards() {
  if (loadingPublishedCards.value) {
    return
  }
  loadingPublishedCards.value = true

  try {
    const page = await fetchPublicTravelNotesPage(1, PUBLIC_TRAVEL_NOTES_PAGE_SIZE)
    publishedCards.value = page.items.map((note, index) => buildPublishedCard(note, index))
    currentPage.value = page.page
    totalPublishedCount.value = page.total
    hasMorePublishedCards.value = publishedCards.value.length < page.total
    emptyMessage.value = page.items.length ? '' : '还没有公开游记'
    initialFeedLoaded.value = true
    lastFeedToken.value = getAuthToken()
  } catch (error) {
    publishedCards.value = []
    currentPage.value = 0
    totalPublishedCount.value = 0
    hasMorePublishedCards.value = false
    const message = error instanceof Error ? error.message : '游记列表加载失败'
    emptyMessage.value = '游记列表加载失败'
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    loadingPublishedCards.value = false
  }
}
```

- [ ] **Step 5: Add bottom load function**

```ts
async function loadMorePublishedCards() {
  if (loadingPublishedCards.value || loadingMorePublishedCards.value || refreshingPublishedCards.value || !hasMorePublishedCards.value) {
    return
  }
  loadingMorePublishedCards.value = true

  try {
    const nextPageNumber = currentPage.value + 1
    const page = await fetchPublicTravelNotesPage(nextPageNumber, PUBLIC_TRAVEL_NOTES_PAGE_SIZE)
    patchExistingCards(page.items)
    appendUniqueCards(page.items, publishedCards.value.length)
    currentPage.value = Math.max(currentPage.value, page.page)
    totalPublishedCount.value = page.total
    hasMorePublishedCards.value = publishedCards.value.length < page.total && page.items.length > 0
  } catch (error) {
    const message = error instanceof Error ? error.message : '更多游记加载失败'
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    loadingMorePublishedCards.value = false
  }
}
```

- [ ] **Step 6: Add pull-refresh function**

```ts
async function handlePullRefresh() {
  if (refreshingPublishedCards.value) {
    return
  }
  refreshingPublishedCards.value = true

  try {
    const page = await fetchPublicTravelNotesPage(1, PUBLIC_TRAVEL_NOTES_PAGE_SIZE)
    patchExistingCards(page.items)
    prependUniqueCards(page.items)
    totalPublishedCount.value = page.total
    if (!publishedCards.value.length) {
      currentPage.value = page.page
    }
    hasMorePublishedCards.value = publishedCards.value.length < page.total
    emptyMessage.value = publishedCards.value.length ? '' : '还没有公开游记'
    lastFeedToken.value = getAuthToken()
  } catch (error) {
    const message = error instanceof Error ? error.message : '刷新游记失败'
    uni.showToast({ title: message, icon: 'none' })
  } finally {
    refreshingPublishedCards.value = false
    uni.stopPullDownRefresh()
  }
}
```

- [ ] **Step 7: Update `onShow` behavior**

Replace the existing `onShow` body with:

```ts
onShow(() => {
  const currentToken = getAuthToken()
  if (!initialFeedLoaded.value || currentToken !== lastFeedToken.value) {
    void loadInitialPublishedCards()
  }
})
```

Reasoning: login state changes affect recommendation order and `likedByMe`, so reload then. Returning from detail should not discard the user's current infinite-scroll position.

- [ ] **Step 8: Wire scroll-view events**

Change the scroll-view tag to:

```vue
<scroll-view
  scroll-y
  class="content-scroll"
  lower-threshold="260"
  refresher-enabled
  :refresher-triggered="refreshingPublishedCards"
  @refresherrefresh="handlePullRefresh"
  @scrolltolower="loadMorePublishedCards"
>
```

- [ ] **Step 9: Add bottom loading/end state UI**

Before `content-bottom-space`, add:

```vue
<view v-if="allCards.length" class="feed-more-state">
  <text class="feed-more-text">
    {{ loadingMorePublishedCards ? '正在加载更多游记' : hasMorePublishedCards ? '继续下滑加载更多' : '已经到底了' }}
  </text>
</view>
```

Add scoped styles:

```css
.feed-more-state {
  padding: 28rpx 0 12rpx;
  text-align: center;
}

.feed-more-text {
  font-size: 22rpx;
  color: #7f8790;
}
```

### Task 6: Block Anonymous Likes Without Redirect

**Files:**
- Modify: `Frontend/src/pages/diary/index.vue`
- Modify: `Frontend/src/pages/diary/detail.vue`

- [ ] **Step 1: Gate list likes before optimistic update**

At the start of `handleToggleLike(item)` in `Frontend/src/pages/diary/index.vue`, after the note/submitting guard, add:

```ts
if (!getAuthToken()) {
  uni.showToast({
    title: '未登录无法点赞',
    icon: 'none',
  })
  return
}
```

Remove this redirect block from the catch path:

```ts
if (message === '请先登录') {
  setTimeout(() => {
    uni.reLaunch({ url: '/pages/login/index' })
  }, 180)
}
```

- [ ] **Step 2: Gate detail likes before optimistic update**

In `Frontend/src/pages/diary/detail.vue`, import `getAuthToken`:

```ts
import { getAuthToken, getCurrentUserFromStorage } from '../../utils/auth-api'
```

At the start of `handleToggleLike()`, after the note/preview/submitting guard, add:

```ts
if (!getAuthToken()) {
  uni.showToast({
    title: '未登录无法点赞',
    icon: 'none',
  })
  return
}
```

Remove the catch-path login redirect block.

- [ ] **Step 3: Build frontend**

Run:

```bash
cd Frontend
npm run build:h5
```

Expected: build passes with no Vue or TypeScript errors.

- [ ] **Step 4: Commit frontend**

Run:

```bash
git add Frontend/src/utils/diary-note.ts Frontend/src/pages/diary/index.vue Frontend/src/pages/diary/detail.vue
git commit -m "feat: paginate diary feed and block anonymous likes"
```

Expected: commit succeeds unless user requested no commits.

## Phase 4: Verification Checklist

- [ ] `rg -n "未登录无法点赞|请先登录|reLaunch\(\{ url: '/pages/login/index'" Frontend/src/pages/diary Frontend/src/utils/diary-note.ts`

Expected:
- `未登录无法点赞` appears in like gating paths.
- No diary list/detail like handler redirects to login on unauthenticated like.
- Editor auth gate may still redirect to login; that is allowed.

- [ ] `conda run -n trip python -m pytest Backend\test\test_travel_notes_api.py Backend\test\test_home_api.py Backend\test\test_recommend.py -q`

Expected: all tests pass.

- [ ] `cd Frontend && npm run build:h5`

Expected: build passes.

- [ ] Manual H5 check while anonymous:

```text
Open /#/pages/diary/index
Tap like on a diary card
Expected toast: 未登录无法点赞
Expected: stays on diary page, no login redirect
Open a diary detail
Tap like
Expected toast: 未登录无法点赞
Expected: stays on detail page, no login redirect
```

- [ ] Manual H5 check while logged in:

```text
Open /#/pages/diary/index
Expected: first batch has 20 or fewer cards depending on total
Scroll to bottom
Expected: next 20 append without duplicate card ids
Pull down refresh
Expected: first 20 ranked items are fetched, unseen items are prepended, existing items patch like state
Tap like
Expected: count updates and persists after API response
```

- [ ] Backend smoke check with seeded users if the local API and MySQL are running:

```text
Call GET /api/travel-notes?page=1&pageSize=20 without Authorization
Expected: highest likeCount notes appear first
Call GET /api/travel-notes?page=1&pageSize=20 with a user token whose tag overlaps an author's tag
Expected: notes by matching authors rank before same/greater popularity only when match count is higher; likeCount breaks ties within same match count
```

## Handoff Notes

- Source of truth for the API behavior should be `Docs/api-spec.md` after Task 1.
- Backend matching should use diary author's `User.tag`, not `Navigation.tag` or diary content tags.
- If MySQL JSON function compatibility becomes an issue, fallback approach is to add a generated test-only helper for SQL expression compilation and use `json_contains(coalesce(User.tag, json_array()), json_quote(:tag))` because the project targets MySQL.
- Offset pagination can still duplicate/skip if many like counts change between requests. The frontend dedupes duplicates. Cursor pagination is out of scope unless product requires stronger feed consistency.
- Pull-refresh semantics are intentionally prepend+patch, not full replace, to satisfy “刷新后加载向下滚动没加载出来的前20条数据到最前面”.
- `current-state` must be updated after each phase: `planned` after this plan, `in_progress` during docs/backend/frontend, `review` before final verification, `done` after verification.
