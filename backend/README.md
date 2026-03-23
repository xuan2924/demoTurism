# 个性化旅游系统后端

基于 FastAPI + MySQL + Redis 的个性化旅游系统后端服务。

## 功能特性

- **用户认证与授权**: JWT token 认证，用户注册登录
- **景点信息管理**: 景点CRUD、分类管理、热度统计
- **智能路线规划**: Dijkstra算法、TSP动态规划、多模式交通
- **附近设施查询**: 基于路径距离的设施查询
- **旅游日记管理**: 日记CRUD、哈夫曼压缩、全文搜索
- **美食推荐**: Top-K推荐算法、多维度排序
- **图算法**: 最短路径、多目标优化、实时导航

## 技术栈

- **框架**: FastAPI 0.110.0
- **数据库**: MySQL 8.0.45
- **ORM**: SQLAlchemy 2.0
- **缓存**: Redis 7.0+
- **认证**: JWT + bcrypt
- **算法**: 手写堆、Dijkstra、TSP、哈夫曼、倒排索引

## 项目结构

```
backend/
├── main.py                # FastAPI 应用入口
├── requirements.txt        # 依赖包列表
├── .env.example          # 环境变量示例
├── core/                 # 核心模块
│   ├── config.py         # 配置管理
│   ├── auth.py           # 认证相关
│   └── graph_loader.py   # 图数据加载
├── api/                  # API路由
│   ├── auth.py           # 认证接口
│   ├── places.py         # 景点接口
│   ├── route.py          # 路线规划接口
│   ├── nearby.py         # 附近设施接口
│   ├── diary.py          # 日记管理接口
│   └── food.py           # 美食推荐接口
├── services/             # 业务逻辑层
├── algorithms/           # 算法模块
│   ├── graph.py          # 图数据结构
│   ├── heap.py           # 手写小顶堆
│   ├── dijkstra.py       # Dijkstra算法
│   ├── tsp_dp.py         # TSP动态规划
│   ├── huffman.py        # 哈夫曼压缩
│   └── search.py         # 倒排索引搜索
├── models/               # 数据模型
│   ├── database.py       # 数据库连接
│   └── tables.py         # SQLAlchemy模型
└── schemas/              # Pydantic模式
    └── dto.py            # 请求/响应模式
```

## 快速开始

### 1. 环境准备

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 安装依赖
pip install -r requirements.txt
```

### 2. 数据库配置

```bash
# 创建数据库
mysql -u root -p
CREATE DATABASE tourism_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，修改数据库连接信息
```

### 3. 启动服务

```bash
# 开发模式
python main.py

# 或使用 uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 4. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- 健康检查: http://localhost:8000/health

## API 接口

### 认证模块

- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/register` - 用户注册
- `GET /api/v1/auth/me` - 获取当前用户信息
- `PUT /api/v1/auth/profile` - 更新用户资料

### 景点模块

- `GET /api/v1/places` - 获取内部地点列表
- `GET /api/v1/places/{id}` - 获取地点详情
- `GET /api/v1/places/search` - 搜索景区/地点
- `GET /api/v1/places/recommend` - 景区推荐（查 scenic_area）
- `GET /api/v1/places/trending` - 热门景区
- `GET /api/v1/places/scenic/{scenic_id}/children` - 景区内所有地点
- `GET /api/v1/places/nearby` - 附近地点

### 路线规划模块

- `POST /api/v1/route/plan` - 路线规划
- `GET /api/v1/route/shortest` - 最短路径
- `GET /api/v1/route/indoor` - 室内导航

### 日记模块

- `POST /api/v1/diary` - 创建日记
- `GET /api/v1/diary` - 获取日记列表
- `GET /api/v1/diary/search` - 全文搜索
- `PUT /api/v1/diary/{id}/rating` - 日记评分

### 美食模块

- `GET /api/v1/food` - 获取美食列表
- `GET /api/v1/food/recommend` - 美食推荐
- `GET /api/v1/food/place/{id}` - 指定景点美食

## 核心算法

### Dijkstra 最短路径

支持三种变体：
- 基于距离的最短路径
- 基于时间的最短路径
- 多模式交通最短路径

### TSP 动态规划

使用状压DP解决旅行商问题：
- 时间复杂度: O(m² × 2^m)
- 支持返回起点的环路规划
- 提供贪心算法近似解

### Top-K 推荐

使用手写小顶堆实现：
- 时间复杂度: O(n × log k)
- 支持多维度评分函数
- 动态更新推荐结果

### 哈夫曼压缩

自动压缩日记内容：
- 减少存储空间占用
- 透明解压，不影响使用体验
- 支持中文编码

### 倒排索引搜索

基于BM25算法的全文搜索：
- TF-IDF相关性评分
- 支持中文分词
- 实时索引更新

## 性能指标

| 功能 | 算法复杂度 | 适用规模 |
|------|------------|----------|
| 最短路径 | O((V+E)×log V) | V≈300, E≈1800 |
| TSP规划 | O(m²×2^m) | m≤15 |
| Top-K推荐 | O(n×log k) | n≤237景区, k=10 |
| 全文搜索 | O(q×log N) | N=日记总数 |
| 附近查询 | O((V+E)×log V) | 半径剪枝 |

## 部署说明

### Docker 部署

```bash
# 构建镜像
docker build -t tourism-backend .

# 运行容器
docker run -d \
  --name tourism-backend \
  -p 8000:8000 \
  -e DATABASE_URL=mysql+pymysql://user:pass@host:3306/db \
  -e REDIS_URL=redis://host:6379/0 \
  tourism-backend
```

### 生产环境配置

1. 配置 Redis 集群
2. 启用 HTTPS
3. 配置负载均衡
4. 设置监控和日志

## 开发指南

### 添加新API

1. 在 `schemas/dto.py` 中定义请求/响应模式
2. 在 `api/` 目录下创建路由文件
3. 在 `main.py` 中注册路由
4. 编写单元测试

### 添加新算法

1. 在 `algorithms/` 目录下实现算法
2. 编写纯函数，避免框架依赖
3. 添加单元测试
4. 更新文档

### 数据库迁移

```bash
# 生成迁移文件
alembic revision --autogenerate -m "描述"

# 执行迁移
alembic upgrade head
```

## 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_algorithms.py

# 生成覆盖率报告
pytest --cov=algorithms tests/
```

## 许可证

MIT License

## 贡献指南

1. Fork 项目
2. 创建特性分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request
