# 🗺️ 个性化旅游系统

> 一个基于智能算法的个性化旅游推荐和路线规划系统

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.4+-green.svg)](https://vuejs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-red.svg)](https://fastapi.tiangolo.com/)

## 📋 项目概述

个性化旅游系统是一个集成了智能推荐、路线规划、景点管理、美食推荐和旅游日记功能的综合性旅游服务平台。系统采用前后端分离架构，后端基于FastAPI构建RESTful API，前端采用Vue 3 + Element Plus构建现代化用户界面。

### ✨ 核心特性

- 🎯 **智能推荐系统** - 基于用户兴趣和热度的Top-K推荐算法
- 🗺️ **智能路线规划** - Dijkstra最短路径、TSP动态规划、多模式交通
- 🏛️ **景点信息管理** - 景点分类、热度统计、详情展示
- 🍜 **美食推荐** - 个性化美食推荐、餐厅信息管理
- 📝 **旅游日记** - 日记管理、哈夫曼压缩、全文搜索
- 🔍 **附近设施查询** - 基于路径距离的设施查询
- 👤 **用户系统** - JWT认证、个人资料管理、兴趣标签

## 🏗️ 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   前端 (Vue 3)   │────│  后端 (FastAPI)  │────│  数据库 (MySQL)  │
│                 │    │                 │    │                 │
│ • Element Plus  │    │ • RESTful API   │    │ • 用户数据       │
│ • Pinia         │    │ • JWT认证       │    │ • 景点数据       │
│ • Vue Router    │    │ • 智能算法       │    │ • 路径数据       │
│ • Leaflet地图    │    │ • Redis缓存      │    │ • 日记数据       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🚀 快速开始

### 环境要求

- **Node.js** 16+
- **Python** 3.8+
- **MySQL** 8.0.45
- **Redis** 7.0+ (可选)

### 安装步骤

1. **克隆项目**
```bash
git clone https://github.com/xuan2924/demoTurism.git
cd demoTurism
```

2. **后端设置**
```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件配置数据库连接

# 初始化数据库
python seed_db.py
```

3. **数据初始化**
```bash
# 进入数据爬取目录
cd data_crawler

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填写数据库连接信息

# 执行 schema.sql 建表
mysql -u <用户名> -p <数据库名> < schema.sql

# 导入数据
python 04_import_to_db.py
```

4. **前端设置**
```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install
```

5. **启动服务**

启动后端服务：
```bash
cd backend
python main.py
```

启动前端服务：
```bash
cd frontend
npm run dev
```

6. **访问应用**
- 前端应用: http://localhost:3000
- 后端API: http://localhost:8000
- API文档: http://localhost:8000/docs

## 📁 项目结构

```
demoTurism/
├── backend/                 # 后端服务
│   ├── api/                # API路由
│   │   ├── auth.py         # 用户认证
│   │   ├── places.py       # 景点管理
│   │   ├── route.py        # 路线规划
│   │   ├── diary.py        # 日记管理
│   │   └── food.py         # 美食推荐
│   ├── algorithms/         # 核心算法
│   │   ├── dijkstra.py     # 最短路径算法
│   │   ├── tsp_dp.py       # TSP动态规划
│   │   ├── huffman.py      # 哈夫曼压缩
│   │   └── heap.py         # 手写堆结构
│   ├── models/             # 数据模型
│   ├── services/           # 业务逻辑
│   └── main.py             # 应用入口
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── api/            # API接口
│   │   ├── components/     # 通用组件
│   │   ├── views/          # 页面组件
│   │   ├── stores/         # 状态管理
│   │   └── router/         # 路由配置
│   └── package.json
├── data_crawler/           # 数据爬取与导入
│   ├── 01_crawl_pois.py    # 爬取POI数据
│   ├── 02_crawl_roads.py   # 爬取道路数据
│   ├── 04_import_to_db.py  # 导入数据到数据库
│   ├── schema.sql          # 数据库建表脚本（含scenic_area + place双表）
│   └── data/               # 爬取的原始数据
└── README.md
```

## 🔧 技术栈

### 后端技术
- **框架**: FastAPI 0.110.0
- **数据库**: MySQL 8.0.45
- **ORM**: SQLAlchemy 2.0
- **缓存**: Redis 7.0+
- **认证**: JWT + bcrypt
- **算法**: 手写堆、Dijkstra、TSP、哈夫曼

### 前端技术
- **框架**: Vue 3.4+ (Composition API)
- **状态管理**: Pinia 2.1+
- **路由**: Vue Router 4.2+
- **UI组件**: Element Plus 2.4+
- **地图**: Leaflet.js 1.9+
- **构建工具**: Vite 5.0+

## 📊 核心算法

### 🎯 Top-K推荐算法
- **时间复杂度**: O(n × log k)
- **实现方式**: 手写小顶堆
- **应用场景**: 景点推荐、美食推荐

### 🗺️ 路线规划算法
- **Dijkstra最短路径**: O((V+E)×log V)
- **TSP动态规划**: O(m²×2^m), m≤15
- **多模式交通**: 步行、骑行、购物车

### 📝 数据压缩
- **哈夫曼压缩**: 减少日记存储空间
- **压缩率**: 平均30-50%
- **透明解压**: 不影响使用体验

## 📱 功能模块

### 🏛️ 景点管理
- 景点分类浏览
- 热度排序
- 搜索筛选
- 详情展示

### 🗺️ 地图导航
- 交互式地图
- 路线规划
- 实时导航
- 附近设施

### 📝 旅游日记
- 富文本编辑
- 图片上传
- 哈夫曼压缩
- 全文搜索

### 🍜 美食推荐
- 个性化推荐
- 菜系筛选
- 价格区间
- 用户评价

## 🔌 API接口

### 认证模块
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/register` - 用户注册
- `GET /api/v1/auth/me` - 获取用户信息

### 景点模块
- `GET /api/v1/places` - 获取内部地点列表
- `GET /api/v1/places/search` - 搜索景区/地点
- `GET /api/v1/places/popular` - 热门景区
- `GET /api/v1/places/recommend` - 个性化景区推荐
- `GET /api/v1/places/scenic/{id}/children` - 景区内地点
- `GET /api/v1/places/{id}` - 地点详情

### 路线规划
- `POST /api/v1/route/plan` - 路线规划
- `GET /api/v1/route/shortest` - 最短路径

### 日记管理
- `GET /api/v1/diary` - 日记列表
- `POST /api/v1/diary` - 创建日记
- `GET /api/v1/diary/search` - 全文搜索

## 🎨 界面预览

### 🏠 首页
- 推荐景点展示
- 最新日记列表
- 快速导航

### 🗺️ 地图页面
- 交互式地图
- 景点标注
- 路线绘制

### 📝 日记页面
- 日记列表
- 详情查看
- 评论互动

## 🚀 部署指南

### Docker部署
```bash
# 构建后端镜像
cd backend
docker build -t tourism-backend .

# 构建前端镜像
cd frontend
docker build -t tourism-frontend .

# 启动服务
docker-compose up -d
```

### 生产环境
1. 配置Redis集群
2. 启用HTTPS
3. 配置负载均衡

## 🧪 测试

```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm run test
```

## 📈 性能指标

| 功能 | 算法复杂度 | 适用规模 |
|------|------------|----------|
| 最短路径 | O((V+E)×log V) | V≈300, E≈1800 |
| TSP规划 | O(m²×2^m) | m≤15 |
| Top-K推荐 | O(n×log k) | n≤200, k=10 |
| 全文搜索 | O(q×log N) | N=日记总数 |

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 现代化的Python Web框架
- [Vue.js](https://vuejs.org/) - 渐进式JavaScript框架
- [Element Plus](https://element-plus.org/) - Vue 3 UI组件库
- [Leaflet](https://leafletjs.com/) - 开源地图库

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 📧 Email: your-email@example.com
- 🐛 Issues: [GitHub Issues](https://github.com/xuan2924/demoTurism/issues)
- 💬 Discussion: [GitHub Discussions](https://github.com/xuan2924/demoTurism/discussions)

---

⭐ 如果这个项目对你有帮助，请给它一个星标！
