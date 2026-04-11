# POI数据采集

<cite>
**本文档引用的文件**
- [01_crawl_pois.py](file://data_crawler/01_crawl_pois.py)
- [config.py](file://data_crawler/config.py)
- [02_crawl_roads.py](file://data_crawler/02_crawl_roads.py)
- [03_clean_and_merge.py](file://data_crawler/03_clean_and_merge.py)
- [04_import_to_db.py](file://data_crawler/04_import_to_db.py)
- [places.py](file://backend/api/places.py)
- [nearby.py](file://backend/services/nearby.py)
- [tables.py](file://backend/models/tables.py)
- [database.py](file://backend/models/database.py)
- [config.py](file://backend/core/config.py)
- [schema.sql](file://data_crawler/schema.sql)
- [requirements.txt](file://data_crawler/requirements.txt)
- [README.md](file://README.md)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖分析](#依赖分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
本文件面向需要实现或扩展POI（兴趣点）数据采集与应用的开发者，围绕高德地图周边搜索API的使用进行系统化说明。内容涵盖：
- 高德API参数配置与调用方式
- 请求频率控制与反爬策略
- 建筑与设施分类标准及typecode含义
- 分页获取机制、数据解析与存储格式
- 错误处理与稳定性保障
- 从采集到入库的完整流程与最佳实践

## 项目结构
该仓库采用前后端分离与数据采集脚本并行的组织方式：
- data_crawler：离线数据采集与清洗管线（POI、道路、合并、入库）
- backend：后端API与数据库模型
- frontend：前端展示与交互（非本文重点）

```mermaid
graph TB
subgraph "数据采集层"
C1["01_crawl_pois.py<br/>高德POI采集"]
C2["02_crawl_roads.py<br/>OSM道路采集"]
C3["03_clean_and_merge.py<br/>清洗与合并"]
C4["04_import_to_db.py<br/>导入数据库"]
end
subgraph "配置与环境"
CFG["config.py<br/>采集配置"]
REQ["requirements.txt<br/>依赖声明"]
end
subgraph "后端服务"
API["places.py<br/>景点API"]
SVC["nearby.py<br/>附近查询服务"]
DBM["models/tables.py<br/>数据库模型"]
DBI["models/database.py<br/>数据库会话"]
CFG2["core/config.py<br/>后端配置"]
end
subgraph "数据库"
SQL["schema.sql<br/>建表语句"]
end
C1 --> C3
C2 --> C3
C3 --> C4
C4 --> DBM
DBM --> DBI
DBI --> SQL
CFG -.-> C1
CFG -.-> C2
CFG -.-> C3
CFG -.-> C4
API --> DBM
SVC --> DBM
CFG2 -.-> API
CFG2 -.-> SVC
```

图表来源
- [01_crawl_pois.py:1-136](file://data_crawler/01_crawl_pois.py#L1-L136)
- [02_crawl_roads.py:1-191](file://data_crawler/02_crawl_roads.py#L1-L191)
- [03_clean_and_merge.py:1-403](file://data_crawler/03_clean_and_merge.py#L1-L403)
- [04_import_to_db.py:1-218](file://data_crawler/04_import_to_db.py#L1-L218)
- [config.py:1-21](file://data_crawler/config.py#L1-L21)
- [places.py:1-444](file://backend/api/places.py#L1-L444)
- [nearby.py:1-244](file://backend/services/nearby.py#L1-L244)
- [tables.py:1-113](file://backend/models/tables.py#L1-L113)
- [database.py:1-17](file://backend/models/database.py#L1-L17)
- [config.py:1-31](file://backend/core/config.py#L1-L31)
- [schema.sql:1-174](file://data_crawler/schema.sql#L1-L174)

章节来源
- [01_crawl_pois.py:1-136](file://data_crawler/01_crawl_pois.py#L1-L136)
- [config.py:1-21](file://data_crawler/config.py#L1-L21)

## 核心组件
- 配置模块：集中管理高德API密钥、请求参数、目录路径等
- POI采集器：基于高德周边搜索接口，按建筑与设施两类typecode分页拉取
- 道路采集器：基于OpenStreetMap Overpass API抓取景区内部道路
- 清洗合并器：将POI映射为place，构建place间edge，补齐不足
- 导入库器：批量导入MySQL数据库，建立索引与约束
- 后端API与服务：提供POI查询、附近检索、推荐等能力

章节来源
- [01_crawl_pois.py:1-136](file://data_crawler/01_crawl_pois.py#L1-L136)
- [02_crawl_roads.py:1-191](file://data_crawler/02_crawl_roads.py#L1-L191)
- [03_clean_and_merge.py:1-403](file://data_crawler/03_clean_and_merge.py#L1-L403)
- [04_import_to_db.py:1-218](file://data_crawler/04_import_to_db.py#L1-L218)
- [places.py:1-444](file://backend/api/places.py#L1-L444)
- [nearby.py:1-244](file://backend/services/nearby.py#L1-L244)
- [tables.py:1-113](file://backend/models/tables.py#L1-L113)
- [database.py:1-17](file://backend/models/database.py#L1-L17)
- [schema.sql:1-174](file://data_crawler/schema.sql#L1-L174)

## 架构总览
下图展示了从采集到应用的端到端流程：

```mermaid
sequenceDiagram
participant Dev as "开发者"
participant Cfg as "采集配置(config.py)"
participant Pois as "POI采集(01_crawl_pois.py)"
participant Roads as "道路采集(02_crawl_roads.py)"
participant Clean as "清洗合并(03_clean_and_merge.py)"
participant Import as "导入数据库(04_import_to_db.py)"
participant DB as "MySQL(schema.sql)"
participant API as "后端API(places.py)"
participant Svc as "附近服务(nearby.py)"
Dev->>Cfg : 设置API密钥/参数
Cfg-->>Pois : 提供高德密钥/半径/延迟
Cfg-->>Roads : 提供Overpass延迟/半径
Pois->>Pois : 分页请求周边搜索
Roads->>Roads : Overpass查询+解析
Pois-->>Clean : 输出POI JSON
Roads-->>Clean : 输出道路JSON
Clean->>Import : 输出places/edges JSON
Import->>DB : 批量导入place/edge/scenic
API->>DB : 查询place/推荐/热门
Svc->>DB : 附近检索/区域筛选
```

图表来源
- [01_crawl_pois.py:44-90](file://data_crawler/01_crawl_pois.py#L44-L90)
- [02_crawl_roads.py:59-147](file://data_crawler/02_crawl_roads.py#L59-L147)
- [03_clean_and_merge.py:256-309](file://data_crawler/03_clean_and_merge.py#L256-L309)
- [04_import_to_db.py:60-214](file://data_crawler/04_import_to_db.py#L60-L214)
- [schema.sql:26-101](file://data_crawler/schema.sql#L26-L101)
- [places.py:295-341](file://backend/api/places.py#L295-L341)
- [nearby.py:25-81](file://backend/services/nearby.py#L25-L81)

## 详细组件分析

### 高德地图周边搜索集成
- 接口地址与密钥
  - 通过配置模块加载高德API密钥与周边搜索URL
  - 示例路径：[config.py:7-9](file://data_crawler/config.py#L7-L9)
- 关键参数
  - location：经纬度字符串"经度,纬度"
  - types：建筑/设施typecode集合（以"|"拼接）
  - radius：搜索半径（默认2000米）
  - offset：每页条数（固定25）
  - page：页码（1..8）
  - extensions：基础信息
  - 示例路径：[01_crawl_pois.py:44-56](file://data_crawler/01_crawl_pois.py#L44-L56)
- 分页与终止条件
  - 每页25条，最多8页（200条上限）
  - 当count不足25×page时提前结束
  - 示例路径：[01_crawl_pois.py:59-90](file://data_crawler/01_crawl_pois.py#L59-L90)
- 结果解析
  - 过滤无location的POI
  - 解析location为浮点坐标
  - 提取必要字段并标准化输出
  - 示例路径：[01_crawl_pois.py:59-90](file://data_crawler/01_crawl_pois.py#L59-L90)

```mermaid
flowchart TD
Start(["开始: 输入location, types"]) --> Build["构造请求参数<br/>key/location/types/radius/offset/page/extensions"]
Build --> Request["发送GET请求(timeout=15s)"]
Request --> Status{"状态码=200?"}
Status -- 否 --> Error["抛出HTTP异常"]
Status -- 是 --> Parse["解析JSON: status/count/pois"]
Parse --> CheckStatus{"status==1?"}
CheckStatus -- 否 --> Warn["记录警告: info"]
CheckStatus -- 是 --> Extract["提取POI字段并标准化"]
Extract --> Count{"是否达到count上限?"}
Count -- 是 --> End(["结束"])
Count -- 否 --> Delay["等待REQUEST_DELAY秒"] --> NextPage["page++"] --> Build
```

图表来源
- [01_crawl_pois.py:44-90](file://data_crawler/01_crawl_pois.py#L44-L90)
- [config.py:12-13](file://data_crawler/config.py#L12-L13)

章节来源
- [01_crawl_pois.py:44-90](file://data_crawler/01_crawl_pois.py#L44-L90)
- [config.py:7-13](file://data_crawler/config.py#L7-L13)

### 建筑与设施分类标准
- 建筑类型（前缀110000-141300）
  - 110000及以上：风景名胜相关
  - 120000：商务住宅
  - 140100-141300：科技馆、展览馆、会展中心、美术馆、图书馆、博物馆、档案馆、体育场馆、学校、科研机构
  - 示例路径：[01_crawl_pois.py:19-32](file://data_crawler/01_crawl_pois.py#L19-L32)
- 设施类型（前缀050000-200000）
  - 050000：餐饮服务
  - 060000：购物服务
  - 070000：生活服务
  - 080000：体育休闲
  - 090000：医疗保健
  - 200000：公共设施（含公厕）
  - 示例路径：[01_crawl_pois.py:34-41](file://data_crawler/01_crawl_pois.py#L34-L41)

章节来源
- [01_crawl_pois.py:19-41](file://data_crawler/01_crawl_pois.py#L19-L41)

### typecode映射与清洗
- typecode映射规则
  - 优先匹配前4位（如1101、1402等），得到("building","景点")等
  - 其次回退到前2位（如11、14、05等），得到更粗粒度分类
  - 默认兜底为("facility","其他")
  - 示例路径：[03_clean_and_merge.py:22-76](file://data_crawler/03_clean_and_merge.py#L22-L76)
- 去重策略
  - 同名且距离小于50米视为重复
  - 示例路径：[03_clean_and_merge.py:276-288](file://data_crawler/03_clean_and_merge.py#L276-L288)
- 补齐策略
  - 若建筑数不足20或设施数不足50，按类别随机生成补充POI
  - 示例路径：[03_clean_and_merge.py:142-173](file://data_crawler/03_clean_and_merge.py#L142-L173)

```mermaid
flowchart TD
T0["输入: typecode"] --> P4{"是否存在前4位映射?"}
P4 -- 是 --> Out1["返回映射结果"]
P4 -- 否 --> P2{"是否存在前2位映射?"}
P2 -- 是 --> Out2["返回回退映射"]
P2 -- 否 --> Out3["返回兜底: facility,其他"]
```

图表来源
- [03_clean_and_merge.py:105-112](file://data_crawler/03_clean_and_merge.py#L105-L112)

章节来源
- [03_clean_and_merge.py:22-76](file://data_crawler/03_clean_and_merge.py#L22-L76)
- [03_clean_and_merge.py:142-173](file://data_crawler/03_clean_and_merge.py#L142-L173)
- [03_clean_and_merge.py:276-288](file://data_crawler/03_clean_and_merge.py#L276-L288)

### 分页获取机制与数据解析
- 分页参数
  - offset=25，page=1..8，count阈值判断是否结束
  - 示例路径：[01_crawl_pois.py:59-90](file://data_crawler/01_crawl_pois.py#L59-L90)
- 字段抽取
  - amap_id/name/group/type/typecode/address/lat/lng/distance
  - 示例路径：[01_crawl_pois.py:70-85](file://data_crawler/01_crawl_pois.py#L70-L85)
- 输出格式
  - 每个景区一个JSON文件，包含scenic/buildings/facilities
  - 示例路径：[01_crawl_pois.py:99-107](file://data_crawler/01_crawl_pois.py#L99-L107)

章节来源
- [01_crawl_pois.py:59-107](file://data_crawler/01_crawl_pois.py#L59-L107)

### 道路网络采集与边构建
- Overpass查询
  - 按景区中心点±半径构建BBOX，查询highway类型道路
  - 示例路径：[02_crawl_roads.py:59-71](file://data_crawler/02_crawl_roads.py#L59-L71)
- 响应解析
  - 提取节点与道路，计算相邻节点距离，过滤短边
  - 示例路径：[02_crawl_roads.py:74-104](file://data_crawler/02_crawl_roads.py#L74-L104)
- 容错与轮换
  - 429/502/503/504自动切换节点与指数退避
  - 连续失败节点临时禁用
  - 示例路径：[02_crawl_roads.py:107-147](file://data_crawler/02_crawl_roads.py#L107-L147)

章节来源
- [02_crawl_roads.py:59-147](file://data_crawler/02_crawl_roads.py#L59-L147)

### 清洗合并与边生成
- POI到place映射
  - 按typecode映射为building/facility与category
  - 示例路径：[03_clean_and_merge.py:256-270](file://data_crawler/03_clean_and_merge.py#L256-L270)
- 边生成
  - 将OSM道路端点映射到最近place，生成双向边
  - 对每个节点补充k=3条近邻边保证连通
  - 示例路径：[03_clean_and_merge.py:176-253](file://data_crawler/03_clean_and_merge.py#L176-L253)
- 输出
  - places.json与edges.json，供导入使用
  - 示例路径：[03_clean_and_merge.py:384-388](file://data_crawler/03_clean_and_merge.py#L384-L388)

章节来源
- [03_clean_and_merge.py:176-253](file://data_crawler/03_clean_and_merge.py#L176-L253)
- [03_clean_and_merge.py:384-388](file://data_crawler/03_clean_and_merge.py#L384-L388)

### 导入库与数据库设计
- 数据库建表
  - scenic_area、place、edge等核心表
  - 索引覆盖常用查询字段
  - 示例路径：[schema.sql:26-101](file://data_crawler/schema.sql#L26-L101)
- 批量导入
  - 分批写入，避免超时与内存压力
  - 自动去重与校验
  - 示例路径：[04_import_to_db.py:131-186](file://data_crawler/04_import_to_db.py#L131-L186)
- 后端配置
  - DATABASE_URL、分页参数等
  - 示例路径：[config.py:4-25](file://backend/core/config.py#L4-L25)

章节来源
- [schema.sql:26-101](file://data_crawler/schema.sql#L26-L101)
- [04_import_to_db.py:131-186](file://data_crawler/04_import_to_db.py#L131-L186)
- [config.py:4-25](file://backend/core/config.py#L4-L25)

### 后端API与附近查询服务
- POI查询API
  - 支持分页、分类过滤、类型过滤（building/facility）
  - 示例路径：[places.py:344-397](file://backend/api/places.py#L344-L397)
- 附近检索服务
  - 基于经纬度与半径的范围查询
  - 支持place与scenic两类
  - 示例路径：[nearby.py:25-81](file://backend/services/nearby.py#L25-L81)
- 数据模型
  - Place/ScenicArea/Edge等ORM模型
  - 示例路径：[tables.py:40-73](file://backend/models/tables.py#L40-L73)

章节来源
- [places.py:344-397](file://backend/api/places.py#L344-L397)
- [nearby.py:25-81](file://backend/services/nearby.py#L25-L81)
- [tables.py:40-73](file://backend/models/tables.py#L40-L73)

## 依赖分析
- 采集层依赖
  - requests：HTTP请求
  - python-dotenv：加载.env中的API密钥
  - 示例路径：[requirements.txt:1-4](file://data_crawler/requirements.txt#L1-L4)
- 后端依赖
  - sqlalchemy：ORM与数据库访问
  - 示例路径：[database.py:1-17](file://backend/models/database.py#L1-L17)

```mermaid
graph LR
Req["requirements.txt"] --> R1["requests"]
Req --> R2["python-dotenv"]
Req --> R3["pymysql/sqlalchemy"]
Cfg["data_crawler/config.py"] --> K["AMAP_API_KEY"]
Cfg --> U["AMAP_AROUND_SEARCH"]
Cfg --> D["REQUEST_DELAY"]
API["backend/api/places.py"] --> DBM["models/tables.py"]
API --> DBI["models/database.py"]
SVC["backend/services/nearby.py"] --> DBM
SVC --> DBI
```

图表来源
- [requirements.txt:1-4](file://data_crawler/requirements.txt#L1-L4)
- [config.py:7-13](file://data_crawler/config.py#L7-L13)
- [database.py:1-17](file://backend/models/database.py#L1-L17)

章节来源
- [requirements.txt:1-4](file://data_crawler/requirements.txt#L1-L4)
- [config.py:7-13](file://data_crawler/config.py#L7-L13)
- [database.py:1-17](file://backend/models/database.py#L1-L17)

## 性能考虑
- 请求频率控制
  - REQUEST_DELAY默认0.3秒，避免触发限流
  - Overpass延迟默认2.0秒，配合指数退避
  - 示例路径：[config.py:12-14](file://data_crawler/config.py#L12-L14)
- 分页与上限
  - 每页25条，最多8页（200条），减少无效请求
  - 示例路径：[01_crawl_pois.py:62-89](file://data_crawler/01_crawl_pois.py#L62-L89)
- 批量导入
  - 批大小1000，降低事务开销
  - 示例路径：[04_import_to_db.py:30-57](file://data_crawler/04_import_to_db.py#L30-L57)
- 索引优化
  - place与scenic_area常见查询字段建立索引
  - 示例路径：[schema.sql:44-71](file://data_crawler/schema.sql#L44-L71)

## 故障排查指南
- API密钥问题
  - 确认.env中AMAP_API_KEY已正确设置
  - 示例路径：[config.py](file://data_crawler/config.py#L7)
- 请求超时/限流
  - 增大timeout与REQUEST_DELAY
  - 观察429/5xx响应并启用指数退避
  - 示例路径：[02_crawl_roads.py:114-127](file://data_crawler/02_crawl_roads.py#L114-L127)
- 数据缺失
  - 检查scenic_list.json是否存在
  - 确认POIs/roads目录存在且可写
  - 示例路径：[01_crawl_pois.py:110-114](file://data_crawler/01_crawl_pois.py#L110-L114)
- 导入库失败
  - 检查DATABASE_URL与数据库权限
  - 确认schema.sql已执行
  - 示例路径：[04_import_to_db.py:40-52](file://data_crawler/04_import_to_db.py#L40-L52)

章节来源
- [config.py](file://data_crawler/config.py#L7)
- [02_crawl_roads.py:114-127](file://data_crawler/02_crawl_roads.py#L114-L127)
- [01_crawl_pois.py:110-114](file://data_crawler/01_crawl_pois.py#L110-L114)
- [04_import_to_db.py:40-52](file://data_crawler/04_import_to_db.py#L40-L52)

## 结论
本方案以高德周边搜索为核心，结合OSM道路数据，实现了从POI采集、清洗合并到数据库入库的完整链路。通过合理的分页策略、请求延时与容错机制，有效规避了反爬虫限制；通过typecode映射与补齐策略，保证了数据质量与完整性。后端API与服务层提供了灵活的查询与推荐能力，支撑上层应用开发。

## 附录

### 配置项说明
- 高德API
  - AMAP_API_KEY：高德Web服务Key
  - AMAP_AROUND_SEARCH：周边搜索接口URL
  - 示例路径：[config.py:7-9](file://data_crawler/config.py#L7-L9)
- 采集参数
  - POI_SEARCH_RADIUS：搜索半径（米）
  - REQUEST_DELAY：请求间隔（秒）
  - 示例路径：[config.py:12-13](file://data_crawler/config.py#L12-L13)
- 目录路径
  - DATA_DIR/POIS_DIR/ROADS_DIR/FINAL_DIR：数据目录
  - 示例路径：[config.py:16-20](file://data_crawler/config.py#L16-L20)

章节来源
- [config.py:7-20](file://data_crawler/config.py#L7-L20)

### API参考（后端）
- POI列表与详情
  - GET /api/places/：分页查询place
  - GET /api/places/{place_id}：获取详情
  - 示例路径：[places.py:344-443](file://backend/api/places.py#L344-L443)
- 附近检索
  - GET /api/places/nearby：按节点与半径查询附近place
  - 示例路径：[places.py:295-341](file://backend/api/places.py#L295-L341)
- 附近服务
  - nearby.py提供通用附近查询函数
  - 示例路径：[nearby.py:25-81](file://backend/services/nearby.py#L25-L81)

章节来源
- [places.py:295-443](file://backend/api/places.py#L295-L443)
- [nearby.py:25-81](file://backend/services/nearby.py#L25-L81)