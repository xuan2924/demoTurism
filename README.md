# 个性化旅游系统

一个覆盖「行前推荐 → 行中导航 → 行后游记」全流程的全栈旅游应用，集成 AI Agent 能力，支持 H5 / 微信小程序等多端部署。

> 本项目为数据结构课程设计项目，核心算法（Dijkstra、最小堆、Huffman 编码、n-gram 倒排索引、标签匹配推荐）均为手动实现。

## 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                      前端 (Vue 3 + uni-app)              │
│  ┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐ ┌──────────────┐  │
│  │ 首页 │ │ 导航 │ │ 行程 │ │ 发现 │ │ 个人 / 设置  │  │
│  └──┬───┘ └──┬───┘ └──┬───┘ └──┬───┘ └──────┬───────┘  │
│     │ Leaflet │        │        │             │          │
└─────┼────────┼────────┼────────┼─────────────┼──────────┘
      │        │        │        │             │
      ▼        ▼        ▼        ▼             ▼
┌─────────────────────────────────────────────────────────┐
│                   后端 (FastAPI + Uvicorn)                │
│  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐           │
│  │ Routers│ │Services│ │  CRUD  │ │Algorithms│          │
│  └───┬────┘ └───┬────┘ └───┬────┘ └────┬────┘           │
│      │          │          │           │                 │
│      ▼          ▼          ▼           ▼                 │
│  ┌────────┐ ┌────────┐ ┌────────┐                       │
│  │ MySQL  │ │ Redis  │ │LLM API │                       │
│  └────────┘ └────────┘ └────────┘                       │
└─────────────────────────────────────────────────────────┘
```

## 功能模块

### 首页

- **景点热门榜** — 按 `评分均值 × 评分次数` 排序的热门景点
- **景区推荐榜** — 基于用户兴趣标签的个性化推荐（需登录）
- **AI 助手入口** — 快速进入 AI 行程规划对话

### 导航

- **室外导航** — 基于 OSM 数据的景区内路径规划，支持步行 / 骑行 / 电动车三种交通方式，最多 5 个途经点，Dijkstra 最短路径 + TSP 途经点优化
- **室内导航** — 室内建筑地图加载与多策略寻路
- **场景切换** — 室外 / 室内导航无缝切换
- **最近景点检测** — GPS 定位 + Haversine 距离计算，1000m 范围内自动识别景区

### 行程

- **行程管理** — 创建 / 编辑 / 删除行程，支持多景区段、多站点
- **AI 行程规划** — 自然语言输入，LangGraph 状态机解析，自动生成行程草稿
- **签到打卡** — 行程站点逐点签到，进度跟踪
- **来源追踪** — 区分手动创建与导航生成的行程

### 发现

- **日记广场** — 公开游记 Feed 流，支持个性化排序（标签匹配 + 点赞数）
- **游记编辑** — 多景点段落编辑，图片上传，AI 辅助生成点评文案
- **美食发现** — Top-K 最小堆推荐，n-gram 倒排索引搜索，菜系筛选
- **附近景点** — 基于 GPS 的周边景点探索

### 个人中心

- **兴趣标签** — 15 种兴趣标签管理，影响推荐结果
- **打卡足迹** — 已访问景区记录
- **我的游记** — 已发布游记管理
- **我的点赞** — 点赞游记收藏
- **资料编辑** — 昵称、手机号、密码修改
- **主题设置** — 浅色 / 深色主题切换

### AI Agent

| 能力 | 接口 | 技术 |
|------|------|------|
| 行程规划 | `POST /api/agent/plan` | LangGraph 状态机 + 结构化 Pydantic 输出 |
| 语音转文字 | `POST /api/agent/transcribe` | LLM 音频转录 API |
| 导航意图解析 | `POST /api/agent/navigate` | LLM 自然语言 → 结构化导航意图 |
| 游记文案生成 | `POST /api/auth/me/travel-notes/ai-review-content` | LLM 景点点评生成 |

## 技术栈

**后端**

| 技术 | 用途 |
|------|------|
| Python 3 | 主语言 |
| FastAPI + Uvicorn | Web 框架 + ASGI 服务器 |
| SQLAlchemy (async) + aiomysql | ORM + MySQL 异步驱动 |
| MySQL 8.0.45 | 主数据库（9 张表 + 触发器） |
| Redis | 缓存层 |
| LangChain + LangGraph | AI Agent 编排 |
| OpenAI 兼容 API | LLM 调用（支持小米 MiMo 等模型） |
| Pillow | 图片处理 |
| passlib + bcrypt | 密码哈希 |
| pytest + pytest-asyncio | 测试框架 |

**前端**

| 技术 | 用途 |
|------|------|
| Vue 3 | UI 框架 |
| uni-app (@dcloudio) | 跨平台编译（H5 / 微信小程序 / 支付宝 / 百度 / 抖音 / HarmonyOS 等） |
| Vite 5 | 构建工具 |
| TypeScript | 类型安全 |
| Leaflet 1.9.4 | 地图渲染（室外 OSM 瓦片 + 室内自定义图层） |
| vue-i18n | 国际化 |

## 项目结构

```
trip/
├── Backend/                         # Python FastAPI 后端
│   ├── algorithm/                   # 核心业务算法
│   │   ├── graph.py                 #   图构建 + Dijkstra + Haversine
│   │   ├── navigation.py            #   室外导航（TSP 优化 + 多策略）
│   │   ├── indoor_navigation.py     #   室内导航
│   │   ├── recommendation.py        #   标签匹配推荐
│   │   └── food_recommend.py        #   美食推荐（最小堆 + n-gram）
│   ├── algorithms/                  # 通用数据结构
│   │   └── heap.py                  #   手写最小堆
│   ├── config/                      # 配置
│   │   ├── db_config.py             #   MySQL 连接
│   │   ├── cache_config.py          #   Redis 连接
│   │   ├── agent_config.py          #   LLM API 配置
│   │   └── huffman_table.py         #   Huffman 码表
│   ├── crud/                        # 数据库 CRUD
│   ├── model/                       # SQLAlchemy ORM 模型
│   ├── routers/                     # FastAPI 路由（9 个模块）
│   ├── services/                    # 业务逻辑
│   │   ├── agent_service.py         #   LangGraph 行程规划 + 语音转写 + 导航解析
│   │   └── travel_note_ai_service.py#   AI 游记文案生成
│   ├── test/                        # pytest 测试（18 个文件）
│   ├── utils/                       # 工具函数
│   │   ├── huffman.py               #   Huffman 编解码（二进制信封格式）
│   │   ├── auth.py                  #   Token 认证
│   │   ├── security.py              #   密码哈希
│   │   └── response.py              #   统一响应格式
│   ├── main.py                      # FastAPI 入口
│   └── requirements.txt
├── Frontend/                        # Vue 3 + uni-app 前端
│   ├── src/
│   │   ├── pages/                   # 29 个页面
│   │   │   ├── index/               #   首页、热门榜、推荐榜
│   │   │   ├── navigation/          #   室外导航、室内导航、场景选择
│   │   │   ├── trip/                #   行程列表、详情、创建
│   │   │   ├── diary/               #   日记广场、编辑器、详情
│   │   │   ├── discovery/           #   美食、附近景点
│   │   │   ├── assistant/           #   AI 对话
│   │   │   ├── profile/             #   个人中心、兴趣标签
│   │   │   ├── spot/                #   景点选择、详情
│   │   │   ├── settings/            #   设置、资料编辑、主题、关于
│   │   │   └── login/               #   登录、注册
│   │   ├── components/              # 28 个组件
│   │   ├── composables/             # 7 个 Vue composables（TypeScript）
│   │   ├── utils/                   # 22 个工具模块（TypeScript）
│   │   ├── App.vue
│   │   ├── pages.json               # 路由 + TabBar 配置
│   │   └── main.js
│   ├── tests/                       # 前端测试
│   ├── package.json
│   └── vite.config.js
├── Data/                            # 静态数据
│   ├── food/foods.json              # 美食目录
│   ├── indoor/indoor.json           # 室内地图数据
│   └── spot/                        # 10 个景区资料（点评、图片、游记内容）
├── Database/                        # 数据库相关
│   ├── schema.sql                   # MySQL Schema（9 表 + 触发器）
│   ├── db_init.py                   # 种子数据导入
│   ├── json/                        # 231 个 OSM JSON（景区地图数据）
│   ├── img/                         # 景区图片
│   ├── comment-img/                 # 用户上传的评论图片
│   └── migrations/                  # SQL 迁移文件
├── Design/                          # UI 设计稿（PNG）
├── Docs/                            # 项目文档
│   ├── api-spec.md                  # 完整 API 规范（30 个接口）
│   ├── 2026-04-17-个性化旅游系统-PRD.md
│   └── plans/                       # 开发计划
└── pytest.ini                       # 测试配置
```

## 快速开始

### 环境要求

| 依赖 | 最低版本 | 说明 |
|------|----------|------|
| Python | 3.10+ | 后端运行 |
| Node.js | 18+ | 前端构建 |
| MySQL | 8.0+ | 主数据库 |
| Redis | 6.0+ | 缓存 |

### 后端启动

```bash
# 1. 安装 Python 依赖
pip install -r Backend/requirements.txt

