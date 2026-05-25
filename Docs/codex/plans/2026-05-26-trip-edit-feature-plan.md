## Goal
给 `行程详情` 页增加“修改行程”功能，允许用户从详情页进入编辑并保存回同一条行程。

## Scope
- 在 `Frontend/src/pages/trip/detail.vue` 增加修改入口
- 让 `Frontend/src/pages/trip/create.vue` 同时支持“创建模式”和“编辑模式”
- 在 `Frontend/src/utils/trip-api.ts` 增加更新行程 API
- 在 `Backend/routers/trips.py` 与 `Backend/crud/trips.py` 增加更新行程接口和持久化逻辑

## Non-goals
- 不做局部 diff 更新或冲突合并
- 不保留旧行程点的 stop 级打卡状态
- 不改导航、写日记、删除逻辑
- 不跑构建验证

## Current Facts And Constraints
- 当前只有创建、查询、删除、trip stop 打卡接口，没有更新接口
- 创建页已经具备完整的草稿编辑能力，最适合复用为编辑页
- 详情页已有完整 trip detail 数据，足够回填到编辑页
- 用户只要求“加上修改行程功能”，没有要求单独的新编辑页视觉

## Assumptions
- “修改行程”应从详情页进入，而不是在列表页直接编辑
- 编辑保存后应回到同一条详情页，而不是创建新行程
- 更新时整体替换 title / segments / stops 是可接受的

## Tradeoffs
- 复用创建页可显著减少重复 UI 和逻辑，但需要给创建页补模式分支
- 整体替换最稳，但会丢弃旧 stop 级打卡状态；若以后要保留，需要做按 stop identity 的映射更新

## Component Map
- `pages/trip/detail.vue`: 详情展示与“修改行程”入口
- `pages/trip/create.vue`: 路由级容器，承载创建/编辑两种模式、草稿编辑与提交
- `utils/trip-api.ts`: trip 创建/查询/更新客户端接口
- `Backend/routers/trips.py`: trip 更新路由与请求校验
- `Backend/crud/trips.py`: trip 更新持久化与 detail 序列化复用

## Execution Phases
1. 补后端更新接口与 CRUD 替换逻辑
2. 补前端 trip API 更新方法
3. 让创建页支持回填已有行程并按模式提交
4. 在详情页加“修改行程”入口并接入编辑页
5. 静态核对关键模板、路由与 API 映射

## Verification Checklist
- step 1 -> 后端存在 trip update 路由，且复用现有校验规则
- step 2 -> 前端 trip API 有 updateTrip 方法
- step 3 -> 编辑模式进入创建页后能看到原行程标题、景区段和小景点
- step 4 -> 保存编辑走 update 而不是 create，并回到同一条详情页
- step 5 -> 详情页存在修改入口，且不影响删除/导航/写日记按钮

## Handoff Notes
- 若后续用户要求“保留已打卡的小景点状态”，需要在更新逻辑里按 internalPointId 做 stop 映射，不应继续整表替换
- 本次不做构建验证，只做静态核对
