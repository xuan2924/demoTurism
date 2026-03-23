<template>
  <div class="food-list-page editorial-container">
    <header class="editorial-section">
      <div class="text-center">
        <h1 class="editorial-headline">美食推荐</h1>
        <p class="editorial-subtitle">发现当地美食，品味地道风味</p>
      </div>
    </header>

    <main class="editorial-section">
      <!-- 搜索和筛选 -->
      <section class="editorial-card food-filters">
        <div class="search-bar">
          <el-input
            v-model="searchQuery"
            placeholder="搜索美食、餐厅..."
            @input="handleSearch"
            clearable
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
        </div>

        <div class="filter-options flex flex-wrap gap-3 items-center">
          <el-select
            v-model="selectedCuisine"
            placeholder="菜系"
            @change="loadFoods"
            class="w-36"
          >
            <el-option label="全部菜系" value="" />
            <el-option
              v-for="cuisine in cuisines"
              :key="cuisine"
              :label="cuisine"
              :value="cuisine"
            />
          </el-select>

          <el-select
            v-model="sortBy"
            placeholder="排序方式"
            @change="loadFoods"
            class="w-36"
          >
            <el-option label="综合推荐" value="recommend" />
            <el-option label="评分最高" value="rating" />
            <el-option label="距离最近" value="distance" />
            <el-option label="人气最高" value="popularity" />
          </el-select>

          <el-select
            v-model="priceRange"
            placeholder="价格区间"
            @change="loadFoods"
            class="w-36"
          >
            <el-option label="不限" value="" />
            <el-option label="经济实惠" value="low" />
            <el-option label="中等消费" value="medium" />
            <el-option label="高档餐饮" value="high" />
          </el-select>

          <button class="btn btn--outline" @click="showLocationFilter = !showLocationFilter">
            <el-icon><Location /></el-icon>
            位置筛选
          </button>
        </div>

        <!-- 位置筛选 -->
        <div v-if="showLocationFilter" class="location-filters pt-4 border-t border-border-light mt-4">
          <div class="grid grid-cols-3 gap-4">
            <el-select
              v-model="filterPlace"
              placeholder="选择景区"
              clearable
              @change="loadFoods"
            >
              <el-option
                v-for="place in places"
                :key="place.id"
                :label="place.name"
                :value="place.id"
              />
            </el-select>
            
            <el-input-number
              v-model="distanceRadius"
              :min="500"
              :max="10000"
              :step="500"
              placeholder="搜索半径(米)"
              @change="loadFoods"
            />
            
            <button class="btn btn--outline" @click="getCurrentLocation">
              <el-icon><Location /></el-icon>
              使用当前位置
            </button>
          </div>
        </div>
      </section>

      <!-- 美食分类标签 -->
      <section class="editorial-card food-categories">
        <h2 class="text-lg font-medium mb-3 text-text-primary">热门分类</h2>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="category in foodCategories"
            :key="category"
            :class="[
              'px-4 py-2 rounded-full text-sm font-medium transition-all duration-200 border',
              selectedCategory === category
                ? 'bg-accent-sage text-white border-accent-sage'
                : 'bg-editorial-card text-text-secondary border-border-light hover:border-accent-sage hover:text-accent-sage'
            ]"
            @click="selectCategory(category)"
          >
            {{ category }}
          </button>
        </div>
      </section>

      <!-- 美食列表 -->
      <section class="food-list" v-loading="loading">
        <div class="editorial-grid editorial-grid--4">
          <article
            v-for="food in foods"
            :key="food.id"
            class="editorial-card food-card cursor-pointer transition-all duration-200 hover:shadow-editorial-hover hover:-translate-y-1"
            @click="viewFoodDetail(food)"
          >
              <div class="food-image">
                <img
                  :src="food.image_url || '/placeholder-food.jpg'"
                  :alt="food.name"
                  @error="handleImageError"
                />
                <div class="food-rating">
                  <el-icon><Star /></el-icon>
                  {{ food.rating?.toFixed(1) || '0.0' }}
                </div>
                
                <!-- 收藏按钮 -->
                <button 
                  class="food-favorite bg-white/90 rounded-full w-8 h-8 flex items-center justify-center transition-all duration-200 hover:bg-white hover:scale-110"
                  @click.stop="toggleFavorite(food)"
                >
                  <el-icon :class="{ 'text-yellow-500': food.is_favorite, 'text-text-tertiary': !food.is_favorite }" class="text-base">
                    <Star />
                  </el-icon>
                </button>
              </div>

              <div class="food-info p-6">
                <h3 class="food-name text-lg font-semibold text-text-primary mb-1 leading-tight">{{ food.name }}</h3>
                <p class="food-restaurant text-text-secondary mb-2">{{ food.restaurant }}</p>
                
                <div class="food-meta flex justify-between items-center mb-2">
                  <span class="cuisine-tag bg-blue-50 text-blue-600 px-2 py-1 rounded text-xs">{{ food.cuisine }}</span>
                  <span class="price-tag text-red-500 font-semibold text-sm">¥{{ food.price_range }}</span>
                </div>

                <div class="food-tags mb-3" v-if="food.tags?.length">
                  <span
                    v-for="tag in food.tags.slice(0, 2)"
                    :key="tag"
                    class="inline-block bg-gray-100 text-gray-600 text-xs px-2 py-1 rounded mr-1 mb-1"
                  >
                    {{ tag }}
                  </span>
                </div>

                <div class="food-stats flex gap-3 mb-3">
                  <div class="stat-item flex items-center gap-1 text-xs text-text-tertiary">
                    <el-icon class="text-sm"><View /></el-icon>
                    <span>{{ formatNumber(food.views) }}</span>
                  </div>
                  <div class="stat-item flex items-center gap-1 text-xs text-text-tertiary">
                    <el-icon class="text-sm"><LikeIcon /></el-icon>
                    <span>{{ food.like_count || 0 }}</span>
                  </div>
                  <div class="stat-item flex items-center gap-1 text-xs text-text-tertiary" v-if="food.distance">
                    <el-icon class="text-sm"><Location /></el-icon>
                    <span>{{ formatDistance(food.distance) }}</span>
                  </div>
                </div>

                <div class="food-stats flex gap-2">
                  <button class="btn btn--outline text-xs flex-1" @click.stop="navigateToFood(food)">
                    <el-icon><Guide /></el-icon>
                    导航
                  </button>
                  <button class="btn btn--outline text-xs flex-1" @click.stop="callRestaurant(food)">
                    <el-icon><Phone /></el-icon>
                    电话
                  </button>
                </div>
              </div>
            </article>
        </div>

        <!-- 空状态 -->
        <div v-if="!loading && (!foods || foods.length === 0)" class="text-center py-12">
          <div class="text-text-tertiary mb-4">暂无美食推荐</div>
          <button class="btn btn--primary" @click="resetFilters">
            重置筛选条件
          </button>
        </div>
      </section>

      <!-- 分页 -->
      <div class="pagination-wrapper flex justify-center mt-8" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[12, 24, 48]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import {
  Search, Location, Star, View, Star as LikeIcon, Guide, Phone
} from '@element-plus/icons-vue'
import { foodApi } from '@/api/food'
import { placesApi } from '@/api/places'
import { ElMessage } from 'element-plus'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const loading = ref(false)
const foods = ref([])
const places = ref([])
const cuisines = ref([])
const currentLocation = ref(null)

