# PR #15 Conflict Resolution Plan

## Goal

解决 `xuan2924/demoTurism` 的 PR `#15`（`zjh -> master`）合并冲突，在不回退任一侧有效改动的前提下产出可合并结果。

## Scope

- 确认 PR `#15` 的 base/head 分支与当前本地分支状态。
- 定位 `origin/master` 与 `zjh` 的冲突文件和冲突原因。
- 在 `zjh` 分支解决冲突，保留双方兼容的实现。
- 运行至少一轮与受影响模块相关的验证命令。
- 更新 `Docs/codex/current-state.md` 与 `Docs/codex/handoff-log.md`。

## Non-Goals

- 不处理与本次合并冲突无关的功能重构。
- 不顺手修复独立于冲突的历史缺陷。
- 不在本轮直接创建新 PR 或修改 PR 标题描述。

## Current Facts And Constraints

- 远端仓库为 `xuan2924/demoTurism`。
- PR `#15` 的 `head` 为 `zjh`，`base` 为 `master`，当前 `mergeStateStatus` 为 `DIRTY`。
- 当前本地分支就是 `zjh`，且工作区开始时无未提交改动。
- 仓库已存在 `Docs/codex/plans/`、`Docs/codex/current-state.md`、`Docs/codex/handoff-log.md`，应复用而非新建重复结构。
- 需要避免覆盖用户已有改动；冲突解决以最小必要修改为原则。

## Execution Phases

### Phase 1: Context And Conflict Discovery

- 获取 PR 元数据、远端分支状态与当前本地分支状态。
- 执行合并预演或实际合并，列出冲突文件。
- 阅读冲突文件上下文，判断双方改动意图。

### Phase 2: Conflict Resolution

- 在 `zjh` 分支逐个解决冲突。
- 保留 `master` 与 `zjh` 两侧都仍然需要的行为。
- 检查解决后是否仍有遗留冲突标记。

### Phase 3: Verification

- 运行受影响模块的构建或测试命令。
- 检查 `git status`，确保冲突已清理且改动范围符合预期。

## Verification Checklist

- `git status` 不再显示 `UU`/未解决冲突文件。
- 受影响模块的构建或测试命令通过。
- 代码中不存在残留 `<<<<<<<`、`=======`、`>>>>>>>` 标记。
- `zjh` 分支可正常继续推送并更新 PR `#15`。

## Handoff Notes

- 如果冲突涉及前后端接口联动，优先保留与当前页面/接口已落地实现一致的一侧，再补齐另一侧必要字段。
- 如果验证受限于本地环境，应在 handoff log 里明确记录未验证项和建议补验命令。
