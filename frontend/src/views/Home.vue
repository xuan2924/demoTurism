<template>
  <div class="home-page">
    <!-- 导航栏 -->
    <header class="home-header">
      <nav class="navbar">
        <div class="nav-brand">
          <h1>个性化旅游系统</h1>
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
            <el-button @click="$router.push('/login')">登录</el-button>
            <el-button type="primary" @click="$router.push('/register')">注册</el-button>
          </div>
        </div>
      </nav>
    </header>

    <!-- 主要内容 -->
    <main class="home-main">
      <!-- 搜索区域 -->
      <section class="search-section">
        <div class="search-container">
          <h2 class="search-title">发现精彩旅程</h2>
          <p class="search-subtitle">探索景点、规划路线、记录美好时光</p>
          
          <div class="search-box">
            <el-input
              v-model="searchQuery"
              placeholder="搜索景点、美食、日记..."
              size="large"
              class="search-input"
              @keyup.enter="handleSearch"
            >
              <template #append>
                <el-button type="primary" @click="handleSearch">
                  <el-icon><Search /></el-icon>
                </el-button>
              </template>
            </el-input>
          </div>

          <!-- 快捷搜索标签 -->
          <div class="quick-tags">
            <el-tag
              v-for="tag in quickTags"
              :key="tag"
              @click="quickSearch(tag)"
              class="quick-tag"
            >
              {{ tag }}
            </el-tag>
          </div>
        </div>
      </section>

      <!-- 推荐景点 -->
      <section class="recommend-section">
        <div class="section-header">
          <h3>热门推荐</h3>
          <el-button text @click="viewAllRecommend">查看更多</el-button>
        </div>
        
        <div class="recommend-grid">
          <el-row :gutter="20">
            <el-col
              v-for="place in recommendPlaces"
              :key="place.id"
              :xs="24"
              :sm="12"
              :md="8"
              :lg="6"
            >
              <PlaceCard
                :place="place"
                @click="viewPlaceDetail(place)"
                @select-start="selectAsStart(place)"
                @select-end="selectAsEnd(place)"
                @favorite="toggleFavorite(place)"
                @share="sharePlace(place)"
              />
            </el-col>
          </el-row>
        </div>
      </section>

      <!-- 功能入口 -->
      <section class="features-section">
        <div class="section-header">
          <h3>核心功能</h3>
        </div>
        
        <div class="features-grid">
          <div
            v-for="feature in features"
            :key="feature.id"
            class="feature-card"
            @click="navigateToFeature(feature.route)"
          >
            <div class="feature-icon">
              <el-icon :size="48"><component :is="feature.icon" /></el-icon>
            </div>
            <h4>{{ feature.title }}</h4>
            <p>{{ feature.description }}</p>
          </div>
        </div>
      </section>

      <!-- 最新日记 -->
      <section class="diary-section">
        <div class="section-header">
          <h3>最新日记</h3>
          <el-button text @click="$router.push('/diary')">查看更多</el-button>
        </div>
        
        <div class="diary-list">
          <div
            v-for="diary in latestDiaries"
            :key="diary.id"
            class="diary-item"
            @click="viewDiaryDetail(diary)"
          >
            <div class="diary-cover">
              <img
                v-if="diary.media_urls?.[0]"
                :src="diary.media_urls[0]"
                :alt="diary.title"
              />
              <div v-else class="no-cover">
                <el-icon><Document /></el-icon>
              </div>
            </div>
            <div class="diary-info">
              <h4 class="diary-title">{{ diary.title }}</h4>
              <p class="diary-excerpt">{{ diary.content?.substring(0, 100) }}...</p>
              <div class="diary-meta">
                <span class="author">{{ diary.author?.username }}</span>
                <span class="date">{{ formatDate(diary.created_at) }}</span>
                <span class="views">
                  <el-icon><View /></el-icon>
                  {{ diary.views }}
                </span>
              </div>
            </div>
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
import { ArrowDown, Search, Document, View } from '@element-plus/icons-vue'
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
.home-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.home-header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.navbar {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 60px;
}

