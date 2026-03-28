<template>
  <div class="map-page">
    <div class="map-layout">
      <!-- 侧边栏 -->
      <aside class="map-sidebar" :class="{ collapsed: sidebarCollapsed }">
        <div class="sidebar-header">
          <h3>地图导航</h3>
          <el-button 
            size="small" 
            text 
            @click="toggleSidebar"
          >
            <el-icon>
              <component :is="sidebarCollapsed ? 'Expand' : 'Fold'" />
            </el-icon>
          </el-button>
        </div>

        <div v-if="!sidebarCollapsed" class="sidebar-content">
          <!-- 功能标签页 -->
          <el-tabs v-model="activeTab" @tab-change="handleTabChange">
            <!-- 景点搜索 -->
            <el-tab-pane label="景点搜索" name="search">
              <div class="tab-content">
                <el-input
                  v-model="searchQuery"
                  placeholder="搜索景点..."
                  @input="handleSearch"
                  clearable
                >
                  <template #prefix>
                    <el-icon><Search /></el-icon>
                  </template>
                </el-input>

                <!-- 分类筛选 -->
                <div class="filter-section">
                  <h4>分类</h4>
                  <el-checkbox-group v-model="selectedCategories" @change="filterPlaces">
                    <el-checkbox
                      v-for="category in categories"
                      :key="category"
                      :label="category"
                    >
                      {{ category }}
                    </el-checkbox>
                  </el-checkbox-group>
                </div>

                <!-- 搜索结果 -->
                <div class="search-results">
                  <div
                    v-for="place in filteredPlaces"
                    :key="place.id"
                    class="place-item"
                    @click="selectPlace(place)"
                  >
                    <div class="place-info">
                      <h4>{{ place.name }}</h4>
                      <p class="place-category">{{ place.category }}</p>
                      <div class="place-rating">
                        <el-rate
                          v-model="place.rating"
                          disabled
                          size="small"
                        />
                      </div>
                    </div>
                    <div class="place-actions">
                      <el-button size="small" @click.stop="flyToPlace(place)">
                        <el-icon><Location /></el-icon>
                      </el-button>
                    </div>
                  </div>
                </div>
              </div>
            </el-tab-pane>

            <!-- 路线规划 -->
            <el-tab-pane label="路线规划" name="route">
              <div class="tab-content">
                <RoutePanel
                  :places="places"
                  @route-planned="handleRoutePlanned"
                  @place-select="selectPlace"
                />
              </div>
            </el-tab-pane>

            <!-- 附近设施 -->
            <el-tab-pane label="附近设施" name="nearby">
              <div class="tab-content">
                <div class="nearby-filters">
                  <el-select
                    v-model="nearbyType"
                    placeholder="选择设施类型"
                    @change="searchNearby"
                  >
                    <el-option label="卫生间" value="restroom" />
                    <el-option label="餐厅" value="restaurant" />
                    <el-option label="停车场" value="parking" />
                    <el-option label="购物" value="shopping" />
                  </el-select>

                  <el-input-number
                    v-model="nearbyRadius"
                    :min="100"
                    :max="5000"
                    :step="100"
                    placeholder="半径(米)"
                    @change="searchNearby"
                  />
                </div>

                <div class="nearby-results">
                  <div
                    v-for="facility in nearbyFacilities"
                    :key="facility.id"
                    class="facility-item"
                    @click="selectPlace(facility)"
                  >
                    <div class="facility-info">
                      <h4>{{ facility.name }}</h4>
                      <p class="facility-distance">
                        距离: {{ formatDistance(facility.distance) }}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </el-tab-pane>
          </el-tabs>
        </div>
      </aside>

      <!-- 地图区域 -->
      <main class="map-main">
        <MapCanvas
          ref="mapCanvasRef"
          :center="mapCenter"
          :zoom="mapZoom"
          :places="displayPlaces"
          @map-ready="handleMapReady"
          @place-click="handlePlaceClick"
          @route-update="handleRouteUpdate"
        />

        <!-- 地图工具栏 -->
        <div class="map-toolbar">
          <el-button-group>
            <el-button size="small" @click="getCurrentLocation">
              <el-icon><Location /></el-icon>
              定位
            </el-button>
            <el-button size="small" @click="toggleFullscreen">
              <el-icon><FullScreen /></el-icon>
              全屏
            </el-button>
            <el-button size="small" @click="clearAll">
              <el-icon><Delete /></el-icon>
              清除
            </el-button>
          </el-button-group>
        </div>

        <!-- 地图信息面板 -->
        <div v-if="selectedPlace" class="map-info-panel">
          <el-card>
            <template #header>
              <div class="info-header">
                <h4>{{ selectedPlace.name }}</h4>
                <el-button size="small" text @click="closeInfoPanel">
                  <el-icon><Close /></el-icon>
                </el-button>
              </div>
            </template>

            <div class="place-detail">
              <div class="detail-item">
                <span class="label">类型:</span>
                <el-tag :type="getTypeTagType(selectedPlace.type)">
                  {{ getTypeText(selectedPlace.type) }}
                </el-tag>
              </div>

              <div class="detail-item">
                <span class="label">分类:</span>
                <span>{{ selectedPlace.category }}</span>
              </div>

              <div class="detail-item">
                <span class="label">评分:</span>
                <el-rate
                  v-model="selectedPlace.rating"
                  disabled
                  size="small"
                />
                <span class="rating-count">({{ selectedPlace.rating_count }})</span>
              </div>

              <div v-if="selectedPlace.description" class="detail-item">
                <span class="label">描述:</span>
                <p>{{ selectedPlace.description }}</p>
              </div>

              <div class="detail-actions">
                <el-button size="small" @click="setAsStart">
                  设为起点
                </el-button>
                <el-button size="small" @click="setAsEnd">
                  设为终点
                </el-button>
                <el-button size="small" @click="viewDetail">
                  查看详情
                </el-button>
              </div>
            </div>
          </el-card>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useMapStore } from '@/stores/map'
