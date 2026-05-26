Goal
- Fix trip edit mode so entering `/pages/trip/create?tripId=...` reliably preloads the existing trip instead of showing an empty draft.

Scope
- Touch only the create page edit-mode preload flow and pending selection handling.

Non-goals
- No visual changes.
- No backend changes.
- No build or automated test execution.

Current facts and constraints
- Edit mode uses `onShow` to decide whether to preload the trip or consume returned picker selections.
- The current guard skips preload when local pending selection storage exists.
- Those storage keys can be stale from previous create/edit flows, causing first-entry blank state.

Execution phases
- Phase 1: Add an explicit helper to clear pending picker storage.
- Phase 2: Change edit-mode first-entry flow to clear stale pending selection state and force preload.
- Phase 3: Keep returned picker selections working after the initial edit preload.

Verification checklist
- Phase 1 -> verify pending picker storage is cleared through one helper.
- Phase 2 -> verify initial edit entry no longer depends on `hasPendingSelections()`.
- Phase 3 -> verify `consumeSelectionResults()` still runs on later `onShow` passes.

Handoff notes
- This is a frontend-only lifecycle fix.