// 搜索和筛选
const searchQuery = ref('')
const selectedCuisine = ref('')
const sortBy = ref('recommend')
const priceRange = ref('')
const filterPlace = ref('')
const distanceRadius = ref(2000)
const selectedCategory = ref('')
const showLocationFilter = ref(false)

// 分页
const currentPage = ref(1)
const pageSize = ref(24)
const total = ref(0)

// 美食分类
const foodCategories = ref([
  '特色小吃', '地方菜', '火锅', '烧烤', '海鲜',
  '素食', '甜品', '饮品', '快餐', '西餐'
])

// 计算属性
const isLoggedIn = computed(() => userStore.isLoggedIn)

// 方法
const handleSearch = () => {
  currentPage.value = 1
  loadFoods()
}

const selectCategory = (category) => {
  selectedCategory.value = selectedCategory.value === category ? '' : category
  currentPage.value = 1
  loadFoods()
}

const resetFilters = () => {
  searchQuery.value = ''
  selectedCuisine.value = ''
  sortBy.value = 'recommend'
  priceRange.value = ''
  filterPlace.value = ''
  distanceRadius.value = 2000
  selectedCategory.value = ''
  currentPage.value = 1
  loadFoods()
}

const handleSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  loadFoods()
}

const handleCurrentChange = (page) => {
  currentPage.value = page
  loadFoods()
}

const viewFoodDetail = (food) => {
  router.push(`/food/${food.id}`)
}