# 2. 配置 LLM API（编辑 Backend/config/.env）
cat > Backend/config/.env << 'EOF'
LLM_API_BASE_URL=https://api.example.com/v1
LLM_API_KEY=sk-your-key-here
LLM_MODEL=gpt-4o-mini
LLM_TIMEOUT_SECONDS=180
AUDIO_MODEL=mimo-v2.5
EOF

# 3. 初始化数据库
mysql -u root -p < Database/schema.sql
python -m Database.db_init   # 可选：导入种子数据

# 4. 启动后端服务
python -m Backend
```

后端默认运行在 `http://localhost:8001`，支持以下环境变量：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `TRIP_BACKEND_HOST` | `0.0.0.0` | 监听地址 |
| `TRIP_BACKEND_PORT` | `8001` | 监听端口 |
| `TRIP_BACKEND_RELOAD` | `1` | 自动重载（开发模式） |

数据库和 Redis 连接在 `Backend/config/db_config.py` 和 `Backend/config/cache_config.py` 中配置。

### 前端启动

```bash
# 1. 安装依赖
cd Frontend && npm install

# 2. 配置后端地址（默认已指向 localhost:8001）
# 编辑 Frontend/.env
VITE_BACKEND_API_BASE=http://localhost:8001

# 3. 启动开发服务器
npm run dev:h5          # H5 Web（http://localhost:3002）
npm run dev:mp-weixin   # 微信小程序
```

