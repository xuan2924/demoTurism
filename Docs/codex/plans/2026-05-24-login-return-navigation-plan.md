# Login Return Navigation Plan

## Goal

Make login return users to the page they were on before authentication instead of always sending them to `/pages/profile/index`.

## Scope

- Frontend login success navigation
- Frontend login-required redirects that currently jump to `/pages/login/index`
- Minimal verification for the affected navigation flow

## Non-goals

- Refactoring the overall routing structure
- Reworking unrelated profile page behavior
- Changing logout destinations unless required by the new redirect helper

## Current facts and constraints

- `Frontend/src/pages/login/index.vue` currently redirects successful logins to `/pages/profile/index`.
- Some pages open login with `navigateTo`, while several auth guards use `reLaunch`, which drops navigation history.
- The profile page back button falls back to the home tab when the page stack has only one entry, which is why returning from a forced profile redirect appears broken.
- The workspace uses Uni-app with Vue 3 SFCs and TypeScript.

## Execution phases

1. Add a small auth navigation utility that can store, read, and clear a post-login destination.
2. Update login success handling to consume that stored destination and route there, falling back to the home tab when no destination exists.
3. Update the login entry points that currently force users to `/pages/login/index` so they record the current page before redirecting.
4. Verify with a frontend build or type-aware project check that the changed files compile cleanly.

## Verification checklist

- Step 1 -> verify the new utility can represent both tab pages and non-tab pages without hard-coding profile.
- Step 2 -> verify `Frontend/src/pages/login/index.vue` no longer redirects successful logins to `/pages/profile/index`.
- Step 3 -> verify at least the main auth entry points record the pre-login page before opening login.
- Step 4 -> verify the frontend build/check command completes successfully, or capture the exact blocker if the project has no suitable automated check.

## Handoff notes

- If a page uses `reLaunch` to open login, only the destination page can be restored, not the entire prior stack.
- If future pages add login guards, they should use the shared redirect helper instead of calling `uni.reLaunch({ url: '/pages/login/index' })` directly.
