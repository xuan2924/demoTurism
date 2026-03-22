<template>
  <div class="food-list-page">
    <div class="page-header">
      <div class="header-content">
        <h1>美食推荐</h1>
        <p>发现当地美食，品味地道风味</p>
      </div>
    </div>

    <div class="food-content">
      <!-- 搜索和筛选 -->
      <div class="food-filters">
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

        <div class="filter-options">
          <el-select
            v-model="selectedCuisine"
            placeholder="菜系"
            @change="loadFoods"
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
          >
            <el-option label="不限" value="" />
            <el-option label="经济实惠" value="low" />
            <el-option label="中等消费" value="medium" />
            <el-option label="高档餐饮" value="high" />
          </el-select>

          <el-button @click="showLocationFilter = !showLocationFilter">
            <el-icon><Location /></el-icon>
            位置筛选
          </el-button>
        </div>

        <!-- 位置筛选 -->
        <div v-if="showLocationFilter" class="location-filters">
          <el-row :gutter="16">
            <el-col :span="8">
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
            </el-col>
            <el-col :span="8">
              <el-input-number
                v-model="distanceRadius"
                :min="500"
                :max="10000"
                :step="500"
                placeholder="搜索半径(米)"
                @change="loadFoods"
              />
            </el-col>
            <el-col :span="8">
              <el-button @click="getCurrentLocation">
                <el-icon><Location /></el-icon>
                使用当前位置
              </el-button>
            </el-col>
          </el-row>
        </div>
      </div>

      <!-- 美食分类标签 -->
      <div class="food-categories">
        <div class="category-title">热门分类</div>
        <div class="category-tags">
          <el-tag
            v-for="category in foodCategories"
            :key="category"
            :class="{ active: selectedCategory === category }"
            @click="selectCategory(category)"
          >
            {{ category }}
          </el-tag>
        </div>
      </div>

      <!-- 美食列表 -->
      <div class="food-list" v-loading="loading">
        <el-row :gutter="20">
          <el-col
            v-for="food in foods"
            :key="food.id"
            :xs="24"
            :sm="12"
            :md="8"
            :lg="6"
          >
            <div class="food-card" @click="viewFoodDetail(food)">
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
                <div class="food-favorite" @click.stop="toggleFavorite(food)">
                  <el-icon :class="{ 'is-favorite': food.is_favorite }">
                    <Star />
                  </el-icon>
                </div>
              </div>

              <div class="food-info">
                <h3 class="food-name">{{ food.name }}</h3>
                <p class="food-restaurant">{{ food.restaurant }}</p>
                
                <div class="food-meta">
                  <span class="cuisine-tag">{{ food.cuisine }}</span>
                  <span class="price-tag">¥{{ food.price_range }}</span>
                </div>

                <div class="food-tags" v-if="food.tags?.length">
                  <el-tag
                    v-for="tag in food.tags.slice(0, 2)"
                    :key="tag"
                    size="small"
                    type="info"
                  >
                    {{ tag }}
                  </el-tag>
                </div>

                <div class="food-stats">
                  <div class="stat-item">
                    <el-icon><View /></el-icon>
                    <span>{{ formatNumber(food.views) }}</span>
                  </div>
                  <div class="stat-item">
                    <el-icon><LikeIcon /></el-icon>
                    <span>{{ food.like_count || 0 }}</span>
                  </div>
                  <div class="stat-item" v-if="food.distance">
                    <el-icon><Location /></el-icon>
                    <span>{{ formatDistance(food.distance) }}</span>
                  </div>
                </div>

                <div class="food-actions">
                  <el-button size="small" @click.stop="navigateToFood(food)">
                    <el-icon><Guide /></el-icon>
                    导航
                  </el-button>
                  <el-button size="small" @click.stop="callRestaurant(food)">
                    <el-icon><Phone /></el-icon>
                    电话
                  </el-button>
                </div>
              </div>
            </div>
          </el-col>
        </el-row>

        <!-- 空状态 -->
        <el-empty
          v-if="!loading && (!foods || foods.length === 0)"
          description="暂无美食推荐"
        >
          <el-button type="primary" @click="resetFilters">
            重置筛选条件
          </el-button>
        </el-empty>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="total > 0">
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
    </div>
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
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 32px;

  .header-content {
    h1 {
      margin: 0 0 8px 0;
      font-size: 32px;
      color: #303133;
    }

    p {
      margin: 0;
      color: #606266;
      font-size: 16px;
    }
  }
}