构建命令：

```bash
npm run build:h5          # H5 生产构建
npm run build:mp-weixin   # 微信小程序生产构建
```

## 测试

```bash
# 后端测试（18 个测试文件，覆盖各模块）
pytest

# 查看测试覆盖率
pytest --cov=Backend

# 前端测试
cd Frontend && npm test
```

测试覆盖范围：

| 模块 | 测试文件 |
|------|----------|
| API 路由 | `test_api.py`, `test_auth_api.py`, `test_home_api.py`, `test_spots_api.py`, `test_travel_notes_api.py`, `test_trips_api.py`, `test_agent_api.py` |
| 算法 | `test_graph.py`, `test_navigation.py`, `test_recommend.py`, `test_food_recommend.py`, `test_indoor_navigation.py`, `test_spot_matching.py` |
| 工具 | `test_huffman.py`, `test_travel_note_images.py`, `test_internal_point_validation.py` |
| 服务 | `test_travel_note_ai_service.py` |

## API 概览

共 30 个接口，完整规范见 [Docs/api-spec.md](Docs/api-spec.md)。

| 模块 | 接口数 | 说明 |
|------|--------|------|
| `/api/home` | 2 | 首页热门榜、推荐榜 |
| `/api/spots` | 7 | 景点 OSM、热门、推荐、全量、详情、图片、最近 |
| `/api/food` | 3 | 美食推荐、搜索、菜系 |
| `/api/indoor` | 2 | 室内建筑列表、地图 |
| `/api/route` | 2 | 室外 / 室内路径规划 |
| `/api/auth` | 11 | 注册、登录、用户信息、资料修改、密码、注销、标签、打卡 |
| `/api/travel-notes` | 8 | 图片上传、发布、公开列表、我的列表、点赞列表、详情、点赞、删除 |
| `/api/auth/me/trips` | 5 | 创建、列表、详情、更新、删除行程 + 站点签到 |
| `/api/agent` | 3 | AI 行程规划、语音转文字、导航意图解析 |

## 数据库设计

MySQL 8.0.45，共 9 张表，详细 Schema 见 [Database/README.md](Database/README.md)。

```
Navigation ──< SpotReview >── TravelNote ──< TravelNoteLike
     │                              │
     │                              │
     └── Trip ──< TripSegment       │
              ──< TripStop          │
                                    │
User ──< Token                      │
     └── (tag, visited_spots)       │
                                    │
     TravelNote ────────────────────┘
```

