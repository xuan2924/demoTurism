# Recommendation Ranking API Plan

## Goal

- 为首页推荐榜预览区和独立“景区推荐榜”页面接入真实推荐 API，并统一推荐排序规则与登录态显示行为。

## Scope

- 更新 `Docs/api-spec.md`，补充首页推荐榜接口文档并修正推荐排序规则说明。
- 后端新增首页推荐榜接口，返回推荐榜页面所需完整字段。
- 后端统一推荐算法次排序规则为 `rating_avg * rating_count`。
- 前端首页推荐榜和独立推荐榜页改为调用真实接口。
- 首页推荐榜仅在用户已登录时展示；独立推荐榜页处理未登录访问。
- 更新 `Docs/codex/current-state.md` 与 `Docs/codex/handoff-log.md`。

## Non-Goals

- 不重做首页推荐榜和独立推荐榜的视觉设计。
- 不改动热点榜接口与热点榜页面交互。
- 不调整外部景点选择页“推荐景点”区域的交互形态，只同步排序规则。

## Current Facts And Constraints

- 现有首页推荐榜和独立推荐榜页均使用 `Frontend/src/components/recommendation-ranking/recommendation-ranking.data.ts` 静态数据。
- 后端已有 `/api/spots/recommend`，但仅返回景点名列表，且同分次排序仍按 `rating_avg`。
- 首页热门榜已有 `/api/home/hot-ranking`，可复用其 `topK` 设计，推荐榜也可复用“预览 + 完整页共用一个接口”的模式。
- 推荐榜是登录态特性，至少接口本身必须鉴权；首页 UI 也要在未登录时隐藏推荐榜区。
- 现有前端首页通过 `getCurrentUserFromStorage()` 读取本地登录态，推荐相关接口工具已具备 `401` 后清理会话的逻辑基础。

## Execution Phases

1. 先更新接口文档与本次任务状态记录，明确返回字段与排序规则。
2. 后端新增 `/api/home/recommend-ranking`，并统一推荐算法与测试。
3. 前端新增推荐榜接口类型与组合式加载逻辑，替换首页与独立推荐榜的静态数据源。
4. 为首页预览和独立页补齐未登录处理、加载态和错误态。
5. 运行后端测试与前端构建，补充 handoff 结果。

## Verification Checklist

- `conda run -n trip python -m pytest Backend/test/test_recommend.py Backend/test/test_home_api.py Backend/test/test_spots_api.py -q`
- `npm run build:h5`
- 人工检查未登录首页不显示推荐榜区。
- 人工检查登录后首页推荐榜与独立推荐榜均展示真实接口数据，且顺序符合新规则。

## Handoff Notes

- 如果后续要让推荐结果更个性化，可继续在首页推荐榜接口中追加命中标签数、解释文案等字段，而不需要再改页面结构。
- 若后续希望首页未登录时展示推荐榜占位提示，可在当前“直接隐藏组件”的基础上再补访客态文案。
