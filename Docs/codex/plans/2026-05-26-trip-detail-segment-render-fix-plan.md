Goal
- Fix the trip detail page so segment cards and stop lists render reliably instead of collapsing to only the hero card and write-diary action.

Scope
- Touch only the trip detail page data normalization and the minimum related rendering logic.

Non-goals
- No visual redesign.
- No backend API schema changes.
- No build or automated test execution.

Current facts and constraints
- The page still shows hero stats and the write-diary action, which indicates trip detail data is loading.
- The segment list template exists in the page, so the most likely failure is render-time data shape mismatch.
- Current code assumes every segment has a stable `stops` array and directly reads `segment.stops.length`.
- User previously requested no build verification unless explicitly asked.

Execution phases
- Phase 1: Normalize trip segments into a render-safe computed structure.
- Phase 2: Switch the detail template and dependent helpers to the normalized structure.
- Phase 3: Static-check that no direct unsafe `segment.stops.length` reads remain outside normalized access.

Verification checklist
- Phase 1 -> verify the page has a computed normalized segment list with guaranteed array `stops`.
- Phase 2 -> verify template iteration and dependent actions consume the normalized segments.
- Phase 3 -> verify unsafe direct reads on raw `trip.value.segments` for rendering are removed.

Handoff notes
- This fix is intentionally frontend-only and defensive against inconsistent data shapes from existing records.
