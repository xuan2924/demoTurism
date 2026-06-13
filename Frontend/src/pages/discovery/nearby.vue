<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

    <!-- 顶部栏（内部模式隐藏） -->
    <view v-if="!isInternalMode" class="header-main">
      <view class="nav-content">
        <view class="back-btn" @click="goBack">
          <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
        </view>
        <view class="switch-row">
          <view class="switch-tab active">
            <text class="switch-text active">附近</text>
            <view class="switch-line"></view>
          </view>
          <text class="switch-text muted" @click="switchTab('diary')">日记</text>
          <text class="switch-text muted" @click="switchTab('food')">美食</text>
        </view>
        <view class="avatar" @click="goProfile">
          <AppAvatarBadge text="旅" :size="75" :font-size="34" :core-inset="6" />
        </view>
      </view>
    </view>

    <!-- 内部模式顶部栏 -->
    <view v-else class="header-internal">
      <view class="back-btn" @click="goBack">
        <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
      </view>
      <text class="header-internal-title">附近设施</text>
      <view class="header-internal-spacer"></view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="scroll-inner">
        <!-- 景点选择区域（内部模式只显示名称） -->
        <view v-if="isInternalMode" class="spot-display">
          <image class="spot-display-icon" src="/static/icons/location.svg" mode="aspectFit" />
          <text class="spot-display-name">{{ selectedSpotName }}</text>
        </view>
        <view v-else class="spot-selector" @click="selectSpot">
          <view class="spot-selector-content">
            <image class="spot-selector-icon" src="/static/icons/location.svg" mode="aspectFit" />
            <view class="spot-selector-info">
              <text class="spot-selector-label">当前景区</text>
              <text class="spot-selector-name">{{ selectedSpotName || '请选择景区' }}</text>
            </view>
          </view>
          <text class="spot-selector-arrow">›</text>
        </view>

        <!-- 加载中状态 -->
        <view v-if="loading" class="loading-state">
          <text class="loading-text">加载中...</text>
        </view>

        <!-- 未选择景点状态 -->
        <view v-else-if="!selectedSpotName" class="empty-state">
          <image class="empty-icon" src="/static/icons/location.svg" mode="aspectFit" />
          <text class="empty-title">请选择景区</text>
          <text class="empty-desc">选择景区后即可查看附近设施</text>
          <view class="empty-btn" @click="selectSpot">
            <text class="empty-btn-text">选择景区</text>
          </view>
        </view>

        <!-- 设施列表 -->
        <template v-else>
          <!-- 分类标签 -->
          <view class="category-panel">
            <view class="category-panel-head">
              <text class="category-panel-title">设施分类</text>
              <text class="category-panel-count">共 {{ facilities.length }} 项</text>
            </view>

            <scroll-view scroll-x class="category-scroll">
              <view class="category-row">
                <view
                  v-for="cat in displayCategories"
                  :key="cat.key"
                  class="category-item"
                  :class="{ active: currentCategory === cat.key }"
                  @click="switchCategory(cat.key)"
                >
                  <view class="category-icon-wrap">
                    <image
                      class="category-icon"
                      :src="getCategoryIcon(cat.key)"
                      mode="aspectFit"
                    />
                  </view>
                  <text class="category-name">{{ cat.label }}</text>
                </view>
              </view>
            </scroll-view>
          </view>

          <!-- 搜索框 -->
          <view class="search-bar">
            <view class="search-box">
              <image class="search-icon" src="/static/icons/location.svg" mode="aspectFit" />
              <input
                v-model="keyword"
                class="search-input"
                placeholder="搜索设施名称或类别"
                placeholder-class="search-placeholder"
                confirm-type="search"
                @confirm="handleSearch"
              />
              <view v-if="keyword" class="search-clear" @click="clearSearch">
                <text class="search-clear-icon">×</text>
              </view>
            </view>
          </view>

          <!-- 设施列表 -->
          <view class="list-head">
            <view>
              <text class="list-eyebrow">NEARBY FACILITIES</text>
              <text class="list-title">{{ currentCategoryLabel }}推荐</text>
            </view>
            <text class="list-count">{{ filteredFacilities.length }} 项</text>
          </view>

          <view v-if="filteredFacilities.length > 0" class="facility-list">
            <view
              v-for="item in filteredFacilities"
              :key="item.id"
              class="facility-card"
            >
              <view class="facility-accent"></view>
              <view class="facility-icon-wrap">
                <image
                  class="facility-icon"
                  :src="getCategoryIcon(item.categoryGroup)"
                  mode="aspectFit"
                />
              </view>
              <view class="facility-info">
                <text class="facility-name">{{ item.name }}</text>
                <view class="facility-meta">
                  <text class="facility-rating">★ {{ getRandomRating(item.id) }}</text>
                  <text class="facility-dot">·</text>
                  <text class="facility-category">{{ item.categoryLabel }}</text>
                </view>
                <view class="facility-distance">
                  <image class="facility-distance-icon" src="/static/icons/location.svg" mode="aspectFit" />
                  <text class="facility-distance-text">步行 {{ item.distanceText }} · 约 {{ item.durationText }}</text>
                </view>
              </view>
              <view class="facility-nav-btn" @click="startNavigation(item)">
                <image class="facility-nav-icon" src="/static/icons/nav.svg" mode="aspectFit" />
                <text class="facility-nav-text">导航</text>
              </view>
            </view>
          </view>

          <!-- 空状态 -->
          <view v-else class="empty-facilities">
            <text class="empty-facilities-text">暂无匹配的设施</text>
          </view>
        </template>

        <view class="content-bottom-space"></view>
      </view>
    </scroll-view>

    <!-- 底部 tab bar（内部模式隐藏） -->
    <AppBottomTabBar
      v-if="!isInternalMode"
      active-key="discovery"
      :items="tabs.map(tab => ({ key: tab.key, label: tab.text, icon: tab.icon, activeIcon: tab.iconActive }))"
      @select="handleTabSelect"
    />
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'

