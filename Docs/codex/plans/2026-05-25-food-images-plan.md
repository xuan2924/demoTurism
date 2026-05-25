# 2026-05-25 Food Images Plan

## Goal
为 `Data/food/foods.json` 中全部 food 条目从网上获取对应代表图片，并以外链方式接入 food 页面展示。

## Scope
- 统计全部 food 条目
- 批量联网获取对应菜品代表图
- 回写 `foods.json` 的 `imageUrl`
- 调整后端与前端 food 链路，直接展示外链图片

## Non-goals
- 不修改前端页面样式
- 不接入新的 food 图片展示逻辑
- 不重构 food 数据结构
- 不跑构建或自动化验证

## Current facts and constraints
- 当前 food 数据源是 `Data/food/foods.json`，共 40 条，均属于 `北京邮电大学`
- 用户要求“所有 food”，不是只处理当前卡片
- 本机对外站图片下载存在 TLS/握手不稳定问题，本轮改为前端直连外链图片
- 精确到每道菜的图片在互联网公开来源上不一定都稳定可得，对少量条目使用了接近菜品语义的代表图
- 本轮按用户要求不跑构建验证

## Execution phases
1. 读取 food 清单
   - 提取全部 id / 菜名
2. 批量获取图片来源
   - 优先尝试 Wikipedia / Wikimedia 对应菜名图片
   - 未命中的条目退到同类代表图
3. 回写数据与展示链路
   - 为 `foods.json` 全量补 `imageUrl`
   - 后端推荐接口透传 `imageUrl`
   - 前端 food 卡片改为真实图片展示
4. 自查
   - 确认 40 条 food 均有 `imageUrl`
   - 确认接口字段与前端类型一致

## Verification checklist
- `foods.json` 中 40 条条目均有 `imageUrl` -> 验证数量一致
- 后端接口返回包含 `imageUrl` -> 验证字段透传正常
- food 页面卡片左侧可直接渲染真实图片 -> 验证前端展示链路正常

## Handoff notes
- 本轮实际采用 Wikimedia 外链直连，不再落本地 jpg
- 若后续仍要改回本地静态图，需要单独解决当前环境的外站下载/TLS问题
- 若用户后续要求更高图片质量或更严格版权来源，可补一份 source manifest
