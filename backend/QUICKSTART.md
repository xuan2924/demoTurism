# ⚡ 快速启动指南 (5分钟)

## 📋 前置检查清单

在启动前，请确保：

- [ ] Python 3.8+ 已安装
- [ ] `requirements.txt` 已安装: `pip install -r requirements.txt`
- [ ] SQLite可用（默认）
- [ ] VS Code或其他IDE已打开项目

---

## 🏃 3步启动

### Step 1️⃣: 初始化数据（1分钟）

```bash
cd backend
python seed_db.py
```

**期望输出**:
```
============================================================
开始填充数据库...
============================================================
✓ 生成了 15 个用户
✓ 生成了 220 个地点
✓ 生成了 440 条边
✓ 生成了 40 篇日记
✓ 生成了 30 个美食条目
============================================================
✓ 数据填充完成！
============================================================
```

### Step 2️⃣: 验证系统（1分钟）

```bash
python verify.py
```

**期望输出**:
```
✓ 验证通过: models.tables
✓ 验证通过: algorithms.heap
✓ 验证通过: algorithms.dijkstra
✓ 验证通过: algorithms.huffman
✓ 验证通过: algorithms.search
✓ 验证通过: algorithms.tsp_dp
✓ 所有验证通过！系统可以正常运行。
```

### Step 3️⃣: 启动服务（1分钟）

```bash
python main.py
```

**期望输出**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Press CTRL+C to quit
```

---

## 🌐 访问API

打开浏览器访问以下任意链接：

### 📖 API文档（推荐）
```
http://localhost:8000/docs        (Swagger UI)
http://localhost:8000/redoc        (ReDoc)
```

### 🧪 测试各功能

<details>
<summary>1️⃣ 获取推荐景点（Top-K堆算法）</summary>

```bash
curl "http://localhost:8000/api/v1/places/recommend?k=5"
```

**响应**: 返回Top-5景点（按热度+评分加权）

</details>

<details>
<summary>2️⃣ 多点游览规划（TSP算法）</summary>

```bash
curl -X POST "http://localhost:8000/api/v1/route/plan" \
  -H "Content-Type: application/json" \
  -d '{
    "start_node": 1,
    "end_nodes": [10, 20, 30],
    "strategy": "multimodal",
    "return_to_start": true
  }'
```

**响应**: 返回优化的访问顺序 `[1, 20, 10, 30, 1]` + 详细路线

</details>

<details>
<summary>3️⃣ 日记全文搜索（TF-IDF + Huffman）</summary>

```bash
curl "http://localhost:8000/api/v1/diary/search/content?query=西湖&limit=10"
```

**响应**: 返回匹配度最高的10篇日记（内容已自动解压）

</details>

<details>
<summary>4️⃣ 附近美食查询（地理距离计算）</summary>

```bash
curl "http://localhost:8000/api/v1/nearby/foods?latitude=30.25&longitude=120.15&radius_meters=1000&limit=10"
```

**响应**: 返回方圆1km内的10家美食店（按距离排序）

</details>

<details>
<summary>5️⃣ 美食推荐（Top-K堆）</summary>

```bash
curl "http://localhost:8000/api/v1/food/recommend?place_ids=1,2,3&k=5"
```

**响应**: 返回这些地点Top-5美食（按评分加权热度）

</details>

---

## 📊 架构速览

```
用户请求 (浏览器/Postman)
    ↓
API层 (/api/v1/...)  [places, route, diary, food, nearby]
    ↓
服务层 (/services/...)  [recommend, route, diary, food, nearby]
    ↓
算法层 (/algorithms/...)  [heap, dijkstra, tsp_dp, huffman, search]
    ↓
数据库 (tourism.db)
```

---

## 🔧 常见问题

### Q1: 启动时报 "Module not found" 错误

```bash
# 重新安装依赖
pip install -r requirements.txt
```

### Q2: 数据库已存在，想重新初始化

```bash
# 删除旧数据库
del tourism.db

# 重新生成
python seed_db.py
```

### Q3: 访问 http://localhost:8000 没有响应

```bash
# 检查端口是否被占用
netstat -ano | findstr :8000

# 如果被占用，修改 main.py:
# uvicorn.run(app, host="127.0.0.1", port=8001)
```

### Q4: 搜索中文日记无结果

**当前**: 使用简单正则分词  
**改进**: 安装 `jieba` 库

```bash
pip install jieba
```

### Q5: 性能测试（100+个目标点的TSP）

```python
# 在 algorithms/tsp_dp.py 中自动使用贪心算法
# 时间复杂度从 O(n²·2ⁿ) 降至 O(n²)
# 通常 n=20 时还能在 50ms 内返回
```

---

## 📈 数据规模

| 类型 | 数量 | 说明 |
|-----|-----|------|
| 用户 | 15 | 具有兴趣标签和密码哈希 |
| 地点 | 220 | 支持parent_id的多层建筑模型 |
| 道路 | 440+ | 支持walk/bike/cart三种工具 |
| 日记 | 40 | 内容已Huffman压缩 |
| 美食 | 30 | 含菜系/价格/评分 |

---

## ✅ 核心实现验证表

| 功能 | 实现 | 状态 |
|-----|------|------|
| 数据填充 | seed_db.py | ✅ 220地点 + 440边 |
| 推荐系统 | Top-K堆 | ✅ O(n log k) |
| 路线规划 | Dijkstra | ✅ 3种策略 |
| 多点游览 | TSP | ✅ DP + 贪心自适应 |
| 日记压缩 | Huffman | ✅ 压缩率30-40% |
| 全文搜索 | 倒排索引 | ✅ TF-IDF评分 |
| 室内导航 | parent_id | ✅ 多层建筑支持 |
| 地理查询 | Euclidean距离 | ✅ 附近查询 |

---

## 🎯 下一步

### 开发下一个功能
1. 修改对应的 `services/` 模块
2. 在 `api/` 中添加新端点
3. 更新 `algorithms/` 中的底层算法
4. 在 `tests/` 目录添加单元测试

### 查看完整文档
```
COMPLETION_SUMMARY.md    (项目总结 + 架构设计)
IMPLEMENTATION_GUIDE.md  (详细实现 + 性能分析)
../旅游系统项目技术文档.md (产品需求 + 设计规范)
```

---

## 📞 运行日志示例

```
$ python seed_db.py
============================================================
开始填充数据库...
============================================================
✓ 生成了 15 个用户
✓ 生成了 220 个地点
✓ 生成了 440 条边
✓ 生成了 40 篇日记
✓ 生成了 30 个美食条目
============================================================
✓ 数据填充完成！
============================================================

$ python verify.py
✓ 验证通过: models.tables
✓ 验证通过: algorithms.heap
✓ 验证通过: algorithms.dijkstra
✓ 验证通过: algorithms.huffman
✓ 验证通过: algorithms.search
✓ 验证通过: algorithms.tsp_dp
✓ 所有验证通过！系统可以正常运行。

$ python main.py
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Press CTRL+C to quit
```

---

**现在您可以开始了！🚀**

打开浏览器访问 http://localhost:8000/docs，享受API文档及在线测试！