import { useRouteStore } from '@/stores/route'
import {
  Search, Location, Expand, Fold, FullScreen, Delete, Close
} from '@element-plus/icons-vue'
import MapCanvas from '@/components/MapCanvas.vue'
import RoutePanel from '@/components/RoutePanel.vue'
import { placesApi } from '@/api/places'
import { nearbyApi } from '@/api/nearby'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const mapStore = useMapStore()
const routeStore = useRouteStore()

// 组件引用
const mapCanvasRef = ref()

// 响应式数据
const sidebarCollapsed = ref(false)
const activeTab = ref('search')
const searchQuery = ref('')
const selectedCategories = ref([])
const places = ref([])
const nearbyType = ref('')
const nearbyRadius = ref(1000)
const nearbyFacilities = ref([])

// 地图状态
const mapCenter = ref([39.9042, 116.4074])
const mapZoom = ref(13)

// 分类数据
const categories = ref([
  '景点', '博物馆', '公园', '建筑', '设施'
])

// 计算属性
const filteredPlaces = computed(() => {
  let result = places.value

  // 搜索过滤
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    result = result.filter(place =>
      place.name.toLowerCase().includes(query) ||
      place.category.toLowerCase().includes(query)
    )
  }

  // 分类过滤
  if (selectedCategories.value.length > 0) {
    result = result.filter(place =>
      selectedCategories.value.includes(place.category)
    )
  }

  return result
})

const displayPlaces = computed(() => {
  return activeTab.value === 'nearby' ? nearbyFacilities.value : filteredPlaces.value
})

const selectedPlace = computed(() => mapStore.selectedPlace)

// 方法
const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleTabChange = (tabName) => {
  activeTab.value = tabName
  
  if (tabName === 'nearby' && selectedPlace.value) {
    searchNearby()
  }
}

const handleSearch = () => {
  // 搜索防抖
  clearTimeout(searchDebounceTimer)
  searchDebounceTimer = setTimeout(() => {
    if (searchQuery.value) {
      searchPlaces()
    }
  }, 300)
}

