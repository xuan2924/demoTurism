# 用户认证API

<cite>
**本文档引用的文件**
- [backend/api/auth.py](file://backend/api/auth.py)
- [backend/core/auth.py](file://backend/core/auth.py)
- [backend/schemas/dto.py](file://backend/schemas/dto.py)
- [backend/models/database.py](file://backend/models/database.py)
- [backend/models/tables.py](file://backend/models/tables.py)
- [backend/core/config.py](file://backend/core/config.py)
- [backend/main.py](file://backend/main.py)
- [frontend/src/api/auth.js](file://frontend/src/api/auth.js)
- [frontend/src/api/http.js](file://frontend/src/api/http.js)
- [frontend/src/stores/user.js](file://frontend/src/stores/user.js)
- [frontend/src/views/Login.vue](file://frontend/src/views/Login.vue)
- [frontend/src/views/Register.vue](file://frontend/src/views/Register.vue)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件为“个性化旅游系统”的用户认证API详细文档，覆盖完整的认证流程：登录、注册、信息获取、资料更新、登出与令牌刷新。文档重点说明JWT令牌的生成、验证与刷新机制，包括安全配置与过期时间管理；解释用户凭据验证、密码加密存储、会话管理等安全措施；提供具体API端点实现示例（请求参数校验、响应数据格式、错误处理策略）；说明认证中间件的使用与权限控制机制，并给出常见认证问题的排查与解决方案。

## 项目结构
后端基于FastAPI构建，认证相关代码主要分布在以下模块：
- API层：定义认证路由与控制器，负责请求处理与响应封装
- 核心层：实现JWT生成/验证、密码哈希、用户查询与创建等核心逻辑
- 数据模型层：定义数据库表结构与ORM映射
- 配置层：集中管理数据库、JWT、CORS等配置项
- 前端层：提供Axios拦截器、Pinia状态管理与视图组件，统一处理认证态与请求头

```mermaid
graph TB
subgraph "后端"
A["main.py<br/>应用入口与全局异常处理"]
B["api/auth.py<br/>认证路由与控制器"]
C["core/auth.py<br/>JWT与密码处理"]
D["schemas/dto.py<br/>数据传输对象"]
E["models/database.py<br/>数据库引擎与会话"]
F["models/tables.py<br/>用户表模型"]
G["core/config.py<br/>配置管理"]
end
subgraph "前端"
H["api/http.js<br/>Axios拦截器"]
I["api/auth.js<br/>认证API封装"]
J["stores/user.js<br/>用户状态管理"]
K["views/Login.vue<br/>登录页"]
L["views/Register.vue<br/>注册页"]
end
A --> B
B --> C
B --> D
B --> E
B --> F
C --> G
E --> G
H --> I
I --> J
J --> K
J --> L
```

**图表来源**
- [backend/main.py:59-114](file://backend/main.py#L59-L114)
- [backend/api/auth.py:18-194](file://backend/api/auth.py#L18-L194)
- [backend/core/auth.py:1-83](file://backend/core/auth.py#L1-L83)
- [backend/schemas/dto.py:1-205](file://backend/schemas/dto.py#L1-L205)
- [backend/models/database.py:1-17](file://backend/models/database.py#L1-L17)
- [backend/models/tables.py:6-17](file://backend/models/tables.py#L6-L17)
- [backend/core/config.py:4-31](file://backend/core/config.py#L4-L31)
- [frontend/src/api/http.js:1-86](file://frontend/src/api/http.js#L1-L86)
- [frontend/src/api/auth.js:1-39](file://frontend/src/api/auth.js#L1-L39)
- [frontend/src/stores/user.js:1-97](file://frontend/src/stores/user.js#L1-L97)
- [frontend/src/views/Login.vue:118-235](file://frontend/src/views/Login.vue#L118-L235)
- [frontend/src/views/Register.vue:162-264](file://frontend/src/views/Register.vue#L162-L264)

**章节来源**
- [backend/main.py:59-114](file://backend/main.py#L59-L114)
- [backend/api/auth.py:18-194](file://backend/api/auth.py#L18-L194)
- [frontend/src/api/http.js:1-86](file://frontend/src/api/http.js#L1-L86)

## 核心组件
- 认证路由与控制器（后端）
  - 定义认证相关端点：登录、注册、获取当前用户信息、更新资料、登出、刷新令牌
  - 使用HTTP Bearer认证，依赖数据库会话与用户模型
- JWT与密码处理（后端）
  - 密码使用bcrypt进行哈希与验证，支持超长密码截断与降级策略
  - JWT使用HS256算法，支持自定义过期时间
- 数据传输对象（DTO）
  - 定义用户登录、注册、更新、响应及通用API响应结构，含字段长度与格式约束
- 数据模型与数据库
  - 用户表包含唯一用户名与邮箱、密码哈希、兴趣标签与创建时间
  - 数据库会话管理与依赖注入
- 配置管理
  - 集中管理数据库URL、JWT密钥、算法、过期时间、CORS、分页等配置
- 前端拦截器与状态管理
  - Axios请求自动附加Authorization头，响应统一封装与错误提示
  - Pinia管理token与用户信息，登录成功后持久化至localStorage

**章节来源**
- [backend/api/auth.py:18-194](file://backend/api/auth.py#L18-L194)
- [backend/core/auth.py:10-83](file://backend/core/auth.py#L10-L83)
- [backend/schemas/dto.py:6-34](file://backend/schemas/dto.py#L6-L34)
- [backend/models/tables.py:6-17](file://backend/models/tables.py#L6-L17)
- [backend/models/database.py:11-17](file://backend/models/database.py#L11-L17)
- [backend/core/config.py:4-31](file://backend/core/config.py#L4-L31)
- [frontend/src/api/http.js:15-83](file://frontend/src/api/http.js#L15-L83)
- [frontend/src/stores/user.js:5-97](file://frontend/src/stores/user.js#L5-L97)

## 架构总览
认证系统采用“前后端分离 + JWT无状态会话”的架构模式。后端通过FastAPI提供REST API，前端通过Axios统一发起请求并在拦截器中自动携带JWT令牌。JWT由后端生成并签名，前端本地存储token并通过请求头传递给后端。后端在每个受保护端点通过依赖注入解析JWT并获取当前用户。

```mermaid
sequenceDiagram
participant FE as "前端应用"
participant AX as "Axios拦截器"
participant API as "认证API"
participant CORE as "JWT/密码核心"
participant DB as "数据库"
FE->>AX : "发起登录请求"
AX->>API : "POST /api/v1/auth/login"
API->>CORE : "验证用户名与密码"
CORE->>DB : "查询用户并比对哈希"
DB-->>CORE : "返回用户记录"
CORE-->>API : "生成JWT令牌"
API-->>FE : "返回{token, user, expires_in}"
FE->>AX : "后续请求携带Authorization : Bearer token"
AX->>API : "携带令牌访问受保护接口"
API->>CORE : "验证JWT并解析用户ID"
CORE-->>API : "返回用户信息"
API-->>FE : "返回用户数据"
```

**图表来源**
- [backend/api/auth.py:49-79](file://backend/api/auth.py#L49-L79)
- [backend/core/auth.py:49-56](file://backend/core/auth.py#L49-L56)
- [frontend/src/api/http.js:15-31](file://frontend/src/api/http.js#L15-L31)

**章节来源**
- [backend/api/auth.py:18-194](file://backend/api/auth.py#L18-L194)
- [backend/core/auth.py:29-47](file://backend/core/auth.py#L29-L47)
- [frontend/src/api/http.js:15-31](file://frontend/src/api/http.js#L15-L31)

## 详细组件分析

### 认证API端点定义
- 登录（POST /api/v1/auth/login）
  - 请求体：用户名与密码
  - 成功响应：包含JWT令牌、过期秒数与用户信息
  - 失败响应：401未授权（用户名或密码错误）
- 注册（POST /api/v1/auth/register）
  - 请求体：用户名、邮箱、密码与可选兴趣标签
  - 成功响应：返回创建的用户信息
  - 失败响应：400用户名或邮箱已存在
- 获取当前用户信息（GET /api/v1/auth/me）
  - 请求头：Authorization: Bearer <token>
  - 成功响应：当前用户信息
  - 失败响应：401未验证凭据
- 更新用户资料（PUT /api/v1/auth/profile）
  - 请求体：可选字段（用户名、邮箱、兴趣标签）
  - 成功响应：更新后的用户信息
  - 失败响应：400用户名或邮箱被占用
- 登出（POST /api/v1/auth/logout）
  - 请求头：Authorization: Bearer <token>
  - 成功响应：登出成功消息（客户端需清理本地token）
- 刷新令牌（POST /api/v1/auth/refresh）
  - 请求头：Authorization: Bearer <token>
  - 成功响应：新的JWT令牌与用户信息
  - 失败响应：401未验证凭据

**章节来源**
- [backend/api/auth.py:49-79](file://backend/api/auth.py#L49-L79)
- [backend/api/auth.py:81-109](file://backend/api/auth.py#L81-L109)
- [backend/api/auth.py:111-122](file://backend/api/auth.py#L111-L122)
- [backend/api/auth.py:124-166](file://backend/api/auth.py#L124-L166)
- [backend/api/auth.py:168-171](file://backend/api/auth.py#L168-L171)
- [backend/api/auth.py:173-193](file://backend/api/auth.py#L173-L193)

### JWT令牌生成、验证与刷新机制
- 令牌生成
  - 使用HS256算法，密钥来自配置，过期时间默认为30天
  - 将用户ID作为sub声明，附加exp过期时间
- 令牌验证
  - 解析并验证签名，失败则返回401
  - 从payload提取用户ID，查询数据库确认用户存在
- 令牌刷新
  - 在刷新端点中重新生成相同过期策略的新令牌
- 安全配置
  - SECRET_KEY与ALGORITHM在配置中集中管理
  - ACCESS_TOKEN_EXPIRE_MINUTES可按需调整

```mermaid
flowchart TD
Start(["开始"]) --> Gen["生成JWT令牌<br/>设置exp过期时间"]
Gen --> Verify["验证JWT令牌<br/>解码并校验签名"]
Verify --> Valid{"验证通过？"}
Valid --> |否| Unauthorized["返回401未授权"]
Valid --> |是| Extract["提取用户ID(sub)"]
Extract --> LoadUser["查询用户是否存在"]
LoadUser --> Found{"用户存在？"}
Found --> |否| Unauthorized
Found --> |是| Success["返回用户信息/继续处理"]
```

**图表来源**
- [backend/core/auth.py:29-47](file://backend/core/auth.py#L29-L47)
- [backend/api/auth.py:21-47](file://backend/api/auth.py#L21-L47)
- [backend/core/config.py:8-11](file://backend/core/config.py#L8-L11)

**章节来源**
- [backend/core/auth.py:29-47](file://backend/core/auth.py#L29-L47)
- [backend/api/auth.py:21-47](file://backend/api/auth.py#L21-L47)
- [backend/core/config.py:8-11](file://backend/core/config.py#L8-L11)

### 用户凭据验证与密码加密存储
- 凭据验证
  - 先按用户名查询用户，再使用bcrypt验证密码哈希
- 密码哈希
  - bcrypt有72字节限制，超过则截断；若仍异常则使用降级密码
- 存储
  - 用户表保存password_hash字段，不存储明文密码

```mermaid
flowchart TD
A["接收用户名与密码"] --> B["按用户名查询用户"]
B --> C{"找到用户？"}
C --> |否| D["返回认证失败"]
C --> |是| E["使用bcrypt验证密码哈希"]
E --> F{"验证通过？"}
F --> |否| D
F --> |是| G["返回用户对象"]
```

**图表来源**
- [backend/core/auth.py:49-56](file://backend/core/auth.py#L49-L56)
- [backend/models/tables.py:10-12](file://backend/models/tables.py#L10-L12)

**章节来源**
- [backend/core/auth.py:12-27](file://backend/core/auth.py#L12-L27)
- [backend/core/auth.py:49-56](file://backend/core/auth.py#L49-L56)
- [backend/models/tables.py:10-12](file://backend/models/tables.py#L10-L12)

### 会话管理与权限控制
- 会话管理
  - 采用JWT无状态会话，后端不维护会话状态
  - 前端通过localStorage存储token，Axios拦截器自动附加Authorization头
- 权限控制
  - 受保护端点通过依赖注入解析当前用户，未提供有效令牌或验证失败返回401
- 错误处理
  - 全局异常处理器将HTTP异常与通用异常统一封装为APIResponse格式

```mermaid
sequenceDiagram
participant U as "用户"
participant S as "状态管理"
participant H as "HTTP拦截器"
participant R as "受保护路由"
participant M as "中间件(get_current_user)"
U->>S : "登录成功，保存token"
S->>H : "后续请求携带token"
H->>R : "请求带Authorization头"
R->>M : "解析JWT并获取用户"
M-->>R : "返回当前用户或抛出401"
R-->>U : "返回受保护数据"
```

**图表来源**
- [frontend/src/stores/user.js:12-19](file://frontend/src/stores/user.js#L12-L19)
- [frontend/src/api/http.js:15-31](file://frontend/src/api/http.js#L15-L31)
- [backend/api/auth.py:21-47](file://backend/api/auth.py#L21-L47)

**章节来源**
- [frontend/src/stores/user.js:5-97](file://frontend/src/stores/user.js#L5-L97)
- [frontend/src/api/http.js:15-83](file://frontend/src/api/http.js#L15-L83)
- [backend/api/auth.py:21-47](file://backend/api/auth.py#L21-L47)
- [backend/main.py:75-99](file://backend/main.py#L75-L99)

### 前端集成与使用示例
- Axios拦截器
  - 自动读取store中的token并添加到Authorization头
  - 统一处理响应格式与错误提示，401时触发登出并跳转登录页
- 认证API封装
  - 提供login、register、getUserInfo、updateProfile、refreshToken、logout方法
- 登录/注册视图
  - 登录页与注册页分别调用store封装的方法，处理表单校验与路由跳转

```mermaid
sequenceDiagram
participant V as "登录视图"
participant S as "用户状态"
participant A as "认证API"
participant H as "HTTP拦截器"
V->>S : "调用login(credentials)"
S->>A : "POST /auth/login"
A-->>S : "返回{token, user}"
S->>H : "保存token并写入localStorage"
H-->>V : "后续请求自动携带Authorization头"
```

**图表来源**
- [frontend/src/views/Login.vue:170-198](file://frontend/src/views/Login.vue#L170-L198)
- [frontend/src/stores/user.js:35-50](file://frontend/src/stores/user.js#L35-L50)
- [frontend/src/api/auth.js:4-7](file://frontend/src/api/auth.js#L4-L7)
- [frontend/src/api/http.js:15-31](file://frontend/src/api/http.js#L15-L31)

**章节来源**
- [frontend/src/api/http.js:15-83](file://frontend/src/api/http.js#L15-L83)
- [frontend/src/api/auth.js:1-39](file://frontend/src/api/auth.js#L1-L39)
- [frontend/src/stores/user.js:35-50](file://frontend/src/stores/user.js#L35-L50)
- [frontend/src/views/Login.vue:170-198](file://frontend/src/views/Login.vue#L170-L198)
- [frontend/src/views/Register.vue:239-264](file://frontend/src/views/Register.vue#L239-L264)

## 依赖关系分析
- 后端模块耦合
  - API层依赖核心层（JWT与密码）、数据层（数据库与模型）、配置层（设置）
  - 核心层仅依赖配置与数据库会话，内聚性高
- 前端模块耦合
  - 视图组件依赖状态管理，状态管理依赖API封装，API封装依赖HTTP拦截器
- 外部依赖
  - FastAPI、SQLAlchemy、Pydantic、Passlib、python-jose

```mermaid
graph LR
API["api/auth.py"] --> CORE["core/auth.py"]
API --> SCHEMA["schemas/dto.py"]
API --> DBMOD["models/database.py"]
API --> TABLES["models/tables.py"]
CORE --> CONF["core/config.py"]
DBMOD --> CONF
HTTP["frontend/api/http.js"] --> AUTHAPI["frontend/api/auth.js"]
AUTHAPI --> USERSTORE["frontend/stores/user.js"]
```

**图表来源**
- [backend/api/auth.py:11-16](file://backend/api/auth.py#L11-L16)
- [backend/core/auth.py:1-8](file://backend/core/auth.py#L1-L8)
- [backend/schemas/dto.py:1-3](file://backend/schemas/dto.py#L1-L3)
- [backend/models/database.py:1-4](file://backend/models/database.py#L1-L4)
- [backend/models/tables.py:1-4](file://backend/models/tables.py#L1-L4)
- [backend/core/config.py:4-11](file://backend/core/config.py#L4-L11)
- [frontend/src/api/http.js:1-5](file://frontend/src/api/http.js#L1-L5)
- [frontend/src/api/auth.js:1](file://frontend/src/api/auth.js#L1)
- [frontend/src/stores/user.js:1-4](file://frontend/src/stores/user.js#L1-L4)

**章节来源**
- [backend/api/auth.py:11-16](file://backend/api/auth.py#L11-L16)
- [backend/core/auth.py:1-8](file://backend/core/auth.py#L1-L8)
- [frontend/src/api/http.js:1-5](file://frontend/src/api/http.js#L1-L5)
- [frontend/src/api/auth.js:1](file://frontend/src/api/auth.js#L1)
- [frontend/src/stores/user.js:1-4](file://frontend/src/stores/user.js#L1-L4)

## 性能考虑
- JWT令牌大小
  - 仅包含sub与exp等必要字段，体积小，适合频繁携带
- 密码哈希成本
  - bcrypt默认成本较高，建议在生产环境评估并发场景下的CPU开销
- 数据库查询
  - 用户名与邮箱均建立唯一索引，查询效率高
- 会话无状态
  - 无需Redis等外部缓存，部署简单，但需注意令牌泄露风险

## 故障排查指南
- 401未授权
  - 检查前端是否正确在Authorization头中携带Bearer token
  - 检查后端verify_token是否能正常解码，确认SECRET_KEY与ALGORITHM配置一致
  - 检查ACCESS_TOKEN_EXPIRE_MINUTES是否过短导致频繁过期
- 令牌过期
  - 前端应在401时引导用户重新登录，或在支持时调用刷新令牌接口
  - 后端刷新端点会生成新的令牌，前端需更新localStorage
- 用户名/邮箱冲突
  - 注册或更新资料时若返回400，检查是否已被其他用户使用
- 密码长度/格式问题
  - bcrypt对密码长度有限制，确保不超过72字节；必要时截断或提示用户修改密码

**章节来源**
- [frontend/src/api/http.js:50-82](file://frontend/src/api/http.js#L50-L82)
- [backend/api/auth.py:32-41](file://backend/api/auth.py#L32-L41)
- [backend/core/config.py:8-11](file://backend/core/config.py#L8-L11)
- [backend/api/auth.py:84-96](file://backend/api/auth.py#L84-L96)
- [backend/api/auth.py:133-149](file://backend/api/auth.py#L133-L149)

## 结论
本认证体系以JWT为核心，结合bcrypt密码哈希与Pydantic数据校验，实现了安全、清晰且易于扩展的用户认证流程。后端通过FastAPI提供REST API，前端通过Axios拦截器与Pinia状态管理实现统一的认证态维护。建议在生产环境中强化密钥管理、启用HTTPS、定期轮换密钥，并考虑引入黑名单机制或短期刷新令牌策略以进一步提升安全性。

## 附录

### API端点一览与响应格式
- 通用响应结构
  - 字段：code、msg、data
  - 成功：code=200，msg通常为"ok"
  - 失败：code为HTTP状态码，msg为错误描述
- 登录
  - 请求：{username, password}
  - 成功响应：{token, expires_in, user:{id, username, email, interests, created_at}}
- 注册
  - 请求：{username, email, password, interests?}
  - 成功响应：{id, username, email, interests, created_at}
- 获取当前用户信息
  - 请求：Authorization: Bearer <token>
  - 成功响应：同上user结构
- 更新资料
  - 请求：{username?, email?, interests?}
  - 成功响应：更新后的user结构
- 登出
  - 请求：Authorization: Bearer <token>
  - 成功响应：{message:"登出成功"}
- 刷新令牌
  - 请求：Authorization: Bearer <token>
  - 成功响应：{token, expires_in, user}

**章节来源**
- [backend/schemas/dto.py:194-205](file://backend/schemas/dto.py#L194-L205)
- [backend/api/auth.py:49-79](file://backend/api/auth.py#L49-L79)
- [backend/api/auth.py:81-109](file://backend/api/auth.py#L81-L109)
- [backend/api/auth.py:111-122](file://backend/api/auth.py#L111-L122)
- [backend/api/auth.py:124-166](file://backend/api/auth.py#L124-L166)
- [backend/api/auth.py:168-171](file://backend/api/auth.py#L168-L171)
- [backend/api/auth.py:173-193](file://backend/api/auth.py#L173-L193)