.food-content {
  .food-filters {
    background: white;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

    .search-bar {
      margin-bottom: 16px;

      .el-input {
        max-width: 400px;
      }
    }

    .filter-options {
      display: flex;
      gap: 12px;
      align-items: center;
      flex-wrap: wrap;

      .el-select {
        width: 150px;
      }
    }

    .location-filters {
      margin-top: 16px;
      padding-top: 16px;
      border-top: 1px solid #f0f0f0;
    }
  }

  .food-categories {
    background: white;
    padding: 20px;
    border-radius: 8px;
    margin-bottom: 24px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);

    .category-title {
      font-size: 16px;
      font-weight: 500;
      margin-bottom: 12px;
      color: #303133;
    }

    .category-tags {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;

      .el-tag {
        cursor: pointer;
        transition: all 0.3s;

        &:hover {
          transform: translateY(-2px);
        }

        &.active {
          background: #409EFF;
          border-color: #409EFF;
          color: white;
        }
      }
    }
  }

  .food-list {
    .food-card {
      background: white;
      border-radius: 8px;
      overflow: hidden;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
      margin-bottom: 20px;
      cursor: pointer;
      transition: all 0.3s;

      &:hover {
        transform: translateY(-4px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
      }

      .food-image {
        position: relative;
        height: 180px;
        overflow: hidden;

        img {
          width: 100%;
          height: 100%;
          object-fit: cover;
          transition: transform 0.3s;

          &:hover {
            transform: scale(1.05);
          }
        }

        .food-rating {
          position: absolute;
          top: 8px;
          left: 8px;
          background: rgba(0, 0, 0, 0.7);
          color: white;
          padding: 4px 8px;
          border-radius: 4px;
          font-size: 12px;
          display: flex;
          align-items: center;
          gap: 4px;
        }

        .food-favorite {
          position: absolute;
          top: 8px;
          right: 8px;
          background: rgba(255, 255, 255, 0.9);
          border-radius: 50%;
          width: 32px;
          height: 32px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: all 0.3s;

          &:hover {
            background: white;
            transform: scale(1.1);
          }

          .el-icon {
            font-size: 16px;
            color: #909399;
            transition: color 0.3s;

            &.is-favorite {
              color: #F7BA2A;
            }
          }
        }
      }

      .food-info {
        padding: 16px;

        .food-name {
          margin: 0 0 4px 0;
          font-size: 16px;
          font-weight: 600;
          color: #303133;
          line-height: 1.4;
        }

        .food-restaurant {
          margin: 0 0 8px 0;
          font-size: 14px;
          color: #606266;
        }

        .food-meta {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 8px;

          .cuisine-tag {
            background: #f0f9ff;
            color: #1890ff;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 12px;
          }

          .price-tag {
            color: #ff4d4f;
            font-weight: 600;
            font-size: 14px;
          }
        }

        .food-tags {
          margin-bottom: 12px;

          .el-tag {
            margin-right: 4px;
            margin-bottom: 4px;
          }
        }

        .food-stats {
          display: flex;
          gap: 12px;
          margin-bottom: 12px;

          .stat-item {
            display: flex;
            align-items: center;
            gap: 4px;
            font-size: 12px;
            color: #909399;

            .el-icon {
              font-size: 14px;
            }
          }
        }

        .food-actions {
          display: flex;
          gap: 8px;

          .el-button {
            flex: 1;
            font-size: 12px;
          }
        }
      }
    }
  }

  .pagination-wrapper {
    display: flex;
    justify-content: center;
    margin-top: 32px;
  }
}

// 响应式设计
@media (max-width: 768px) {
  .food-list-page {
    padding: 16px;
  }

  .page-header .header-content h1 {
    font-size: 24px;
  }

  .filter-options {
    .el-select {
      width: 100%;
    }
  }

  .food-card .food-image {
    height: 200px;
  }
}
</style>