.nav-brand h1 {
  margin: 0;
  color: #409EFF;
  font-size: 20px;
}

.nav-user {
  .user-info {
    display: flex;
    align-items: center;
    gap: 8px;
    cursor: pointer;
    padding: 8px;
    border-radius: 4px;
    transition: background-color 0.3s;

    &:hover {
      background: #f5f7fa;
    }

    .username {
      font-size: 14px;
      color: #303133;
    }
  }

  .auth-buttons {
    display: flex;
    gap: 8px;
  }
}

.home-main {
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
  width: 100%;
}

.search-section {
  text-align: center;
  padding: 60px 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  margin: 0 -20px;
}

.search-container {
  max-width: 600px;
  margin: 0 auto;
  padding: 0 20px;
}

.search-title {
  font-size: 36px;
  margin-bottom: 16px;
  font-weight: 300;
}

.search-subtitle {
  font-size: 18px;
  margin-bottom: 32px;
  opacity: 0.9;
}

.search-box {
  margin-bottom: 24px;

  .search-input {
    .el-input__wrapper {
      border-radius: 25px;
    }
  }
}

.quick-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;

  .quick-tag {
    cursor: pointer;
    transition: all 0.3s;

    &:hover {
      background: rgba(255, 255, 255, 0.2);
      transform: translateY(-2px);
    }
  }
}

.recommend-section,
.diary-section {
  padding: 40px 0;
}

.features-section {
  padding: 60px 0;
  background: #f8f9fa;
  margin: 0 -20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;

  h3 {
    margin: 0;
    font-size: 24px;
    color: #303133;
  }
}

.recommend-grid {
  .el-col {
    margin-bottom: 20px;
  }
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;

  .feature-card {
    background: white;
    padding: 32px 24px;
    border-radius: 8px;
    text-align: center;
    cursor: pointer;
    transition: all 0.3s;
    border: 1px solid #e4e7ed;

    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
    }

    .feature-icon {
      color: #409EFF;
      margin-bottom: 16px;
    }

    h4 {
      margin: 0 0 8px 0;
      font-size: 18px;
      color: #303133;
    }

    p {
      margin: 0;
      color: #606266;
      font-size: 14px;
      line-height: 1.5;
    }
  }
}

.diary-list {
  .diary-item {
    display: flex;
    gap: 16px;
    padding: 16px 0;
    border-bottom: 1px solid #f0f0f0;
    cursor: pointer;
    transition: background-color 0.3s;

    &:hover {
      background: #f8f9fa;
      margin: 0 -16px;
      padding: 16px;
    }

    &:last-child {
      border-bottom: none;
    }

    .diary-cover {
      width: 80px;
      height: 80px;
      border-radius: 4px;
      overflow: hidden;
      flex-shrink: 0;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }

      .no-cover {
        width: 100%;
        height: 100%;
        background: #f5f7fa;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #c0c4cc;
        font-size: 24px;
      }
    }

    .diary-info {
      flex: 1;
      min-width: 0;

      .diary-title {
        margin: 0 0 8px 0;
        font-size: 16px;
        color: #303133;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .diary-excerpt {
        margin: 0 0 8px 0;
        color: #606266;
        font-size: 14px;
        line-height: 1.4;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }

      .diary-meta {
        display: flex;
        gap: 16px;
        font-size: 12px;
        color: #909399;

        .views {
          display: flex;
          align-items: center;
          gap: 4px;
        }
      }
    }
  }
}

.home-footer {
  background: #303133;
  color: white;
  padding: 20px 0;
  margin-top: auto;

  .footer-content {
    max-width: 1200px;
    margin: 0 auto;
    padding: 0 20px;
    text-align: center;

    p {
      margin: 0;
      font-size: 14px;
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .navbar {
    padding: 0 16px;
  }

  .nav-menu {
    display: none;
  }

  .search-section {
    padding: 40px 0;
  }

  .search-title {
    font-size: 28px;
  }

  .search-subtitle {
    font-size: 16px;
  }

  .features-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }

  .diary-item {
    flex-direction: column;

    .diary-cover {
      width: 100%;
      height: 200px;
    }
  }
}
</style>
