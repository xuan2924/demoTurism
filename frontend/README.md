# 个性化旅游系统 - 前端

基于 Vue 3 + Element Plus 的个性化旅游系统前端应用。

## 技术栈

- **框架**: Vue 3.4+ (Composition API)
- **状态管理**: Pinia 2.1+
- **路由**: Vue Router 4.2+
- **UI组件**: Element Plus 2.4+
- **地图**: Leaflet.js 1.9+
- **HTTP客户端**: Axios 1.6+
- **构建工具**: Vite 5.0+
- **开发工具**: ESLint, Prettier

## 项目结构

```
frontend/
├── public/                 # 静态资源
├── src/
│   ├── api/              # API接口模块
│   │   ├── auth.js       # 认证相关API
│   │   ├── diary.js      # 日记相关API
│   │   ├── food.js       # 美食相关API
│   │   ├── http.js       # HTTP封装
│   │   ├── nearby.js     # 附近设施API
│   │   ├── places.js     # 景点相关API
│   │   └── route.js      # 路线相关API
│   ├── components/       # 通用组件
│   │   ├── DiaryEditor.vue    # 日记编辑器
│   │   ├── MapCanvas.vue      # 地图画布
│   │   ├── PlaceCard.vue      # 景点卡片
│   │   └── RoutePanel.vue     # 路线面板
│   ├── constants/        # 常量配置
│   │   └── index.js
│   ├── router/           # 路由配置
│   │   └── index.js
│   ├── stores/           # Pinia状态管理
│   │   ├── map.js        # 地图状态
│   │   ├── route.js      # 路线状态
│   │   └── user.js       # 用户状态
│   ├── styles/           # 样式文件
│   │   ├── main.scss
│   │   └── variables.scss
│   ├── utils/            # 工具函数
│   │   └── index.js
│   ├── views/            # 页面组件
│   │   ├── DiaryDetail.vue   # 日记详情
│   │   ├── DiaryList.vue     # 日记列表
│   │   ├── FoodList.vue      # 美食列表
│   │   ├── Home.vue          # 首页
│   │   ├── Login.vue         # 登录页
│   │   ├── Map.vue           # 地图页
│   │   ├── NotFound.vue      # 404页
│   │   └── Register.vue      # 注册页
│   ├── App.vue           # 根组件
│   └── main.js           # 入口文件
├── index.html            # HTML模板
├── package.json          # 项目配置
├── vite.config.js        # Vite配置
└── README.md             # 项目说明
```

## 功能特性

### 🗺️ 地图导航
- 基于 Leaflet.js 的交互式地图
- 支持多种路线规划策略（最短距离、最短时间、混合交通）
- 实时路线渲染和导航
- 景点标注和信息展示
- 附近设施查询

### 📝 日记管理
- 富文本日记编辑器
- 图片上传和管理
- 日记分享和互动
- 评论和评分系统
- 个人日记收藏

### 🍜 美食推荐
- 个性化美食推荐
- 餐厅信息展示
- 菜系和价格筛选
- 用户评价和评分
- 位置导航

### 👤 用户系统
- 用户注册和登录
- 个人资料管理
- 兴趣标签设置
- 收藏和历史记录

## 快速开始

### 环境要求
- Node.js 16+
- npm 或 yarn

### 安装依赖
```bash
npm install
```

### 开发模式
```bash
npm run dev
```

### 构建生产版本
```bash
npm run build
```

### 预览生产版本
```bash
npm run preview
```

### 代码检查
```bash
npm run lint
```

### 代码格式化
```bash
npm run format
```

## API 接口

项目遵循 RESTful API 设计规范，所有接口统一响应格式：

```json
{
  "code": 200,
  "data": { ... },
  "msg": "ok"
}
```

### 主要接口模块

#### 认证模块 (`/api/v1/auth`)
- `POST /login` - 用户登录
- `POST /register` - 用户注册
- `GET /me` - 获取用户信息
- `PUT /profile` - 更新用户资料

#### 景点模块 (`/api/v1/places`)
- `GET /` - 获取景点列表
- `GET /recommend` - 获取推荐景点
- `GET /search` - 搜索景点
- `GET /{id}` - 获取景点详情

#### 路线模块 (`/api/v1/route`)
- `POST /plan` - 路线规划
- `GET /indoor` - 室内导航
- `POST /save` - 保存路线

#### 日记模块 (`/api/v1/diary`)
- `GET /` - 获取日记列表
- `POST /` - 创建日记
- `GET /{id}` - 获取日记详情
- `PUT /{id}` - 更新日记
- `DELETE /{id}` - 删除日记

#### 美食模块 (`/api/v1/food`)
- `GET /` - 获取美食列表
- `GET /recommend` - 获取推荐美食
- `GET /{id}` - 获取美食详情

## 状态管理

使用 Pinia 进行状态管理，主要包含以下 Store：

### User Store (`stores/user.js`)
- 用户信息管理
- 登录状态管理
- 兴趣标签管理

### Map Store (`stores/map.js`)
- 地图实例管理
- 当前中心点管理
- 选中景点管理
- 图层显示控制

### Route Store (`stores/route.js`)
- 路线数据管理
- 路线策略设置
- 路线历史记录

## 组件设计

### 通用组件

#### MapCanvas
- 地图渲染和交互
- 景点标记管理
- 路线绘制
- 图层控制

#### PlaceCard
- 景点信息展示
- 收藏和分享功能
- 响应式设计

#### RoutePanel
- 路线规划界面
- 策略选择
- 结果展示

#### DiaryEditor
- 富文本编辑
- 图片上传
- 自动保存

## 样式设计

### 设计原则
- 响应式设计，支持移动端和桌面端
- 遵循 Element Plus 设计规范
- 使用 SCSS 进行样式管理
- 统一的颜色和字体规范

### 主要变量
```scss
$primary-color: #409EFF;
$success-color: #67C23A;
$warning-color: #E6A23C;
$danger-color: #F56C6C;
$info-color: #909399;
```

## 工具函数

项目提供了丰富的工具函数，包括：

- 格式化函数（数字、距离、时间、日期）
- 防抖和节流函数
- 深拷贝和唯一ID生成
- 本地存储工具
- 图片压缩
- 地理位置相关
- 颜色工具

## 开发规范

### 代码规范
- 使用 ESLint 进行代码检查
- 使用 Prettier 进行代码格式化
- 遵循 Vue 3 Composition API 最佳实践
- 使用 TypeScript 类型注解（可选）

### 组件规范
- 组件名使用 PascalCase
- Props 使用 camelCase
- Events 使用 kebab-case
- 使用 Composition API 组织代码

### 提交规范
- feat: 新功能
- fix: 修复bug
- docs: 文档更新
- style: 代码格式调整
- refactor: 代码重构
- test: 测试相关
- chore: 构建过程或辅助工具的变动

## 部署

### 开发环境
```bash
npm run dev
```

### 生产环境
```bash
npm run build
```

构建产物位于 `dist/` 目录，可以部署到任何静态文件服务器。

## 浏览器支持

- Chrome >= 87
- Firefox >= 78
- Safari >= 14
- Edge >= 88

## 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 项目Issues: [GitHub Issues](https://github.com/your-repo/issues)
- 邮箱: your-email@example.com

## 更新日志

### v1.0.0 (2025-01-01)
- 初始版本发布
- 实现基础地图功能
- 实现用户认证系统
- 实现日记管理功能
- 实现美食推荐功能
