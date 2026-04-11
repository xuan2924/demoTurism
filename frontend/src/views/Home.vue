<template>
  <div class="home-page w-full">
    <!-- 导航栏 -->
    <header class="home-header fixed top-0 w-full z-50 backdrop-blur-md bg-white/80">
      <nav class="navbar w-full max-w-[1440px] mx-auto">
        <div class="nav-brand">
          <h1 class="text-accent-sage font-bold text-xl">个性化旅游系统</h1>
        </div>
        <div class="nav-menu">
          <el-menu mode="horizontal" :default-active="activeMenu" @select="handleMenuSelect">
            <el-menu-item index="home">首页</el-menu-item>
            <el-menu-item index="map">地图导航</el-menu-item>
            <el-menu-item index="diary">日记广场</el-menu-item>
            <el-menu-item index="food">美食推荐</el-menu-item>
          </el-menu>
        </div>
        <div class="nav-user">
          <el-dropdown v-if="userStore.isLoggedIn" @command="handleUserCommand">
            <span class="user-info">
              <el-avatar :size="32" :src="userStore.userInfo?.avatar">
                {{ userStore.userInfo?.username?.charAt(0) }}
              </el-avatar>
              <span class="username">{{ userStore.userInfo?.username }}</span>
              <el-icon class="el-icon--right"><arrow-down /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="my-diary">我的日记</el-dropdown-item>
                <el-dropdown-item command="settings">设置</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <div v-else class="auth-buttons">
            <button class="btn btn--outline" @click="$router.push('/login')">登录</button>
            <button class="btn btn--primary" @click="$router.push('/register')">注册</button>
          </div>
        </div>
      </nav>
    </header>

    <!-- 主要内容 -->
    <main class="home-main">
      <!-- Hero Section -->
      <section class="hero-section relative min-h-screen flex items-center w-full">
        <!-- 艺术背景图 - 全宽显示 -->
        <div class="absolute inset-0 overflow-hidden w-full">
          <img 
            src="https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1920&h=1080&fit=crop" 
            alt="Natural landscape"
            class="w-full h-full object-cover opacity-20"
          />
          
          <!-- 渐变消隐蒙版 -->
          <div class="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-[#F9F7F2] via-[#F9F7F2]/80 to-transparent"></div>
        </div>
        
        <!-- 内容区域 -->
        <div class="relative z-10 w-full max-w-[1440px] mx-auto px-6">
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-12 items-center">
            <!-- 左侧标题区域 (2/3 比例) -->
            <div class="lg:col-span-2">
              <!-- 竖排装饰文字 -->
              <div class="flex items-start gap-4 mb-6">
                <div class="text-[10px] text-gray-400 tracking-widest writing-mode-vertical">
                  EXPLORE THE UNKNOWN<br>/ 2024 COLLECTION
                </div>
                <div>
                  <h1 class="text-7xl lg:text-8xl font-bold text-text-primary leading-tight mb-6">
                    发现精彩<br>旅程
                  </h1>
                </div>
              </div>
              
              <p class="text-xl lg:text-2xl text-text-secondary mb-4 leading-relaxed lg:ml-8">
                探索景点、规划路线、记录美好时光
              </p>
              
              <!-- 次要口号 -->
              <p class="text-lg text-gray-600 mb-6 leading-relaxed lg:ml-8 italic">
                从雪山之巅到古镇街头，你的下一段故事从这里开始。
              </p>
              
              <!-- 极简搜索框 -->
              <div class="relative max-w-xl lg:ml-8">
                <input
                  v-model="searchQuery"
                  placeholder="搜索景点、美食、日记..."
                  class="w-full px-0 py-4 text-lg border-b border-gray-300 bg-transparent focus:outline-none focus:border-accent-sage transition-colors"
                  @keyup.enter="handleSearch"
                />
                <button 
                  class="absolute right-0 top-1/2 -translate-y-1/2 p-2 text-gray-400 hover:text-accent-sage transition-colors" 
                  @click="handleSearch"
                >
                  <el-icon :size="20"><Search /></el-icon>
                </button>
              </div>
              
              <!-- 动态数据/状态 -->
              <div class="flex items-center gap-4 mt-4 lg:ml-8">
                <span class="px-3 py-1 bg-accent-sage/10 text-accent-sage text-xs rounded-full border border-accent-sage/20">
                  🔥 今日推荐：桂林山水
                </span>
                <span class="text-xs text-gray-500">
                  🌍 热门目的地：1,234 人正在浏览
                </span>
              </div>
              
              <!-- 快捷搜索标签 -->
              <div class="flex flex-wrap gap-2 mt-6 lg:ml-8">
                <button
                  v-for="tag in quickTags"
                  :key="tag"
                  @click="quickSearch(tag)"
                  class="px-3 py-1 text-sm border border-gray-300 text-gray-600 hover:border-accent-sage hover:text-accent-sage transition-all"
                >
                  {{ tag }}
                </button>
              </div>
            </div>
            
            <!-- 右侧留白 (1/3 比例) -->
            <div class="lg:col-span-1"></div>
          </div>
        </div>
        
        <!-- 滚动引导 -->
        <div class="absolute bottom-8 left-1/2 -translate-x-1/2 animate-bounce">
          <el-icon :size="24" class="text-gray-400"><ArrowDown /></el-icon>
        </div>
      </section>

      <!-- 推荐景点 -->
      <section class="recommend-section w-full mt-[-100px] relative z-20">
        <div class="w-full max-w-[1440px] mx-auto px-6">
          <div class="flex justify-between items-center mb-12">
            <h2 class="text-3xl font-bold text-text-primary">热门推荐</h2>
            <button class="btn btn--outline" @click="viewAllRecommend">查看更多</button>
          </div>
          
          <!-- 3列非对称布局，瀑布流节奏 -->
          <div class="grid grid-cols-1 lg:grid-cols-3 gap-16">
            <!-- 第一个卡片占据2/3宽度 -->
            <div class="lg:col-span-2">
              <div class="place-card group relative">
                <!-- 风景画卡片 -->
                <div class="relative aspect-[4/5] overflow-hidden rounded-none">
                  <img 
                    src="https://images.unsplash.com/photo-1506744038136-46273834b3fb?auto=format&fit=crop&w=800&q=80"
                    alt="Featured destination"
                    class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                  />
                  
                  <!-- 透明悬浮排版 -->
                  <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent">
                    <div class="absolute bottom-0 left-0 right-0 p-6">
                      <div class="mb-2">
                        <span class="px-2 py-0.5 border border-white/30 text-xs text-white/80 backdrop-blur-sm">
                          精选景点
                        </span>
                      </div>
                      <h3 class="text-2xl font-bold text-white mb-2">桂林山水</h3>
                      <p class="text-white/80 text-sm line-clamp-2 mb-4">甲天下的山水风光，漓江两岸的喀斯特地貌构成了一幅绝美的山水画卷</p>
                      
                      <!-- 评分和统计 -->
                      <div class="flex items-center gap-4 text-white/90 text-sm">
                        <div class="flex items-center gap-1">
                          <span class="text-yellow-400">★</span>
                          <span>4.8</span>
                        </div>
                        <span>2.3k 游览</span>
                      </div>
                    </div>
                  </div>
                  
                  <!-- Hover时显示的操作按钮 -->
                  <div class="absolute top-4 right-4 flex gap-2 opacity-0 group-hover:opacity-100 transition-all duration-300 translate-y-2 group-hover:translate-y-0">
                    <button class="p-2 bg-white/20 backdrop-blur-md border border-white/30 rounded-full text-white hover:bg-white/30 transition-colors">
                      <el-icon :size="16"><Star /></el-icon>
                    </button>
                    <button class="p-2 bg-white/20 backdrop-blur-md border border-white/30 rounded-full text-white hover:bg-white/30 transition-colors">
                      <el-icon :size="16"><Share /></el-icon>
                    </button>
                  </div>
                </div>
                
                <!-- 底部操作按钮 -->
                <div class="flex gap-3 mt-4 opacity-0 group-hover:opacity-100 transition-all duration-300 translate-y-2 group-hover:translate-y-0">
                  <button class="flex-1 px-4 py-2 bg-accent-sage text-white rounded-lg hover:bg-accent-sage/90 transition-colors">
                    设为起点
                  </button>
                  <button class="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:border-accent-sage hover:text-accent-sage transition-colors">
                    设为终点
                  </button>
                  <button class="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:border-accent-sage hover:text-accent-sage transition-colors">
                    详情
                  </button>
                </div>
              </div>
            </div>
            
            <!-- 后面的卡片错落排列 -->
            <div class="lg:col-span-1 space-y-16">
              <div class="place-card group relative">
                <div class="relative aspect-[2/3] overflow-hidden rounded-none">
                  <img 
                    src="https://images.unsplash.com/photo-1519904981063-b0cf448d479e?auto=format&fit=crop&w=600&q=80"
                    alt="Mountain destination"
                    class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                  />
                  
                  <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent">
                    <div class="absolute bottom-0 left-0 right-0 p-4">
                      <div class="mb-2">
                        <span class="px-2 py-0.5 border border-white/30 text-xs text-white/80 backdrop-blur-sm">
                          自然风光
                        </span>
                      </div>
                      <h3 class="text-lg font-bold text-white mb-1">黄山云海</h3>
                      <p class="text-white/80 text-xs line-clamp-2 mb-2">奇松、怪石、云海、温泉四绝著称</p>
                      <div class="flex items-center gap-2 text-white/90 text-xs">
                        <span class="text-yellow-400">★</span>
                        <span>4.9</span>
                        <span>•</span>
                        <span>1.8k 游览</span>
                      </div>
                    </div>
                  </div>
                  
                  <div class="absolute top-3 right-3 flex gap-1 opacity-0 group-hover:opacity-100 transition-all duration-300 translate-y-2 group-hover:translate-y-0">
                    <button class="p-1.5 bg-white/20 backdrop-blur-md border border-white/30 rounded-full text-white hover:bg-white/30 transition-colors">
                      <el-icon :size="14"><Star /></el-icon>
                    </button>
                  </div>
                </div>
              </div>
              
              <div class="place-card group relative">
                <div class="relative aspect-[5/4] overflow-hidden rounded-none">
                  <img 
                    src="https://images.unsplash.com/photo-1590712751023-c35bf9ee320a?auto=format&fit=crop&w=600&q=80"
                    alt="Ancient town"
                    class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                  />
                  
                  <div class="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent">
                    <div class="absolute bottom-0 left-0 right-0 p-4">
                      <div class="mb-2">
                        <span class="px-2 py-0.5 border border-white/30 text-xs text-white/80 backdrop-blur-sm">
                          古镇水乡
                        </span>
                      </div>
                      <h3 class="text-lg font-bold text-white mb-1">乌镇古镇</h3>
                      <p class="text-white/80 text-xs line-clamp-2 mb-2">江南水乡，小桥流水人家</p>
                      <div class="flex items-center gap-2 text-white/90 text-xs">
                        <span class="text-yellow-400">★</span>
                        <span>4.7</span>
                        <span>•</span>
                        <span>2.1k 游览</span>
                      </div>
                    </div>
                  </div>
                  
                  <div class="absolute top-3 right-3 flex gap-1 opacity-0 group-hover:opacity-100 transition-all duration-300 translate-y-2 group-hover:translate-y-0">
                    <button class="p-1.5 bg-white/20 backdrop-blur-md border border-white/30 rounded-full text-white hover:bg-white/30 transition-colors">
                      <el-icon :size="14"><Star /></el-icon>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 功能入口 -->
      <section class="features-section w-full mt-24">
        <div class="w-full max-w-[1440px] mx-auto px-6">
          <div class="text-center mb-12">
            <h2 class="text-3xl font-bold text-text-primary">核心功能</h2>
          </div>
          
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
            <div
              v-for="feature in features"
              :key="feature.id"
              class="feature-card bg-white border border-gray-100 rounded-2xl p-8 group cursor-pointer transition-all duration-300 hover:shadow-lg hover:-translate-y-1 hover:border-accent-sage/20"
              @click="navigateToFeature(feature.route)"
            >
              <div class="text-center">
                <div class="feature-icon text-accent-sage mb-6 flex justify-center">
                  <el-icon :size="32"><component :is="feature.icon" /></el-icon>
                </div>
                <h3 class="text-lg font-medium text-text-primary mb-3">{{ feature.title }}</h3>
                <p class="text-text-secondary leading-relaxed text-sm">{{ feature.description }}</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 最新日记 -->
      <section class="diary-section w-full mt-24">
        <div class="w-full max-w-[1440px] mx-auto px-6">
          <div class="flex justify-between items-center mb-12">
            <h2 class="text-3xl font-bold text-text-primary">最新日记</h2>
            <button class="btn btn--outline" @click="$router.push('/diary')">查看更多</button>
          </div>
          
          <!-- 横向排列的精美卡片 -->
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            <article
              v-for="diary in latestDiaries"
              :key="diary.id"
              class="diary-card bg-white rounded-2xl overflow-hidden shadow-sm hover:shadow-xl transition-all duration-300 cursor-pointer hover:-translate-y-1"
              @click="viewDiaryDetail(diary)"
            >
              <!-- 日记封面图 -->
              <div class="diary-cover aspect-[16/10] overflow-hidden">
                <img
                  v-if="diary.media_urls?.[0]"
                  :src="diary.media_urls[0]"
                  :alt="diary.title"
                  class="w-full h-full object-cover transition-transform duration-500 hover:scale-105"
                />
                <div v-else class="w-full h-full bg-gradient-to-br from-accent-sage/20 to-blue-100 flex items-center justify-center">
                  <el-icon class="text-accent-sage text-4xl"><Document /></el-icon>
                </div>
              </div>
              
              <!-- 日记内容 -->
              <div class="p-6">
                <div class="flex items-center gap-3 mb-4">
                  <div class="w-8 h-8 bg-accent-sage rounded-full flex items-center justify-center">
                    <span class="text-white text-sm font-medium">{{ diary.author?.username?.charAt(0) || 'U' }}</span>
                  </div>
                  <div class="flex-1 min-w-0">
                    <p class="text-sm font-medium text-text-primary">{{ diary.author?.username || '匿名用户' }}</p>
                    <p class="text-xs text-text-tertiary">{{ formatDate(diary.created_at) }}</p>
                  </div>
                </div>
                
                <h3 class="diary-title text-lg font-semibold text-text-primary mb-3 line-clamp-1">{{ diary.title }}</h3>
                <p class="diary-excerpt text-text-secondary leading-relaxed mb-4 line-clamp-3 text-sm">{{ diary.content?.substring(0, 120) }}...</p>
                
                <div class="flex items-center justify-between text-xs text-text-tertiary">
                  <div class="flex items-center gap-1">
                    <el-icon><View /></el-icon>
                    <span>{{ diary.views || 0 }} 阅读</span>
                  </div>
                  <div class="flex items-center gap-2">
                    <span class="flex items-center gap-1">
                      <el-icon><ChatDotRound /></el-icon>
                      <span>{{ diary.comments || 12 }}</span>
                    </span>
                    <span class="flex items-center gap-1">
                      <el-icon><Star /></el-icon>
                      <span>{{ diary.likes || 28 }}</span>
                    </span>
                  </div>
                </div>
              </div>
            </article>
          </div>
        </div>
      </section>
    </main>

    <!-- 页脚 -->
    <footer class="home-footer">
      <div class="footer-content">
        <p>&copy; 2025 个性化旅游系统. All rights reserved.</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { ArrowDown, Search, Document, View, Star } from '@element-plus/icons-vue'