const searchPlaces = async () => {
  try {
    const response = await placesApi.search({
      q: searchQuery.value,
      limit: 50
    })
    places.value = response.data?.items || []
    
    console.log('搜索结果:', {
      query: searchQuery.value,
      count: places.value.length,
      items: places.value.map(p => ({ name: p.name, type: p.type || 'unknown' }))
    })
  } catch (error) {
    console.error('搜索景点失败:', error)
    places.value = []
  }
}

const filterPlaces = () => {
  // 分类筛选逻辑已在计算属性中处理
}

const selectPlace = (place) => {
  mapStore.setSelectedPlace(place)
  mapStore.flyToPlace(place)
}

const flyToPlace = (place) => {
  mapStore.flyToPlace(place)
}

const handleMapReady = (map) => {
  console.log('地图已准备就绪')
  
  // 处理路由参数
  const { start, end, tab } = route.query
  
  if (tab) {
    activeTab.value = tab
  }
  
  if (start) {
    // 设置起点
    loadPlaceAndSetAsStart(start)
  }
  
  if (end) {
    // 设置终点
    loadPlaceAndSetAsEnd(end)
  }
}

const handlePlaceClick = (place) => {
  selectPlace(place)
}

const handleRoutePlanned = (routeData) => {
  // 路线规划完成后的处理
  ElMessage.success('路线规划完成')
}

const handleRouteUpdate = (routeData) => {
  // 路线更新处理
}

const searchNearby = async () => {
  if (!selectedPlace.value) {
    ElMessage.warning('请先选择一个地点')
    return
  }

  try {
    const response = await nearbyApi.getFacilities({
      node_id: selectedPlace.value.id,
      radius_m: nearbyRadius.value,
      category: nearbyType.value,
      limit: 20
    })
    nearbyFacilities.value = response.data || []
  } catch (error) {
    console.error('搜索附近设施失败:', error)
    ElMessage.error('搜索附近设施失败')
  }
}

const getCurrentLocation = () => {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords
        mapCenter.value = [latitude, longitude]
        mapZoom.value = 15
        ElMessage.success('定位成功')
      },
      (error) => {
        ElMessage.error('定位失败，请检查定位权限')
      }
    )
  } else {
    ElMessage.error('浏览器不支持定位功能')
  }
}

const toggleFullscreen = () => {
  const mapElement = document.querySelector('.map-main')
  if (!document.fullscreenElement) {
    mapElement.requestFullscreen()
  } else {
    document.exitFullscreen()
  }
}

const clearAll = () => {
  routeStore.clearRoute()
  mapStore.clearSelection()
  searchQuery.value = ''
  selectedCategories.value = []
  nearbyFacilities.value = []
}

const closeInfoPanel = () => {
  mapStore.clearSelection()
}

const setAsStart = () => {
  if (!selectedPlace.value) return
  
  ElMessage.success(`已设置 ${selectedPlace.value.name} 为起点`)
  activeTab.value = 'route'
  
  // 这里可以设置路线规划的起点
}

const setAsEnd = () => {
  if (!selectedPlace.value) return
  
  ElMessage.success(`已设置 ${selectedPlace.value.name} 为终点`)
  activeTab.value = 'route'
  
  // 这里可以设置路线规划的终点
}

const viewDetail = () => {
  if (!selectedPlace.value) return
  router.push(`/place/${selectedPlace.value.id}`)
}

const getTypeTagType = (type) => {
  const typeMap = {
    scenic: 'primary',
    building: 'success',
    facility: 'warning',
    junction: 'info'
  }
  return typeMap[type] || 'info'
}

const getTypeText = (type) => {
  const typeMap = {
    scenic: '景点',
    building: '建筑',
    facility: '设施',
    junction: '路口'
  }
  return typeMap[type] || type
}

const formatDistance = (distance) => {
  if (distance < 1000) {
    return `${Math.round(distance)}m`
  } else {
    return `${(distance / 1000).toFixed(1)}km`
  }
}

const loadPlaceAndSetAsStart = async (placeId) => {
  try {
    const response = await placesApi.getDetail(placeId)
    const place = response.data
    if (place) {
      setAsStart()
      selectPlace(place)
    }
  } catch (error) {
    console.error('加载地点失败:', error)
  }
}

