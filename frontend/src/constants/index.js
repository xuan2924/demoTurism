// API 基础配置
export const API_CONFIG = {
  BASE_URL: '/api/v1',
  TIMEOUT: 10000,
  RETRY_COUNT: 3
}

// 地图配置
export const MAP_CONFIG = {
  DEFAULT_CENTER: [39.9042, 116.4074], // 北京坐标
  DEFAULT_ZOOM: 13,
  MIN_ZOOM: 3,
  MAX_ZOOM: 19,
  TILE_URL: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
  ATTRIBUTION: '© OpenStreetMap contributors'
}

// 路线颜色配置
export const ROUTE_COLORS = {
  walk: '#2E75B6',      // 步行 - 蓝色
  bike: '#1D6A39',      // 骑行 - 绿色
  cart: '#E67E22',      // 观光车 - 橙色
  default: '#2E75B6'    // 默认 - 蓝色
}

// 景点类型配置
export const PLACE_TYPES = {
  scenic: {
    label: '景点',
    color: 'primary',
    icon: 'scenic'
  },
  building: {
    label: '建筑',
    color: 'success',
    icon: 'building'
  },
  facility: {
    label: '设施',
    color: 'warning',
    icon: 'facility'
  },
  junction: {
    label: '路口',
    color: 'info',
    icon: 'junction'
  }
}

// 路线策略配置
export const ROUTE_STRATEGIES = {
  distance: {
    label: '最短距离',
    description: '优先选择距离最短的路线'
  },
  time: {
    label: '最短时间',
    description: '优先选择用时最少的路线'
  },
  multimodal: {
    label: '混合交通',
    description: '结合多种交通方式的智能路线'
  }
}

// 交通工具配置
export const VEHICLES = {
  walk: {
    label: '步行',
    speed: 1.4, // m/s
    icon: 'walk'
  },
  bike: {
    label: '骑行',
    speed: 4.2, // m/s
    icon: 'bike'
  },
  cart: {
    label: '观光车',
    speed: 2.8, // m/s
    icon: 'cart'
  }
}

// 美食分类配置
export const FOOD_CATEGORIES = [
  '特色小吃', '地方菜', '火锅', '烧烤', '海鲜',
  '素食', '甜品', '饮品', '快餐', '西餐'
]

// 菜系配置
export const CUISINES = [
  '川菜', '粤菜', '湘菜', '鲁菜', '苏菜',
  '浙菜', '闽菜', '徽菜', '京菜', '本帮菜',
  '东北菜', '西北菜', '云南菜', '贵州菜', '新疆菜'
]

// 兴趣标签配置
export const INTEREST_TAGS = [
  '历史文化', '自然风光', '美食探索', '摄影打卡',
  '徒步登山', '海滨度假', '城市观光', '主题公园',
  '博物馆', '艺术文化', '购物娱乐', '民俗体验'
]

// 价格区间配置
export const PRICE_RANGES = {
  low: {
    label: '经济实惠',
    range: '0-50',
    color: '#67C23A'
  },
  medium: {
    label: '中等消费',
    range: '50-200',
    color: '#E6A23C'
  },
  high: {
    label: '高档餐饮',
    range: '200+',
    color: '#F56C6C'
  }
}

// 评分配置
export const RATING_CONFIG = {
  max: 5,
  step: 0.1,
  colors: ['#F7BA2A', '#F7BA2A', '#F7BA2A'],
  texts: ['', '很差', '较差', '一般', '推荐', '力荐']
}

// 分页配置
export const PAGINATION = {
  DEFAULT_PAGE_SIZE: 20,
  PAGE_SIZE_OPTIONS: [10, 20, 50, 100],
  LAYOUT: 'total, sizes, prev, pager, next, jumper'
}

// 文件上传配置
export const UPLOAD_CONFIG = {
  IMAGE_MAX_SIZE: 5 * 1024 * 1024, // 5MB
  IMAGE_ALLOWED_TYPES: ['image/jpeg', 'image/png', 'image/gif', 'image/webp'],
  VIDEO_MAX_SIZE: 50 * 1024 * 1024, // 50MB
  VIDEO_ALLOWED_TYPES: ['video/mp4', 'video/webm']
}

