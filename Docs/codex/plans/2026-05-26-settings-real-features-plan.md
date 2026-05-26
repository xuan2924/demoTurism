# Settings Real Features Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver a fully functional settings area where profile changes persist to the backend, local app preferences persist to storage, and account deletion is real.

**Architecture:** Keep account data in existing auth APIs and local app preferences in a dedicated frontend settings storage utility. Reuse the existing settings index page as a navigation hub, merge account security into one profile page, and extend the auth router with minimal new endpoints.

**Tech Stack:** FastAPI, SQLAlchemy async, Vue 3 `<script setup lang="ts">`, uni-app, local `uni` storage, pytest, Node-based frontend verification.

---

## Goal

Replace all settings placeholders with real functionality while preserving the current login session for every change except explicit logout or account deletion.

## Scope

- New backend auth endpoints for profile update, password change, and account deletion
- New frontend settings pages and storage utility
- Settings index navigation rewiring
- Real agreement/about/version pages
- Login/register protocol links rewiring

## Non-goals

- No new user columns beyond nickname/phone/password
- No backend persistence for app theme toggles or local switch preferences
- No broad redesign of unrelated pages

## Current Facts And Constraints

- Current auth session is stored locally in `Frontend/src/utils/auth-api.ts`
- Current settings page uses a placeholder `navigateTo()` branch
- Existing backend auth tests live in `Backend/test/test_auth_api.py`
- User requires that profile and security edits stay logged in
- User waived document review and requested end-to-end execution

## File Map

- Modify: `Backend/crud/users.py`
- Modify: `Backend/routers/auth.py`
- Modify: `Backend/test/test_auth_api.py`
- Modify: `Frontend/src/utils/auth-api.ts`
- Create: `Frontend/src/utils/app-settings.ts`
- Modify: `Frontend/src/pages/settings/index.vue`
- Create: `Frontend/src/pages/settings/profile.vue`
- Create: `Frontend/src/pages/settings/theme.vue`
- Create: `Frontend/src/pages/settings/about.vue`
- Create: `Frontend/src/pages/settings/agreement.vue`
- Create: `Frontend/src/pages/settings/version.vue`
- Modify: `Frontend/src/pages/login/index.vue`
- Modify: `Frontend/src/pages/login/register.vue`
- Modify: `Frontend/src/pages.json`

## Execution Phases

### Phase 1: Backend auth capability

- Add CRUD helpers for profile update, password update, phone uniqueness check, and user deletion
- Add auth router request models and endpoints
- Add tests for success and failure paths

### Phase 2: Frontend account data integration

- Extend auth utility with update-profile, change-password, delete-account, and session refresh helpers
- Build merged profile page using real APIs

### Phase 3: Frontend local settings

- Add typed settings storage util with defaults and safe read/write
- Hook notifications, location, and theme into persistent storage

### Phase 4: Static settings content and routing

- Add about/agreement/version pages
- Wire settings index and login/register protocol links to the new routes

### Phase 5: Verification

- Run backend auth tests covering new endpoints
- Run frontend local-settings test
- Run frontend build or compile-level verification if available

## Success Criteria

- Every entry on settings index opens a real page or performs a real persisted change
- Updating nickname and phone updates both backend data and local session
- Changing password does not log the user out
- Deleting account invalidates access by removing the user and returning to login
- Login/register agreement links open real content pages

## Verification Checklist

- Phase 1 -> verify: `pytest Backend/test/test_auth_api.py -q` passes
- Phase 2 -> verify: profile page uses real API methods and updates session on success
- Phase 3 -> verify: theme and switch state reload from local storage
- Phase 4 -> verify: `Frontend/src/pages.json` registers every new settings page
- Phase 5 -> verify: run a frontend build command and confirm exit code 0 if the environment supports it

## Handoff Notes

- If frontend build fails due to unrelated pre-existing issues, record the exact command and output instead of masking it
- Keep `账号安全` as an entry on the settings index, but route it to `profile.vue?section=security`
- Reuse the existing `interest-tags` page instead of duplicating interest tag editing
