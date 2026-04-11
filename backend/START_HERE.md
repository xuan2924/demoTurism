# 🚀 快速启动指南

## 1. 环境准备

确保你的系统已安装：
- Python 3.8+
- MySQL 8.0.45
- Redis (可选，用于缓存)

## 2. 一键设置

```bash
# 运行自动设置脚本
python setup.py
```

## 3. 初始化数据

```bash
# 创建示例数据
python seed_db.py
```

## 4. 启动服务

```bash
# 启动开发服务器
python main.py
```

## 5. 访问API

- 📖 API文档: http://localhost:8000/docs
- 🔍 ReDoc: http://localhost:8000/redoc
- ❤️ 健康检查: http://localhost:8000/health
- ℹ️ API信息: http://localhost:8000/info

## 6. 测试账号

| 用户名 | 密码 | 说明 |
|--------|------|------|
| admin | admin123 | 管理员账号 |
| traveler1 | password123 | 普通用户 |
| foodie | food123 | 美食爱好者 |

## 7. 前端对接

前端API基础URL: `http://localhost:8000/api/v1`

所有API响应格式:
```json
{
  "code": 200,
  "msg": "ok", 
  "data": { ... }
}
```

## 8. 主要功能

### 🔐 用户认证
- 用户注册/登录
- JWT token认证
- 用户资料管理

### 🏛️ 景点管理
- 景点信息CRUD
- 景点搜索与推荐
- 热度统计

### 🗺️ 路线规划
- Dijkstra最短路径
- TSP多目标优化
- 多模式交通支持

### 📝 日记系统
- 日记创建与管理
- 哈夫曼压缩存储
- 全文搜索功能

### 🍜 美食推荐
- Top-K推荐算法
- 多维度排序
- 景点美食查询

### 🏥 附近设施
- 基于路径距离查询
- 应急设施定位
- 服务设施推荐

## 9. 开发说明

### 项目结构
```
backend/
├── main.py              # 应用入口
├── setup.py             # 环境设置
├── seed_db.py           # 数据填充
├── verify.py            # 系统验证
├── core/                # 核心模块
├── api/                 # API路由
├── algorithms/          # 算法实现
├── models/              # 数据模型
└── schemas/             # 数据模式
```

### 核心算法
- **Dijkstra**: 最短路径规划
- **TSP DP**: 多目标优化
- **MinHeap**: Top-K推荐
- **Huffman**: 数据压缩
- **倒排索引**: 全文搜索

### 性能指标
- 支持200+节点，2000+边
- 并发10+用户
- 毫秒级路径查询
- 实时推荐更新

## 10. 故障排除

### 数据库连接失败
```bash
# 检查MySQL服务状态
systemctl status mysql

# 手动创建数据库
mysql -u root -p
CREATE DATABASE tourism_db CHARACTER SET utf8mb4;
```

### 依赖安装失败
```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/
```

### 端口占用
```bash
# 查看端口占用
netstat -tulpn | grep 8000

# 更换端口
uvicorn main:app --port 8001
```

## 11. 生产部署

### Docker部署
```bash
# 构建镜像
docker build -t tourism-backend .

# 运行容器
docker run -d -p 8000:8000 tourism-backend
```

### 环境变量配置
生产环境需要修改 `.env` 文件：
- 更改 `SECRET_KEY`
- 使用生产数据库URL
- 配置Redis连接
- 设置HTTPS

---

🎉 **恭喜！个性化旅游系统后端已准备就绪！**

如有问题，请查看 README.md 获取详细信息。