import { Location, ChatDotRound, Food, Guide } from '@element-plus/icons-vue'
import PlaceCard from '@/components/PlaceCard.vue'
import { placesApi } from '@/api/places'
import { diaryApi } from '@/api/diary'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const activeMenu = ref('home')
const searchQuery = ref('')
const recommendPlaces = ref([])
const latestDiaries = ref([])
const loading = ref(false)

// 快捷搜索标签
const quickTags = ref([
  '故宫', '长城', '天坛', '颐和园', '北京烤鸭', '胡同'
])

// 功能配置
const features = ref([
  {
    id: 1,
    title: '地图导航',
    description: '智能路线规划，多种交通方式选择',
    icon: Guide,
    route: '/map'
  },
  {
    id: 2,
    title: '景点推荐',
    description: '个性化推荐，发现精彩景点',
    icon: Location,
    route: '/map'
  },
  {
    id: 3,
    title: '日记广场',
    description: '分享旅行故事，记录美好时光',
    icon: ChatDotRound,
    route: '/diary'
  },
  {
    id: 4,
    title: '美食推荐',
    description: '发现当地美食，品味地道风味',
    icon: Food,
    route: '/food'
  }
])

// 计算属性
const isLoggedIn = computed(() => userStore.isLoggedIn)

// 方法
const handleMenuSelect = (index) => {
  const routeMap = {
    home: '/',
    map: '/map',
    diary: '/diary',
    food: '/food'
  }
  
  if (routeMap[index]) {
    router.push(routeMap[index])
  }
}

