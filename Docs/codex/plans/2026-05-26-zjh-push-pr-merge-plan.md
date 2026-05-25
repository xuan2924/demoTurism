Goal
- Submit the current workspace changes on branch `zjh`, push them to `origin/zjh`, open a pull request into `master`, perform a quick static review, and merge the PR.

Scope
- Include all currently modified and untracked files in the workspace.
- Create one git commit for the current working tree.
- Push branch `zjh`.
- Open a PR from `zjh` to `master`.
- Review the PR diff at a high level and merge it.

Non-goals
- Reworking feature scope or splitting the changes into smaller commits.
- Running frontend/backend build pipelines or test suites.
- Cleaning unrelated history or rewriting prior commits.

Current facts and constraints
- Current branch is `zjh`.
- Local branch is ahead of `origin/zjh` by 66 commits before this publish step.
- The working tree contains many tracked changes plus untracked files, including `midterm/`.
- User explicitly asked to submit all changes and directly merge after review.
- User previously requested that build verification not run unless explicitly asked.

Execution phases
- Phase 1: Record scope and publish plan.
- Phase 2: Stage all current changes and create one commit on `zjh`.
- Phase 3: Push `zjh` to `origin`.
- Phase 4: Open PR from `zjh` to `master`.
- Phase 5: Perform a quick static review of the PR and merge it.

Verification checklist
- Phase 1 -> verify the plan file exists in `Docs/codex/plans/`.
- Phase 2 -> verify `git status --short --branch` shows a clean working tree after commit.
- Phase 3 -> verify `git push` completes and `origin/zjh` points at the new head.
- Phase 4 -> verify a PR URL exists and targets `master`.
- Phase 5 -> verify the PR merge succeeds and `master` reflects the merged change.

Handoff notes
- No build or automated test verification is included in this publish flow.
- If a follow-up bug appears, inspect the merged PR first because this merge intentionally batches all pending local changes.