import AppAvatarBadge from '../../components/common/AppAvatarBadge.vue'
import AppBottomTabBar from '../../components/common/AppBottomTabBar.vue'
import { buildApiUrl } from '../../utils/api-base'
import {
  queryFacilities,
  getFacilityCategories,
  type FacilityItem,
  type FacilityCategory,
} from '../../utils/facility-api'

interface TabItem {
  key: string
  text: string
  icon: string
  iconActive: string
  active: boolean
  url: string
  tabBar: boolean
}

const selectedSpotName = ref('')
const selectedSpotId = ref(0)
const loading = ref(false)
const facilities = ref<FacilityItem[]>([])
const categories = ref<FacilityCategory[]>([])
const currentCategory = ref('all')
const keyword = ref('')

// 内部模式：从导航页的起终点选择页进入
const isInternalMode = ref(false)

const tabs: TabItem[] = [
  { key: 'home', text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false, url: '/pages/index/index', tabBar: true },
  { key: 'nav', text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false, url: '/pages/navigation/outdoor', tabBar: true },
  { key: 'trip', text: '行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: false, url: '/pages/trip/index', tabBar: true },
  { key: 'discovery', text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: true, url: '/pages/diary/index', tabBar: true },
]

// 显示的分类列表（后端已包含"全部"）
const displayCategories = computed(() => {
  return categories.value
})

// 当前分类标签
const currentCategoryLabel = computed(() => {
  const cat = displayCategories.value.find(c => c.key === currentCategory.value)
  return cat ? cat.label : '全部'
})

// 过滤后的设施
const filteredFacilities = computed(() => {
  let result = facilities.value

  // 按分类过滤
  if (currentCategory.value !== 'all') {
    result = result.filter(f => f.categoryGroup === currentCategory.value)
  }

  // 按关键词过滤
  if (keyword.value) {
    const kw = keyword.value.toLowerCase()
    result = result.filter(f =>
      f.name.toLowerCase().includes(kw) ||
      f.categoryLabel.toLowerCase().includes(kw) ||
      f.category.toLowerCase().includes(kw)
    )
  }

  return result
})

// 获取分类图标
function getCategoryIcon(category: string): string {
  const iconMap: Record<string, string> = {
    all: '/static/icons/location.svg',
    food: '/static/icons/chip-food.svg',
    shopping: '/static/icons/shop.svg',
    service: '/static/icons/bank.svg',
    accommodation: '/static/icons/hotel.svg',
    tourism: '/static/icons/location.svg',
    education: '/static/icons/location.svg',
    leisure: '/static/icons/location.svg',
    // 餐饮细分
    restaurant: '/static/icons/chip-food.svg',
    cafe: '/static/icons/chip-food.svg',
    fast_food: '/static/icons/chip-food.svg',
    bar: '/static/icons/chip-food.svg',
    pub: '/static/icons/chip-food.svg',
    food_court: '/static/icons/chip-food.svg',
    biergarten: '/static/icons/chip-food.svg',
    // 购物细分
    supermarket: '/static/icons/shop.svg',
    convenience: '/static/icons/shop.svg',
    gift: '/static/icons/shop.svg',
    bakery: '/static/icons/shop.svg',
    clothes: '/static/icons/shop.svg',
    books: '/static/icons/shop.svg',
    department_store: '/static/icons/shop.svg',
    general: '/static/icons/shop.svg',
    mall: '/static/icons/shop.svg',
    marketplace: '/static/icons/shop.svg',
    // 服务细分
    toilets: '/static/icons/bank.svg',
    atm: '/static/icons/bank.svg',
    post_office: '/static/icons/bank.svg',
    police: '/static/icons/bank.svg',
    fire_station: '/static/icons/bank.svg',
    telephone: '/static/icons/bank.svg',
    drinking_water: '/static/icons/bank.svg',
    shelter: '/static/icons/bank.svg',
    bench: '/static/icons/bank.svg',
    information: '/static/icons/bank.svg',
    // 住宿细分
    hostel: '/static/icons/hotel.svg',
    guest_house: '/static/icons/hotel.svg',
    motel: '/static/icons/hotel.svg',
    apartment: '/static/icons/hotel.svg',
    // 景点细分
    viewpoint: '/static/icons/location.svg',
    artwork: '/static/icons/location.svg',
    // 教育细分
    school: '/static/icons/location.svg',
    college: '/static/icons/location.svg',
    university: '/static/icons/location.svg',
    library: '/static/icons/location.svg',
    kindergarten: '/static/icons/location.svg',
    // 休闲细分
    garden: '/static/icons/location.svg',
    park: '/static/icons/location.svg',
    playground: '/static/icons/location.svg',
    sports_centre: '/static/icons/location.svg',
    fitness_centre: '/static/icons/location.svg',
    swimming_pool: '/static/icons/location.svg',
    // 其他
    parking: '/static/icons/parking.svg',
    hospital: '/static/icons/hospital.svg',
    pharmacy: '/static/icons/hospital.svg',
    bank: '/static/icons/bank.svg',
    place_of_worship: '/static/icons/location.svg',
  }
  return iconMap[category] || '/static/icons/location.svg'
}

// 生成随机评分（基于ID的确定性随机）
function getRandomRating(id: number): string {
  const seed = id % 10
  const ratings = ['4.2', '4.3', '4.5', '4.6', '4.7', '4.8', '4.1', '4.4', '4.0', '3.9']
  return ratings[seed]
}

// 选择景点
function selectSpot() {
  uni.navigateTo({
    url: '/pages/spot/select',
    events: {
      onSpotSelected: (name: string) => {
        selectedSpotName.value = name
        loadSpotAndFacilities(name)
      }
    }
  })
}

// 加载景点ID和设施数据
async function loadSpotAndFacilities(spotName: string) {
  loading.value = true
  try {
    // 先获取所有景点列表，找到对应的ID
    const allSpotsUrl = buildApiUrl('/api/spots/all')
    const allSpotsRes = await new Promise<any>((resolve, reject) => {
      uni.request({
        url: allSpotsUrl,
        method: 'GET',
        success: (response) => resolve(response.data),
        fail: () => reject(new Error('加载景点列表失败')),
      })
    })

    if (allSpotsRes.code === 200 && allSpotsRes.data) {
      const spot = allSpotsRes.data.find((s: any) => s.name === spotName)
      if (spot) {
        selectedSpotId.value = spot.id
        // 保存景区名称到本地存储，供导航页面使用
        uni.setStorageSync('selectedSpot', spotName)
        await loadFacilities()
      }
    }
  } catch (error) {
    console.error('加载景点失败:', error)
    uni.showToast({ title: '加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

// 计算两点间距离（Haversine公式）
function haversineDistance(lat1: number, lon1: number, lat2: number, lon2: number): number {
  const R = 6371000 // 地球半径（米）
  const phi1 = (lat1 * Math.PI) / 180
  const phi2 = (lat2 * Math.PI) / 180
  const deltaPhi = ((lat2 - lat1) * Math.PI) / 180
  const deltaLambda = ((lon2 - lon1) * Math.PI) / 180
  const a =
    Math.sin(deltaPhi / 2) * Math.sin(deltaPhi / 2) +
    Math.cos(phi1) * Math.cos(phi2) * Math.sin(deltaLambda / 2) * Math.sin(deltaLambda / 2)
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))
  return R * c
}

// 获取用户位置并判断是否在景点内
async function getUserLocationIfInSpot(): Promise<{ lat: number; lon: number } | null> {
  try {
    // 获取用户位置
    const location = await new Promise<UniApp.GetLocationSuccess>((resolve, reject) => {
      uni.getLocation({
        type: 'wgs84',
        success: resolve,
        fail: reject,
      })
    })

    const { latitude, longitude } = location

    // 获取景点边界信息（从OSM数据中提取）
    const osmUrl = buildApiUrl(`/api/spots/osm?name=${encodeURIComponent(selectedSpotName.value)}`)
    const osmRes = await new Promise<any>((resolve, reject) => {
      uni.request({
        url: osmUrl,
        method: 'GET',
        success: (response) => resolve(response.data),
        fail: reject,
      })
    })

    if (osmRes.code === 200 && osmRes.data?.elements) {
      // 计算景点边界
      const nodes = osmRes.data.elements.filter((el: any) => el.type === 'node')
      if (nodes.length > 0) {
        const lats = nodes.map((n: any) => n.lat)
        const lons = nodes.map((n: any) => n.lon)
        const centerLat = (Math.min(...lats) + Math.max(...lats)) / 2
        const centerLon = (Math.min(...lons) + Math.max(...lons)) / 2

        // 计算用户到景点中心的距离
        const distance = haversineDistance(latitude, longitude, centerLat, centerLon)

        // 如果用户距离景点中心小于2km，认为在景点内
        if (distance < 2000) {
          return { lat: latitude, lon: longitude }
        }
      }
    }

    // 用户不在景点内，返回null（使用景点中心点）
    return null
  } catch (error) {
    // 定位失败，返回null（使用景点中心点）
    console.warn('获取用户位置失败:', error)
    return null
  }
}

// 加载设施数据
async function loadFacilities() {
  if (!selectedSpotId.value) return

  try {
    // 获取用户位置（如果在景点内）
    const userLocation = await getUserLocationIfInSpot()

    // 并行加载设施和分类
    const [facilitiesData, categoriesData] = await Promise.all([
      queryFacilities({
        spotId: selectedSpotId.value,
        limit: 100,
        lat: userLocation?.lat,
        lon: userLocation?.lon,
      }),
      getFacilityCategories(selectedSpotId.value),
    ])

    facilities.value = facilitiesData.facilities
    categories.value = categoriesData.categories
  } catch (error) {
    console.error('加载设施失败:', error)
    uni.showToast({ title: '加载设施失败', icon: 'none' })
  }
}

// 切换分类
function switchCategory(category: string) {
  currentCategory.value = category
}

// 搜索
function handleSearch() {
  // 搜索已经在 computed 中处理
}

// 清除搜索
function clearSearch() {
  keyword.value = ''
}

// 开始导航
function startNavigation(item: FacilityItem) {
  // 检查 roadNodeId 是否有效
  if (!item.roadNodeId || item.roadNodeId === 0) {
    uni.showToast({ title: '该设施无法导航，未找到附近道路', icon: 'none' })
    return
  }

  if (isInternalMode.value) {
    // 内部模式：回传数据到起终点选择页
    uni.$emit('selectFacilityAsPoint', {
      id: item.id,
      name: item.name,
      roadNodeId: item.roadNodeId,
      lat: item.lat,
      lon: item.lon,
    })
    uni.navigateBack()
  } else {
    // 普通模式：跳转到导航页面
    uni.$emit('navigateToFacility', {
      name: item.name,
      category: item.categoryLabel,
      roadNodeId: item.roadNodeId,
      lat: item.lat,
      lon: item.lon,
    })
    uni.switchTab({
      url: '/pages/navigation/outdoor'
    })
  }
}

// 返回
function goBack() {
  uni.navigateBack()
}

// 切换标签
function switchTab(tab: 'nearby' | 'diary' | 'food') {
  if (tab === 'diary') {
    uni.switchTab({ url: '/pages/diary/index' })
  } else if (tab === 'food') {
    uni.navigateTo({ url: '/pages/discovery/food' })
  }
}

function goTab(tab: TabItem) {
  if (tab.active) return
  if (tab.tabBar) {
    uni.switchTab({ url: tab.url })
    return
  }
  uni.navigateTo({ url: tab.url })
}

function handleTabSelect(key: string) {
  const target = tabs.find((tab) => tab.key === key)
  if (!target) return
  goTab(target)
}

function goProfile() {
  uni.navigateTo({ url: '/pages/profile/index' })
}

// 页面加载时处理参数
onLoad((options) => {
  if (options.mode === 'internal') {
    isInternalMode.value = true
    // 内部模式：使用传入的景点名称
    if (options.spotName) {
      const spotName = decodeURIComponent(options.spotName)
      selectedSpotName.value = spotName
      loadSpotAndFacilities(spotName)
    }
  }
})

// 页面显示时检查是否有选中的景点（仅非内部模式）
onShow(() => {
  if (isInternalMode.value) return
  const spot = uni.getStorageSync('selectedSpot')
  if (spot && spot !== selectedSpotName.value) {
    selectedSpotName.value = spot
    loadSpotAndFacilities(spot)
  }
})

onMounted(() => {
  // 检查是否有缓存的选中景点
  const spot = uni.getStorageSync('selectedSpot')
  if (spot) {
    selectedSpotName.value = spot
    loadSpotAndFacilities(spot)
  }
})
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(150, 211, 255, 0.28), transparent 32%),
    radial-gradient(circle at top right, rgba(186, 225, 255, 0.32), transparent 28%),
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 38%, var(--app-page-grad-bottom) 100%);
}

