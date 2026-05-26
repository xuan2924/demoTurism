# Nearby Images Backend Plan

## Goal
为“附近”页及对应详情页补真实图片资源，图片放在后端静态目录，通过后端 URL 提供给前端访问。

## Scope
- `pages/discovery/nearby.vue`
- `pages/discovery/nearby-detail.vue`
- 后端静态图片目录 `Data/img`
- 必要的前端图片 URL 解析工具

## Non-goals
- 不新增完整 POI 后端接口
- 不重做附近页布局和交互
- 不改美食、景区推荐等其他图片链路

## Current Facts And Constraints
- 后端已经挂载 `/img` 静态目录
- 附近页当前数据是前端本地 mock，`image` 字段为空
- H5 前端和后端端口不同，前端必须显式拼接后端基地址

## Execution Phases
1. 准备附近页所需图片资源并落到 `Data/img/nearby`
2. 为前端补后端静态图片 URL 解析
3. 把附近页 mock 数据和详情页展示切到真实图片
4. 构建验证与静态资源访问复查

## Verification Checklist
- 图片文件 -> verify: `Data/img/nearby` 下存在酒店/购物/停车场/银行/医院所需图片
- 附近页列表 -> verify: 不再走分类占位块，卡片显示真实图片
- 详情页 -> verify: 继承同一图片字段显示真实头图
- H5 -> verify: `npm run build:h5` 通过

## Handoff Notes
- 当前附近页仍是本地 mock 数据，后续若改成后端接口，可直接沿用 `/img/nearby/...` 资源路径
