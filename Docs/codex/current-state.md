## Current State

- task: `diary editor add-review and outro ordering`
- state: `done`
- owner: `Codex`
- updated_at: `2026-05-06 22:14:00 +08:00`

### Notes

- 编辑页当前顺序为“导语 -> 景点段落列表 -> 添加景点段落入口 -> 结语”，满足“先把景点补完，再写结语”。
- “添加景点段落”入口已经恢复到滚动内容区，位于景点段落列表和结语之间；底部固定栏里的快捷入口仍然保留。
- 这次恢复的是前端交互入口和顺序，没有后端接口或数据库变更，因此不需要同步 `Docs/api-spec.md`。
- 已运行 `npm run build:h5`，当前前端构建通过。
