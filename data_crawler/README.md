# data_crawler

旅游系统地图数据爬取工具。爬取 237 个景区/校园的 POI 和道路数据，清洗后导入数据库。

## 数据来源

| 数据 | 来源 |
| --- | --- |
| 景区/校园列表 | 静态预定义（145 个 5A/4A 景区 + 92 所 985/211 高校） |
| 内部 POI（建筑、设施） | 高德地图周边搜索 API |
| 道路网络（边） | OpenStreetMap Overpass API |

## 目录结构

```
data_crawler/
  .env                   # API Key 等配置（不入 git）
  config.py              # 读取 .env，提供路径常量
  requirements.txt       # Python 依赖
  01_crawl_pois.py       # 爬取内部 POI
  02_crawl_roads.py      # 爬取 OSM 道路数据
  03_clean_and_merge.py  # 数据清洗、合并、补齐
  04_import_to_db.py     # 导入 MySQL 数据库
  data/
    scenic_list.json     # 237 个景区/校园列表
    pois/                # 每个景区的 POI 原始数据（{index}.json）
    roads/               # 每个景区的道路原始数据（{index}.json）
    final/               # 清洗后的最终数据
      places.json
      edges.json
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r data_crawler/requirements.txt
```

### 2. 配置 API Key

编辑 `data_crawler/.env`，填入高德地图 API Key：

```
AMAP_API_KEY=你的key
```

申请地址：https://lbs.amap.com/

### 3. 按顺序执行

```bash
cd data_crawler

python 01_crawl_pois.py       # 爬取 POI，约 1000 次 API 调用，耗时 ~10 分钟
python 02_crawl_roads.py      # 爬取道路，每个景区间隔 2 秒，耗时 ~10 分钟
python 03_clean_and_merge.py  # 清洗合并，输出 data/final/
python 04_import_to_db.py     # 导入数据库（需数据库已建表）
```

数据库建表脚本：`backend/schema.sql`

### 4. 导入时的“假数据”说明

`04_import_to_db.py` 在导入 `scenic_area` / `place` 时，会为以下字段生成并写入“看起来合理”的假数据（用于演示/排序/推荐）：

- **heat / rating / rating_count**：按记录稳定生成（同一份 places.json 多次导入结果一致）
- **scenic_area.tags**：仅对顶层景区/学校写入标签；根据 `category` 为“学校”或“景区”分别从 2 套标签池中稳定随机抽取 2–3 个

当前标签池：

- **景点**：热门推荐、休闲放松、拍照打卡、亲子友好、交通便利
- **学校**：校园风光、学术氛围、人文历史、生活便利、体育活动

## 数据规格

| 指标 | 要求 | 保障方式 |
| --- | --- | --- |
| 景区/校园数 | >= 200 | 静态列表 237 个 |
| 每景区建筑物数 | >= 20 | 真实 POI 不足时自动补齐 |
| 设施种类 | >= 10 种 | 类型映射覆盖 15+ 种 |
| 每景区设施数 | >= 50 | 真实 POI 不足时自动补齐 |
| 总边数 | >= 200 | OSM 道路数据 + 最近邻自动补边 |

## 中间数据格式

**data/pois/{index}.json**
```json
{
  "scenic": { "name": "故宫博物院", "lat": 39.9163, "lng": 116.3972, ... },
  "buildings": [{ "amap_id": "...", "name": "...", "lat": ..., "lng": ..., "typecode": "..." }, ...],
  "facilities": [...]
}
```

**data/roads/{index}.json**
```json
{
  "scenic": { ... },
  "edges": [{ "from_node": 123, "from_lat": ..., "to_node": 456, "distance": 45.2, "highway": "footway" }, ...],
  "node_count": 312
}
```

**data/final/places.json** — 所有 place 记录（含 `parent_scenic_idx` 用于关联 scenic_id）

**data/final/edges.json** — 所有边记录（含双向，使用 `from_idx`/`to_idx` 引用 places 数组下标）

## 重新爬取

若只需重新导入（已有 `data/final/`），直接运行 `04_import_to_db.py`。

若需重新爬取某个景区，删除对应的 `data/pois/{index}.json` 或 `data/roads/{index}.json` 后重新运行对应脚本即可，不影响其他景区。