const loadPlaceAndSetAsEnd = async (placeId) => {
  try {
    const response = await placesApi.getDetail(placeId)
    const place = response.data
    if (place) {
      setAsEnd()
      selectPlace(place)
    }
  } catch (error) {
    console.error('加载地点失败:', error)
  }
}

// 搜索防抖定时器
let searchDebounceTimer = null

// 初始化数据
const initData = async () => {
  try {
    // 优先获取景区数据，因为这是用户主要查看的
    const scenicResponse = await placesApi.getScenicList({ limit: 100 })
    const scenicPlaces = scenicResponse.data?.items || []
    
    // 也获取内部地点数据
    const placeResponse = await placesApi.getList({ limit: 100 })
    const internalPlaces = placeResponse.data?.items || []
    
    // 合并数据，景区优先显示
    places.value = [...scenicPlaces, ...internalPlaces]
    
    console.log('加载景点数据:', {
      scenic: scenicPlaces.length,
      internal: internalPlaces.length,
      total: places.value.length
    })
  } catch (error) {
    console.error('加载景点数据失败:', error)
    places.value = []
  }
}

// 监听路由变化
watch(() => route.query, (newQuery) => {
  if (newQuery.tab) {
    activeTab.value = newQuery.tab
  }
})

onMounted(() => {
  initData()
})
</script>

<style lang="scss" scoped>
.map-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.map-layout {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.map-sidebar {
  width: 350px;
  background: white;
  border-right: 1px solid #e4e7ed;
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;

  &.collapsed {
    width: 60px;
  }
}

.sidebar-header {
  padding: 16px;
  border-bottom: 1px solid #e4e7ed;
  display: flex;
  justify-content: space-between;
  align-items: center;

  h3 {
    margin: 0;
    font-size: 16px;
    color: #303133;
  }
}

.sidebar-content {
  flex: 1;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.tab-content {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

.filter-section {
  margin: 16px 0;

  h4 {
    margin: 0 0 8px 0;
    font-size: 14px;
    color: #606266;
  }
}

.search-results,
.nearby-results {
  margin-top: 16px;
  max-height: 400px;
  overflow-y: auto;
}

.place-item,
.facility-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  border: 1px solid #f0f0f0;
  border-radius: 4px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: all 0.3s;

  &:hover {
    background: #f8f9fa;
    border-color: #e4e7ed;
  }

  .place-info,
  .facility-info {
    flex: 1;

    h4 {
      margin: 0 0 4px 0;
      font-size: 14px;
      color: #303133;
    }

    .place-category,
    .facility-distance {
      font-size: 12px;
      color: #909399;
      margin: 0;
    }
  }
}

.nearby-filters {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;

  .el-select {
    flex: 1;
  }
}

.map-main {
  flex: 1;
  position: relative;
  background: #f0f2f5;
}

.map-toolbar {
  position: absolute;
  top: 16px;
  left: 16px;
  z-index: 1000;
  background: white;
  border-radius: 4px;
  padding: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.map-info-panel {
  position: absolute;
  bottom: 16px;
  left: 16px;
  width: 300px;
  z-index: 1000;

  .info-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    h4 {
      margin: 0;
      font-size: 16px;
      color: #303133;
    }
  }

  .place-detail {
    .detail-item {
      display: flex;
      align-items: center;
      margin-bottom: 8px;

      .label {
        font-weight: 500;
        margin-right: 8px;
        min-width: 50px;
        color: #606266;
      }

      p {
        margin: 0;
        color: #303133;
        line-height: 1.4;
      }
    }

    .detail-actions {
      display: flex;
      gap: 8px;
      margin-top: 12px;

      .el-button {
        flex: 1;
      }
    }
  }
}

// 响应式设计
@media (max-width: 768px) {
  .map-sidebar {
    position: absolute;
    z-index: 1001;
    height: 100%;
    transform: translateX(0);

    &.collapsed {
      transform: translateX(-100%);
    }
  }

  .map-info-panel {
    width: calc(100vw - 32px);
    left: 16px;
    right: 16px;
  }
}
</style>