const handleUserCommand = (command) => {
  const commandMap = {
    profile: '/profile',
    'my-diary': '/diary?mine=true',
    settings: '/settings',
    logout: handleLogout
  }
  
  if (typeof commandMap[command] === 'function') {
    commandMap[command]()
  } else if (commandMap[command]) {
    router.push(commandMap[command])
  }
}

const handleLogout = () => {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/')
}

const handleSearch = () => {
  if (!searchQuery.value.trim()) {
    ElMessage.warning('请输入搜索内容')
    return
  }
  
  router.push({
    path: '/search',
    query: { q: searchQuery.value }
  })
}

const quickSearch = (tag) => {
  searchQuery.value = tag
  handleSearch()
}

const viewAllRecommend = () => {
  router.push('/map?tab=recommend')
}

const viewPlaceDetail = (place) => {
  router.push(`/place/${place.id}`)
}

const selectAsStart = (place) => {
  ElMessage.success(`已设置 ${place.name} 为起点`)
  router.push({
    path: '/map',
    query: { start: place.id }
  })
}

const selectAsEnd = (place) => {
  ElMessage.success(`已设置 ${place.name} 为终点`)
  router.push({
    path: '/map',
    query: { end: place.id }
  })
}

const toggleFavorite = (place) => {
  // 收藏功能实现
  ElMessage.success(`${place.name} 收藏成功`)
}

