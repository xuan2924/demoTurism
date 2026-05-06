# Diary UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the diary editor page first, then rebuild the diary detail page so a multi-spot travel note can be authored and previewed as a full guide.

**Architecture:** Keep route views thin and move page sections into focused Vue SFC components. Use one composable for editor state and one utility module for preview/published mock persistence so the editor and detail page share a stable data model.

**Tech Stack:** Vue 3 `script setup`, TypeScript, uni-app, scoped CSS, local `uni` storage for preview and mock publish flow

---

### Task 1: Shared diary model and storage helpers

**Files:**
- Create: `Frontend/src/utils/diary-note.ts`

- [ ] Define `TravelNoteDraft`, `SpotReviewDraft`, and detail view types used by editor and detail.
- [ ] Add preview storage helpers for transient preview data.
- [ ] Add mock publish helpers so the detail page can render a published note after the editor submits.

### Task 2: Editor state composable

**Files:**
- Create: `Frontend/src/composables/useDiaryEditor.ts`
- Modify: `Frontend/src/utils/spot-api.ts`

- [ ] Build editor state for title, cover image, spot review list, picker visibility, and submit state.
- [ ] Implement actions for add/remove/reorder/update spot review blocks.
- [ ] Implement duplicate spot guard that only triggers on repeated selection.
- [ ] Add validation for preview and publish actions.

### Task 3: Editor UI components

**Files:**
- Create: `Frontend/src/components/diary/DiaryEditorHeader.vue`
- Create: `Frontend/src/components/diary/DiaryMetaForm.vue`
- Create: `Frontend/src/components/diary/SpotReviewEditorCard.vue`
- Create: `Frontend/src/components/diary/DiarySpotPickerSheet.vue`

- [ ] Build header component with back and preview actions.
- [ ] Build meta form with title input, cover upload, and summary.
- [ ] Build spot review card with content, images, reorder, replace, and delete actions.
- [ ] Build picker sheet with search and spot selection.

### Task 4: Editor route page

**Files:**
- Create: `Frontend/src/pages/diary/editor.vue`
- Modify: `Frontend/src/pages.json`
- Modify: `Frontend/src/pages/diary/index.vue`

- [ ] Compose the editor page from the new components.
- [ ] Register the new route in `pages.json`.
- [ ] Add a simple entry from the diary discovery page into the editor page.

### Task 5: Detail UI components

**Files:**
- Create: `Frontend/src/components/diary/DiaryDetailHero.vue`
- Create: `Frontend/src/components/diary/DiarySpotOutline.vue`
- Create: `Frontend/src/components/diary/DiarySpotSection.vue`

- [ ] Build the detail hero for cover, title, author, and stats.
- [ ] Build the spot outline for chapter navigation.
- [ ] Build the chapter section component for each spot review.

### Task 6: Detail route rebuild

**Files:**
- Modify: `Frontend/src/pages/diary/detail.vue`

- [ ] Rebuild detail to load preview or mock-published note from shared storage helpers.
- [ ] Implement scroll-to-section behavior for spot outline interactions.
- [ ] Render preview and published states with clear visual distinction.

### Task 7: Verification

**Files:**
- Verify only

- [ ] Run `npm run build:h5` in `Frontend`.
- [ ] Fix any type/build issues from the new diary UI.
- [ ] Re-run `npm run build:h5` and record the final result.