.page-glow {
  position: absolute;
  z-index: 0;
  width: 320rpx;
  height: 320rpx;
  border-radius: 50%;
  filter: blur(8rpx);
  opacity: 0.42;
}

.page-glow-left {
  top: 88rpx;
  left: -120rpx;
  background: radial-gradient(circle, rgba(125, 199, 255, 0.28) 0%, rgba(125, 199, 255, 0) 72%);
}

.page-glow-right {
  top: 34rpx;
  right: -90rpx;
  background: radial-gradient(circle, rgba(191, 231, 255, 0.7) 0%, rgba(191, 231, 255, 0) 74%);
}

.page-grid {
  position: absolute;
  inset: 0;
  z-index: 0;
  opacity: 0.14;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.45) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.38) 1px, transparent 1px);
  background-size: 40rpx 40rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.35), transparent 78%);
}

.header-main {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: var(--app-surface-overlay);
  backdrop-filter: blur(10px);
  padding-top: var(--status-bar-height);
}

.nav-content {
  position: relative;
  height: 46px;
  padding: 0 45rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  background: var(--app-surface-strong);
}

/* 内部模式顶部栏 */
.header-internal {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: var(--app-surface-overlay);
  backdrop-filter: blur(10px);
  padding-top: var(--status-bar-height);
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  padding-left: 20rpx;
  padding-right: 20rpx;
}