const toggleFavorite = async (food) => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  try {
    if (food.is_favorite) {
      await foodApi.unfavorite(food.id)
      food.is_favorite = false
      ElMessage.success('已取消收藏')
    } else {
      await foodApi.favorite(food.id)
      food.is_favorite = true
      ElMessage.success('收藏成功')
    }
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const navigateToFood = (food) => {
  if (!food.lat || !food.lng) {
    ElMessage.warning('该餐厅暂无位置信息')
    return
  }
  
  // 跳转到地图页面并标记餐厅位置
  router.push({
    path: '/map',
    query: {
      lat: food.lat,
      lng: food.lng,
      name: food.name
    }
  })
}

const callRestaurant = (food) => {
  if (!food.phone) {
    ElMessage.warning('该餐厅暂无电话信息')
    return
  }
  
  window.open(`tel:${food.phone}`)
}

const getCurrentLocation = () => {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      (position) => {
        currentLocation.value = {
          lat: position.coords.latitude,
          lng: position.coords.longitude
        }
        ElMessage.success('定位成功')
        loadFoods()
      },
      (error) => {
        ElMessage.error('定位失败，请检查定位权限')
      }
    )
  } else {
    ElMessage.error('浏览器不支持定位功能')
  }
}

const handleImageError = (e) => {
  e.target.src = '/placeholder-food.jpg'
}

const formatNumber = (num) => {
  if (num >= 10000) {
    return `${(num / 10000).toFixed(1)}w`
  } else if (num >= 1000) {
    return `${(num / 1000).toFixed(1)}k`
  }
  return num.toString()
}

const formatDistance = (distance) => {
  if (distance < 1000) {
    return `${Math.round(distance)}m`
  } else {
    return `${(distance / 1000).toFixed(1)}km`
  }
}

// 数据加载
const loadFoods = async () => {
  try {
    loading.value = true
    
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      sort: sortBy.value
    }

    if (searchQuery.value) {
      params.q = searchQuery.value
    }

    if (selectedCuisine.value) {
      params.cuisine = selectedCuisine.value
    }

    if (priceRange.value) {
      params.price_range = priceRange.value
    }

    if (filterPlace.value) {
      params.place_id = filterPlace.value
    }

    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }

    if (currentLocation.value) {
      params.lat = currentLocation.value.lat
      params.lng = currentLocation.value.lng
      params.radius = distanceRadius.value
    }

    const response = await foodApi.getList(params)
    foods.value = response.data?.list || []
    total.value = response.data?.total || 0
  } catch (error) {
    console.error('加载美食失败:', error)
    ElMessage.error('加载美食失败')
  } finally {
    loading.value = false
  }
}

const loadCuisines = async () => {
  try {
    const response = await foodApi.getCuisines()
    cuisines.value = response.data || []
  } catch (error) {
    console.error('加载菜系失败:', error)
  }
}

const loadPlaces = async () => {
  try {
    const response = await placesApi.getList({ limit: 100 })
    places.value = response.data || []
  } catch (error) {
    console.error('加载地点失败:', error)
  }
}

onMounted(() => {
  loadFoods()
  loadCuisines()
  loadPlaces()
})
</script>

<style lang="scss" scoped>
.food-list-page {
  @apply bg-editorial-primary min-h-screen;
}

.food-filters {
  @apply mb-6;

  .search-bar {
    @apply mb-4;

    .el-input {
      @apply max-w-md;
    }
  }
}

.food-categories {
  @apply mb-6;
}

.food-list {
  .food-card {
    @apply overflow-hidden;

    .food-image {
      @apply relative h-44 overflow-hidden;

      img {
        @apply w-full h-full object-cover transition-transform duration-300;

        &:hover {
          @apply scale-105;
        }
      }

      .food-rating {
        @apply absolute top-2 left-2 bg-black/70 text-white px-2 py-1 rounded text-xs flex items-center gap-1;
      }

      .food-favorite {
        &:hover {
          .el-icon {
            @apply text-accent-sage;
          }
        }

        .el-icon.is-favorite {
          @apply text-yellow-500;
        }
      }
    }
  }
}

.pagination-wrapper {
  @apply flex justify-center mt-8;
}

// 响应式设计
@media (max-width: 768px) {
  .food-list .food-card .food-image {
    @apply h-48;
  }

  .filter-options {
    .el-select {
      @apply w-full;
    }
  }
}
</style>
