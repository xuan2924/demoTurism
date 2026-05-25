## Goal
给附近页分类横栏的酒店、购物、停车场、银行、医院补上图标，使这一排分类都能正常显示图标。

## Scope
- 记录附近页分类图标缺失的根因
- 新增 nearby 分类使用的 5 个 SVG 静态资源
- 保持现有页面模板和交互不变

## Non-goals
- 不调整附近页布局、间距、配色或交互
- 不修改附近页数据来源
- 不做额外图标体系重构

## Current Facts And Constraints
- `Frontend/src/pages/discovery/nearby.vue` 已经为六个分类都写好了 `<image>` 图标位
- 现存静态图标目录只有 `location.svg`，缺少 `hotel.svg`、`shop.svg`、`parking.svg`、`bank.svg`、`hospital.svg`
- 用户要求这一排“其他几个也一样”加上图标
- 用户未要求构建验证，默认不跑构建

## Execution Phases
1. 对齐现有图标风格
2. 新增五个缺失 SVG 文件到 `Frontend/src/static/icons/`
3. 确认文件名与 nearby 页引用一致，无需模板改动

## Verification Checklist
- step 1 -> 新图标使用与 `location.svg` 一致的线性灰色风格
- step 2 -> `Frontend/src/static/icons/` 下存在五个新增文件
- step 3 -> `nearby.vue` 中引用路径与新增文件名完全一致

## Handoff Notes
- 如果后续用户还要“激活态不同图标”，可以再补 `*-active.svg` 版本；本次请求只需要正常显示图标
- 若页面仍不显示，多半是 H5 缓存或热更新未刷新，不是模板缺失