.header-internal-title {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  width: calc(100% - 180rpx);
  font-size: 34rpx;
  font-weight: 600;
  color: var(--app-text);
  text-align: center;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  pointer-events: none;
}

.header-internal-spacer {
  display: none;
}

/* 内部模式景点显示 */
.spot-display {
  margin: 22rpx 30rpx 0;
  padding: 24rpx 28rpx;
  border-radius: 24rpx;
  background: var(--app-surface-elevated);
  border: 2rpx solid var(--app-border);
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.spot-display-icon {
  width: 40rpx;
  height: 40rpx;
}

.spot-display-name {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
}

.back-btn {
  position: absolute;
  left: 20rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-icon {
  width: 40rpx;
  height: 40rpx;
}

.switch-row {
  display: flex;
  flex-direction: row;
  flex-wrap: nowrap;
  align-items: center;
  justify-content: center;
  gap: 52rpx;
  white-space: nowrap;
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  padding-top: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
}

.scroll-inner {
  min-height: 100vh;
  box-sizing: border-box;
}

.switch-text {
  font-size: 30rpx;
  line-height: 42rpx;
  white-space: nowrap;
}

.switch-text.muted {
  color: var(--app-text-muted);
  font-weight: 400;
}

.switch-text.active {
  color: var(--app-text);
  font-weight: 500;
}

.switch-tab {
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.switch-line {
  margin-top: 2rpx;
  width: 36rpx;
  height: 3rpx;
  border-radius: 2rpx;
  background: var(--app-primary);
}

.avatar {
  position: absolute;
  right: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 景点选择器 */
.spot-selector {
  margin: 22rpx 30rpx 0;
  padding: 24rpx 28rpx;
  border-radius: 24rpx;
  background: linear-gradient(135deg, var(--app-primary-soft), var(--app-surface-elevated));
  border: 2rpx solid var(--app-primary);
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 8rpx 24rpx rgba(0, 136, 255, 0.15);
}

.spot-selector-content {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.spot-selector-icon {
  width: 48rpx;
  height: 48rpx;
}

.spot-selector-info {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}

.spot-selector-label {
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.spot-selector-name {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
}

.spot-selector-arrow {
  font-size: 40rpx;
  color: var(--app-primary);
  font-weight: 300;
}

/* 加载状态 */
.loading-state {
  padding: 120rpx 0;
  text-align: center;
}

.loading-text {
  font-size: 28rpx;
  color: var(--app-text-muted);
}

/* 空状态 */
.empty-state {
  padding: 120rpx 60rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 24rpx;
}

.empty-icon {
  width: 120rpx;
  height: 120rpx;
  opacity: 0.5;
}

.empty-title {
  font-size: 36rpx;
  font-weight: 700;
  color: var(--app-text);
}

.empty-desc {
  font-size: 26rpx;
  color: var(--app-text-muted);
  text-align: center;
}

.empty-btn {
  margin-top: 20rpx;
  padding: 20rpx 48rpx;
  border-radius: 999rpx;
  background: var(--app-primary);
}

.empty-btn-text {
  font-size: 28rpx;
  color: #fff;
  font-weight: 600;
}

/* 分类面板 */
.category-panel {
  margin: 22rpx 30rpx 0;
  padding: 6rpx 0 0;
}

.category-panel-head {
  padding: 0 0 10rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.category-panel-title {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
}

.category-panel-count {
  font-size: 24rpx;
  color: var(--app-text-muted);
}

.category-scroll {
  white-space: nowrap;
}

.category-row {
  display: flex;
  align-items: flex-start;
  gap: 24rpx;
  padding: 10rpx 0 4rpx;
}

.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  width: 100rpx;
  flex: 0 0 100rpx;
}

.category-icon-wrap {
  width: 80rpx;
  height: 80rpx;
  border-radius: 24rpx;
  background: var(--app-surface-elevated);
  border: 2rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: center;
}

.category-item.active .category-icon-wrap {
  background: linear-gradient(180deg, var(--app-primary-soft), var(--app-surface-elevated));
  border-color: var(--app-primary);
  box-shadow: 0 8rpx 16rpx rgba(0, 136, 255, 0.2);
}

.category-icon {
  width: 40rpx;
  height: 40rpx;
}

.category-name {
  font-size: 22rpx;
  color: var(--app-text-muted);
  white-space: nowrap;
}

.category-item.active .category-name {
  color: var(--app-primary);
  font-weight: 700;
}

/* 搜索框 */
.search-bar {
  margin: 22rpx 30rpx 0;
}

.search-box {
  height: 80rpx;
  border-radius: 999rpx;
  background: var(--app-surface-elevated);
  border: 2rpx solid var(--app-border);
  display: flex;
  align-items: center;
  padding: 0 28rpx;
  gap: 16rpx;
}

.search-icon {
  width: 36rpx;
  height: 36rpx;
  opacity: 0.5;
}

.search-input {
  flex: 1;
  font-size: 28rpx;
  color: var(--app-text);
  height: 100%;
}

.search-placeholder {
  color: var(--app-text-muted);
}

.search-clear {
  width: 48rpx;
  height: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.search-clear-icon {
  font-size: 36rpx;
  color: var(--app-text-muted);
}

/* 列表头部 */
.list-head {
  margin: 28rpx 30rpx 0;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 18rpx;
}

.list-eyebrow {
  display: block;
  font-size: 20rpx;
  letter-spacing: 5rpx;
  color: var(--app-text-soft);
}

.list-title {
  display: block;
  margin-top: 10rpx;
  font-size: 42rpx;
  font-weight: 700;
  color: var(--app-text);
}

.list-count {
  font-size: 24rpx;
  color: var(--app-text-muted);
}

/* 设施列表 */
.facility-list {
  padding: 22rpx 24rpx 0;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.facility-card {
  position: relative;
  overflow: hidden;
  border-radius: 28rpx;
  background: linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft));
  padding: 24rpx;
  display: flex;
  align-items: center;
  gap: 24rpx;
  box-shadow:
    0 12rpx 24rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
  box-sizing: border-box;
}

.facility-accent {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 8rpx;
  background: linear-gradient(180deg, var(--app-primary), transparent);
}

.facility-icon-wrap {
  width: 88rpx;
  height: 88rpx;
  border-radius: 24rpx;
  background: var(--app-surface-panel);
  border: 2rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.facility-icon {
  width: 48rpx;
  height: 48rpx;
}

.facility-info {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.facility-name {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.facility-meta {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.facility-rating {
  font-size: 24rpx;
  color: #f0a33a;
  font-weight: 600;
}

.facility-dot {
  font-size: 20rpx;
  color: var(--app-text-muted);
}

.facility-category {
  font-size: 24rpx;
  color: var(--app-text-muted);
}

.facility-distance {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.facility-distance-icon {
  width: 28rpx;
  height: 28rpx;
  opacity: 0.6;
}

.facility-distance-text {
  font-size: 24rpx;
  color: var(--app-primary);
  font-weight: 500;
}

/* 导航按钮 */
.facility-nav-btn {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
  padding: 16rpx 20rpx;
  border-radius: 16rpx;
  background: var(--app-primary-soft);
  border: 2rpx solid var(--app-primary);
  flex-shrink: 0;
}

.facility-nav-icon {
  width: 32rpx;
  height: 32rpx;
}

.facility-nav-text {
  font-size: 22rpx;
  color: var(--app-primary);
  font-weight: 600;
}

/* 空设施状态 */
.empty-facilities {
  padding: 80rpx 0;
  text-align: center;
}

.empty-facilities-text {
  font-size: 28rpx;
  color: var(--app-text-muted);
}

.content-bottom-space { height: calc(180rpx + env(safe-area-inset-bottom)); }

</style>