// 缓存配置
export const CACHE_CONFIG = {
  USER_INFO: 'user_info',
  TOKEN: 'auth_token',
  SEARCH_HISTORY: 'search_history',
  FAVORITE_PLACES: 'favorite_places',
  ROUTE_HISTORY: 'route_history'
}

// 本地存储键名
export const STORAGE_KEYS = {
  TOKEN: 'tourism_token',
  USER_INFO: 'tourism_user_info',
  REMEMBERED_USERNAME: 'tourism_remembered_username',
  SEARCH_HISTORY: 'tourism_search_history',
  MAP_PREFERENCES: 'tourism_map_preferences',
  LANGUAGE: 'tourism_language'
}

// 错误消息配置
export const ERROR_MESSAGES = {
  NETWORK_ERROR: '网络连接失败，请检查网络设置',
  LOGIN_REQUIRED: '请先登录',
  PERMISSION_DENIED: '权限不足',
  NOT_FOUND: '请求的资源不存在',
  SERVER_ERROR: '服务器内部错误，请稍后重试',
  UPLOAD_FAILED: '文件上传失败',
  INVALID_PARAMS: '参数错误',
  TIMEOUT: '请求超时，请稍后重试'
}

// 成功消息配置
export const SUCCESS_MESSAGES = {
  LOGIN_SUCCESS: '登录成功',
  REGISTER_SUCCESS: '注册成功',
  LOGOUT_SUCCESS: '退出登录成功',
  SAVE_SUCCESS: '保存成功',
  DELETE_SUCCESS: '删除成功',
  UPLOAD_SUCCESS: '上传成功',
  COPY_SUCCESS: '复制成功',
  FAVORITE_SUCCESS: '收藏成功',
  LIKE_SUCCESS: '点赞成功'
}

// 正则表达式配置
export const REGEX_PATTERNS = {
  USERNAME: /^[a-zA-Z0-9_]{3,20}$/,
  EMAIL: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
  PHONE: /^1[3-9]\d{9}$/,
  PASSWORD: /^(?=.*[a-zA-Z])(?=.*\d)[a-zA-Z\d@$!%*?&]{6,20}$/,
  URL: /^https?:\/\/[^\s/$.?#].[^\s]*$/
}

// 动画配置
export const ANIMATION_CONFIG = {
  DURATION: {
    FAST: 200,
    NORMAL: 300,
    SLOW: 500
  },
  EASING: {
    EASE: 'ease',
    EASE_IN: 'ease-in',
    EASE_OUT: 'ease-out',
    EASE_IN_OUT: 'ease-in-out'
  }
}

// 响应式断点
export const BREAKPOINTS = {
  XS: 480,
  SM: 768,
  MD: 992,
  LG: 1200,
  XL: 1920
}

// 主题配置
export const THEME_CONFIG = {
  PRIMARY_COLOR: '#409EFF',
  SUCCESS_COLOR: '#67C23A',
  WARNING_COLOR: '#E6A23C',
  DANGER_COLOR: '#F56C6C',
  INFO_COLOR: '#909399',
  TEXT_PRIMARY: '#303133',
  TEXT_REGULAR: '#606266',
  TEXT_SECONDARY: '#909399',
  TEXT_PLACEHOLDER: '#C0C4CC'
}

// 地图图层配置
export const MAP_LAYERS = {
  PLACES: 'places',
  ROUTES: 'routes',
  FACILITIES: 'facilities',
  TRAFFIC: 'traffic',
  WEATHER: 'weather'
}

// 搜索类型配置
export const SEARCH_TYPES = {
  PLACES: 'places',
  FOOD: 'food',
  DIARIES: 'diaries',
  USERS: 'users'
}

// 排序配置
export const SORT_OPTIONS = {
  LATEST: 'latest',
  POPULAR: 'popular',
  RATING: 'rating',
  DISTANCE: 'distance',
  PRICE_LOW: 'price_low',
  PRICE_HIGH: 'price_high'
}

// 时间筛选配置
export const TIME_FILTERS = {
  TODAY: 'today',
  WEEK: 'week',
  MONTH: 'month',
  YEAR: 'year',
  ALL: 'all'
}