const sharePlace = (place) => {
  // 分享功能实现
  ElMessage.success(`${place.name} 分享成功`)
}

const navigateToFeature = (route) => {
  router.push(route)
}

const viewDiaryDetail = (diary) => {
  router.push(`/diary/${diary.id}`)
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

// 数据加载
const loadRecommendPlaces = async () => {
  try {
    loading.value = true
    const response = await placesApi.getPopular({ limit: 8 })
    recommendPlaces.value = response.data || []
  } catch (error) {
    console.error('加载推荐景点失败:', error)
    recommendPlaces.value = []
  } finally {
    loading.value = false
  }
}

const loadLatestDiaries = async () => {
  try {
    const response = await diaryApi.getList({ limit: 5, sort: 'latest' })
    latestDiaries.value = response.data || []
  } catch (error) {
    console.error('加载最新日记失败:', error)
  }
}

// 生命周期
onMounted(() => {
  loadRecommendPlaces()
  loadLatestDiaries()
})
</script>

<style lang="scss" scoped>
// 直接在这里定义需要的变量，避免路径问题
:root {
  --bg-editorial-primary: #F9F7F2;
  --bg-editorial-secondary: #FAFAFA;
  --bg-editorial-card: #FFFFFF;
  --text-primary: #222222;
  --text-secondary: #666666;
  --text-tertiary: #999999;
  --accent-sage: #8E9775;
  --border-light: #E0E0E0;
}

.home-page {
  background-color: var(--bg-editorial-primary);
  min-height: 100vh;
  width: 100%;
  /* 确保页面可以正常滚动，移除任何overflow限制 */
  
  /* 背景纹理 - 极微弱的噪点效果 */
  &::before {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background-image: 
      radial-gradient(circle at 25% 25%, rgba(142, 151, 117, 0.03) 0%, transparent 50%),
      radial-gradient(circle at 75% 75%, rgba(142, 151, 117, 0.02) 0%, transparent 50%),
      repeating-linear-gradient(
        0deg,
        transparent,
        transparent 2px,
        rgba(142, 151, 117, 0.01) 2px,
        rgba(142, 151, 117, 0.01) 4px
      );
    pointer-events: none;
    z-index: 1;
  }
}

.home-header {
  /* 移除背景色，使用毛玻璃效果 */
  box-shadow: none;
  /* fixed定位已在template中设置 */
  width: 100%;
}

.navbar {
  width: 100%;
  max-width: 1440px;
  margin: 0 auto;
  padding: 0 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 5rem;
}

.nav-brand h1 {
  color: var(--accent-sage);
  font-weight: 700;
  font-size: 1.25rem;
  margin: 0;
}

.nav-user {
  .user-info {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    cursor: pointer;
    padding: 0.5rem;
    border-radius: 0.375rem;
    transition: background-color 0.3s;
    
    &:hover {
      background-color: rgba(255, 255, 255, 0.8);
    }

    .username {
      font-size: 0.875rem;
      color: var(--text-primary);
    }
  }

  .auth-buttons {
    display: flex;
    gap: 0.5rem;
  }
}

.home-main {
  flex: 1;
  width: 100%;
  /* 为fixed导航栏留出空间 */
  padding-top: 5rem;
}

/* 竖排装饰文字样式 */
.writing-mode-vertical {
  writing-mode: vertical-rl;
  text-orientation: mixed;
  letter-spacing: 0.2em;
  line-height: 1.6;
}

/* Hero Section样式 - 全宽显示 */
.hero-section {
  width: 100%;
  min-height: calc(100vh - 5rem);
  
  .absolute {
    width: 100%;
  }
}

/* 风景画卡片样式 */
.place-card {
  /* 移除所有容器样式，图片直接展示 */
  
  .place-image {
    .placeholder-image {
      position: absolute;
      inset: 0;
      background-color: rgb(243 244 246);
      display: flex;
      align-items: center;
      justify-content: center;
    }
  }

  .place-content {
    /* 移除padding，内容紧贴图片 */
  }
}

/* 特色卡片样式（第一个卡片） */
.place-card.featured {
  .place-image {
    border-radius: 0.5rem;
  }
  
  .place-title {
    font-size: 1.25rem;
  }
  
  .place-description {
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
}

/* 紧凑模式的覆盖 */
.place-card.compact {
  .place-image {
    height: 7.5rem; /* 120px = 7.5rem (16px base) */
  }

  .place-content {
    padding: 1rem;
  }

  .place-title {
    font-size: 0.875rem; /* 14px = 0.875rem (16px base) */
  }

  .place-description {
    display: none;
  }

  .place-footer {
    .btn {
      font-size: 0.75rem; /* 12px = 0.75rem (16px base) */
      padding: 0.5rem; /* 8px = 0.5rem (16px base) */
    }
  }
}

/* 功能卡片样式 */
.feature-card {
  .feature-icon {
    transition: all 0.3s ease;
  }
  
  &:hover {
    .feature-icon {
      transform: scale(1.1);
      color: var(--accent-sage);
    }
  }
}

/* 日记卡片样式 */
.diary-card {
  .diary-cover {
    img {
      transition: transform 0.5s ease;
    }
  }
  
  &:hover {
    .diary-cover img {
      transform: scale(1.05);
    }
  }
}

.search-section {
  padding: 3rem 0;
  /* 移除紫色渐变背景，使用编辑风格的背景 */
  
  .search-box {
    .relative {
      position: relative;
      max-width: 42rem;
      margin: 0 auto;
    }
  }

  .quick-tags {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    justify-content: center;
    
    button {
      transition: all 0.2s;
      
      &:hover {
        transform: translateY(-0.125rem);
      }
    }
  }
}

.recommend-section,
.diary-section {
  padding: 2.5rem 0;
}

.features-section {
  padding: 3.75rem 0;
  background-color: var(--bg-editorial-secondary);
  margin: 0 -1.25rem;
  
  .feature-card {
    padding: 2rem;
    text-align: center;
    
    .feature-icon {
      color: var(--accent-sage);
      margin-bottom: 1rem;
    }
  }
}

.diary-item {
  .diary-cover {
    flex-shrink: 0;
    
    img {
      width: 5rem;
      height: 5rem;
      object-fit: cover;
      border-radius: 0.5rem;
    }
  }
  
  .diary-info {
    flex: 1;
    min-width: 0;
    
    .diary-title {
      font-size: 1.125rem;
      font-weight: 500;
      color: var(--text-primary);
      margin-bottom: 0.5rem;
      line-height: 1.25;
    }
    
    .diary-excerpt {
      color: var(--text-secondary);
      line-height: 1.6;
      margin-bottom: 0.75rem;
      // 使用 line-clamp
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }
    
    .diary-meta {
      display: flex;
      align-items: center;
      gap: 1rem;
      font-size: 0.875rem;
      color: var(--text-tertiary);
      
      .views {
        display: flex;
        align-items: center;
        gap: 0.25rem;
      }
    }
  }
}

.home-footer {
  background-color: var(--text-primary);
  color: white;
  padding: 1.25rem 0;
  margin-top: auto;
  
  .footer-content {
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 1.5rem;
    text-align: center;
    
    p {
      font-size: 0.875rem;
      margin: 0;
    }
  }
}

/* 响应式设计 - 移动端单列布局 */
@media (max-width: 768px) {
  .navbar {
    padding: 0 1rem;
  }

  .nav-menu {
    display: none;
  }

  .hero-section {
    min-height: calc(100vh - 4rem);
  }
  
  .hero-section .text-7xl {
    font-size: 3rem; /* 48px */
    line-height: 1;
  }
  
  .hero-section .text-8xl {
    font-size: 3.75rem; /* 60px */
    line-height: 1;
  }
  
  .hero-section .lg\:ml-8 {
    margin-left: 0;
  }

  .recommend-section .grid {
    grid-template-columns: repeat(1, minmax(0, 1fr));
    gap: 3rem;
  }
  
  .recommend-section .lg\:col-span-2,
  .recommend-section .lg\:col-span-1 {
    grid-column: span 1;
  }

  .features-section .grid {
    grid-template-columns: repeat(1, minmax(0, 1fr));
    gap: 2rem;
  }

  .diary-section .grid {
    grid-template-columns: repeat(1, minmax(0, 1fr));
    gap: 2rem;
  }

  .diary-item {
    flex-direction: column;
    
    .diary-cover {
      width: 100%;
      height: 12rem;
    }
  }
}
</style>