| 表 | 说明 | 特点 |
|----|------|------|
| Navigation | 景点信息 | `tag` JSON 数组，`rating_avg`/`rating_count` 由触发器自动维护 |
| User | 用户 | `tag` JSON（兴趣标签），`visited_spots` JSON（打卡记录） |
| TravelNote | 游记 | `intro`/`outro` 使用 Huffman 压缩存储（MEDIUMBLOB） |
| TravelNoteLike | 游记点赞 | 唯一约束 `(user_id, travel_note_id)` |
| SpotReview | 景点点评 | `content` Huffman 压缩，`images` JSON 数组，最多 9 张 |
| Trip | 行程 | 支持 `navigation`/`manual` 来源，三种路线策略 |
| TripSegment | 行程景区段 | 多景区行程的分段管理 |
| TripStop | 行程站点 | `checked_in` 签到状态 |
| Token | 认证令牌 | 7 天有效期，支持主动注销 |

**触发器**：SpotReview 的 INSERT / UPDATE / DELETE 自动同步 Navigation 表的 `rating_avg` 和 `rating_count`。

## 核心算法

### Dijkstra 最短路径 — [Backend/algorithm/graph.py](Backend/algorithm/graph.py)

从 OSM JSON 构建加权图，支持三种策略：

| 策略 | 边权计算 |
|------|----------|
| `distance` | 直接使用道路几何长度 |
| `time` | 距离 / 道路类型默认速度 |
| `transport` | 距离 / 交通工具速度（walk 5km/h, bike 15km/h, e-bike 25km/h），自动选择最优 |

### TSP 途经点优化 — [Backend/algorithm/navigation.py](Backend/algorithm/navigation.py)

当请求包含多个途经点时，枚举所有途经点排列（最多 5 个，5! = 120 种），结合 Dijkstra 计算总距离，选择最优访问顺序。

### 标签匹配推荐 — [Backend/algorithm/recommendation.py](Backend/algorithm/recommendation.py)

排序键：`(匹配标签数 desc, 热度 desc, 评分 desc)`。用户无标签时退化为纯热度排序。

### 最小堆 Top-K — [Backend/algorithms/heap.py](Backend/algorithms/heap.py)

手写最小堆，用于美食推荐的 Top-K 筛选，时间复杂度 O(n log k)。

### n-gram 倒排索引 — [Backend/algorithm/food_recommend.py](Backend/algorithm/food_recommend.py)

对美食名称、菜系、饭店、窗口构建 bigram 倒排索引，支持模糊搜索。

### Huffman 编码 — [Backend/utils/huffman.py](Backend/utils/huffman.py)

游记正文（intro / outro / review content）使用 Huffman 压缩存储，自定义二进制信封格式：

```
[version:1B][encoding_type:1B][char_count:4B][bit_length:4B][payload:NB]
```

未命中码表的字符自动 fallback 为 UTF-8 编码。

### Haversine 距离 — [Backend/algorithm/graph.py](Backend/algorithm/graph.py)

基于 WGS84 坐标计算两点间大圆距离，用于最近景点检测（1000m 阈值）。

## 设计稿

UI 设计稿位于 [Design/](Design/) 目录：

| 页面 | 文件 |
|------|------|
| 首页 | Design/首页.png |
| 导航（室外） | Design/导航-室外.png |
| 导航（室内） | Design/导航-室内.png |
| 行程 | Design/我的行程.png |
| 发现（日记广场） | Design/日记广场.png |
| 个人中心 | Design/我的.png |

## 文档

| 文档 | 说明 |
|------|------|
| [API 规范](Docs/api-spec.md) | 30 个接口的完整文档（请求 / 响应 / 错误码） |
| [产品需求文档](Docs/2026-04-17-个性化旅游系统-PRD.md) | PRD |
| [原型界面规划](Docs/2026-04-17-个性化旅游系统-原型界面规划.md) | UI 原型 |
| [数据库设计](Database/README.md) | 9 张表的详细 Schema |
| [Huffman 编码说明](Backend/config/README.md) | 压缩格式与码表 |
| [开发计划](Docs/plans/) | 各阶段开发计划 |

## 许可证

本项目基于 [MIT 许可证](LICENSE) 开源。
