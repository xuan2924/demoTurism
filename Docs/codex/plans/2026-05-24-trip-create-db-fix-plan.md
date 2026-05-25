# Trip Create Database Fix Plan

## Goal

Restore trip creation by bringing the local MySQL schema in sync with the backend code that now writes `TripSegment`.

## Scope

- Diagnose the failing trip creation request
- Apply the missing trip schema locally
- Re-run a real trip creation request to verify the failure is resolved

## Non-goals

- Refactoring trip creation backend code
- Changing frontend trip creation UX
- Broad database cleanup unrelated to trip tables

## Current facts and constraints

- The backend now inserts into `TripSegment` during trip creation.
- The local `trip` database currently has `Trip` but is missing `TripSegment`.
- The frontend only surfaces the wrapped backend message `数据库操作失败，请稍后重试`.

## Execution phases

1. Capture the exact backend/database error for a real trip creation request.
2. Apply the current schema or migration that creates `TripSegment` and updates `TripStop`.
3. Re-run the same request and confirm it succeeds.

## Verification checklist

- Step 1 -> verify the backend error explicitly mentions the missing table or schema mismatch.
- Step 2 -> verify `TripSegment` exists in MySQL after the schema sync.
- Step 3 -> verify a real `POST /api/auth/me/trips` request returns `200`.

## Handoff notes

- If the backend schema changes again, rerun the schema sync before testing frontend flows that depend on new tables.
