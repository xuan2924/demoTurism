# Error Log

## [ERR-20260507-001] playwright-cli-session

**Logged**: 2026-05-07T21:55:00+08:00
**Priority**: low
**Status**: pending
**Area**: frontend

### Summary
`playwright-cli` did not keep the default browser session open across sequential `npx` invocations on Windows.

### Error
```text
The browser 'default' is not open, please run open first
Error: Daemon pid=8564: Target page, context or browser has been closed
```

### Context
- Command attempted: sequential `npx --yes --package @playwright/cli playwright-cli open`, `resize`, `snapshot`, and `screenshot`.
- A follow-up one-shot script using `npx --yes --package playwright node` also failed because the stdin Node process could not resolve the temporary `playwright` package.
- Environment: PowerShell on Windows, repo `D:\Code\trip`, H5 dev server on `http://127.0.0.1:5173/`.

### Suggested Fix
Use a repo-installed Playwright dependency, the Node REPL MCP, or a persistent CLI session instead of separate `npx` invocations when screenshot verification must run on Windows.

### Metadata
- Reproducible: unknown
- Related Files: `Frontend/src/pages/index/index.vue`

---
