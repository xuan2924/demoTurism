<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import {
  clearInternalSpotHistory,
  getInternalSpotHistory,
  getInternalSpots,
  saveInternalSpotHistory,
  type InternalSpotItem,
} from '../../utils/internal-spot'
import type { OverpassJson } from '../../utils/osm-render'
import { buildApiUrl } from '../../utils/api-base'

const role = shallowRef<'origin' | 'destination' | 'waypoint'>('origin')
const index = shallowRef(0)
const keyword = shallowRef('')
const loading = shallowRef(true)
const scrollIntoViewId = shallowRef('')
const selectedSpotName = shallowRef('')

const history = ref<InternalSpotItem[]>([])
const allSpots = ref<InternalSpotItem[]>([])

function filterSpots(spots: InternalSpotItem[]) {
  if (!keyword.value.trim()) {
    return spots
  }

  const normalizedKeyword = keyword.value.toLowerCase()
  return spots.filter((spot) => spot.name.toLowerCase().includes(normalizedKeyword))
}

const filteredHistory = computed(() => filterSpots(history.value))

const spotsByInitial = computed(() => {
  const groups: Record<string, InternalSpotItem[]> = {}

  allSpots.value.forEach((spot) => {
    if (!groups[spot.initial]) {
      groups[spot.initial] = []
    }
    groups[spot.initial].push(spot)
  })

  return groups
})

const groupedSpotSections = computed(() =>
  Object.keys(spotsByInitial.value)
    .sort()
    .map((initial) => ({
      initial,
      spots: spotsByInitial.value[initial],
    }))
)

const availableLetters = computed(() => groupedSpotSections.value.map((section) => section.initial))
const filteredAllSpots = computed(() => filterSpots(allSpots.value))

async function loadSpots() {
  try {
    loading.value = true

    const osmData = uni.getStorageSync('currentOsmData') as OverpassJson | undefined
    if (!osmData?.elements?.length) {
      uni.showToast({ title: '请先选择景点', icon: 'none' })
      allSpots.value = []
      history.value = []
      return
    }

    allSpots.value = getInternalSpots(osmData)
    history.value = selectedSpotName.value
      ? getInternalSpotHistory(selectedSpotName.value)
      : []
  } catch (error) {
    console.error('加载内部景点失败:', error)
    uni.showToast({
      title: error instanceof Error ? error.message : '加载失败',
      icon: 'none',
    })
  } finally {
    loading.value = false
  }
}

function closePage() {
  uni.navigateBack()
}

function clearHistory() {
  if (!selectedSpotName.value) return
  clearInternalSpotHistory(selectedSpotName.value)
  history.value = []
}

function selectSpot(spot: InternalSpotItem) {
  if (selectedSpotName.value) {
    saveInternalSpotHistory(selectedSpotName.value, spot)
  }

  const eventData = {
    id: spot.id,
    name: spot.name,
    lat: spot.lat,
    lon: spot.lon,
    role: role.value,
    index: index.value,
  }

  uni.$emit('spotSelected', eventData)
  uni.setStorageSync('pendingSpotSelection', eventData)
  uni.navigateBack()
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

// 使用我的位置
function useMyLocation() {
  if (!allSpots.value.length) {
    uni.showToast({ title: '暂无可用景点', icon: 'none' })
    return
  }

  uni.showLoading({ title: '定位中' })
  uni.getLocation({
    type: 'wgs84',
    success: (res) => {
      uni.hideLoading()
      const { latitude, longitude } = res

      // 找到最近的景点
      let nearestSpot: InternalSpotItem | null = null
      let minDistance = Infinity

      for (const spot of allSpots.value) {
        const distance = haversineDistance(latitude, longitude, spot.lat, spot.lon)
        if (distance < minDistance) {
          minDistance = distance
          nearestSpot = spot
        }
      }

      if (nearestSpot) {
        selectSpot(nearestSpot)
      } else {
        uni.showToast({ title: '未找到附近景点', icon: 'none' })
      }
    },
    fail: () => {
      uni.hideLoading()
      uni.showToast({ title: '定位失败，请检查权限', icon: 'none' })
    },
  })
}

function pickLetter(letter: string) {
  if (keyword.value) return
  if (!availableLetters.value.includes(letter) && letter !== 'history') return

  scrollIntoViewId.value = ''
  setTimeout(() => {
    scrollIntoViewId.value = `section-${letter}`
  }, 50)
}

onLoad((options) => {
  if (options.role) {
    role.value = options.role as 'origin' | 'destination' | 'waypoint'
  }
  if (options.index) {
    index.value = Number.parseInt(options.index, 10) || 0
  }
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
})

onMounted(() => {
  loadSpots()

  // 监听从附近页面回传的数据
  uni.$on('selectFacilityAsPoint', handleFacilitySelected)
})

onBeforeUnmount(() => {
  uni.$off('selectFacilityAsPoint', handleFacilitySelected)
})

// 跳转到附近设施页面（内部模式）
function goNearbyFacilities() {
  uni.navigateTo({
    url: `/pages/discovery/nearby?mode=internal&spotName=${encodeURIComponent(selectedSpotName.value)}`
  })
}

// 处理从附近页面选择的设施
function handleFacilitySelected(data: { id: number; name: string; roadNodeId: number; lat?: number; lon?: number }) {
  // 直接设置数据，不调用 selectSpot（避免重复 navigateBack）
  const eventData = {
    id: data.roadNodeId,
    name: data.name,
    lat: data.lat || 0,
    lon: data.lon || 0,
    role: role.value,
    index: index.value,
  }

  uni.$emit('spotSelected', eventData)
  uni.setStorageSync('pendingSpotSelection', eventData)

  // 延迟返回，等 nearby.vue 的 navigateBack 完成
  setTimeout(() => {
    uni.navigateBack()
  }, 100)
}
</script>

<template>
  <view class="page">
    <view class="nav-bar">
      <view class="nav-left" @click="goNearbyFacilities">
        <image class="nav-left-icon" src="/static/icons/location.svg" mode="aspectFit" />
        <text class="nav-left-text">附近设施</text>
      </view>
      <text class="nav-title">选择地点</text>
      <view class="nav-close" @click="closePage">
        <text class="nav-close-icon">×</text>
      </view>
    </view>

    <view class="search-wrap">
      <view class="search-box">
        <text class="search-icon">⌕</text>
        <input
          v-model="keyword"
          class="search-input"
          placeholder="搜索设施/景点"
          placeholder-class="search-placeholder"
          confirm-type="search"
        />
        <view class="location-btn" @click="useMyLocation">
          <text class="location-icon">◎</text>
          <text class="location-text">我的位置</text>
        </view>
      </view>
    </view>

    <scroll-view show-scrollbar="false"
      scroll-y
      class="scroll-area"
      :scroll-into-view="scrollIntoViewId"
      scroll-with-animation
    >
      <view v-if="filteredHistory.length" id="section-history" class="section">
        <view class="section-head">
          <text class="section-title">历史选择</text>
          <view class="clear-btn" @click="clearHistory">
            <text class="clear-icon">⌫</text>
            <text class="clear-text">清除</text>
          </view>
        </view>
        <view class="spot-grid">
          <view
            v-for="spot in filteredHistory"
            :key="`history-${spot.id}`"
            class="spot-chip"
            @click="selectSpot(spot)"
          >
            <text class="spot-chip-text">{{ spot.name }}</text>
          </view>
        </view>
      </view>

      <view class="section">
        <view class="section-head">
          <text class="section-title">字母索引</text>
        </view>
        <view class="letter-grid">
          <view
            v-for="letter in availableLetters"
            :key="letter"
            class="letter-chip"
            @click="pickLetter(letter)"
          >
            <text class="letter-text">{{ letter }}</text>
          </view>
        </view>
      </view>

      <template v-if="!keyword">
        <view
          v-for="section in groupedSpotSections"
          :id="`section-${section.initial}`"
          :key="section.initial"
          class="section"
        >
          <view class="section-head">
            <text class="section-title">{{ section.initial }}</text>
          </view>
          <view class="spot-grid">
            <view
              v-for="spot in section.spots"
              :key="spot.id"
              class="spot-chip"
              @click="selectSpot(spot)"
            >
              <text class="spot-chip-text">{{ spot.name }}</text>
            </view>
          </view>
        </view>
      </template>

      <view v-if="keyword && filteredAllSpots.length" class="section">
        <view class="section-head">
          <text class="section-title">搜索结果</text>
        </view>
        <view class="spot-grid">
          <view
            v-for="spot in filteredAllSpots"
            :key="spot.id"
            class="spot-chip"
            @click="selectSpot(spot)"
          >
            <text class="spot-chip-text">{{ spot.name }}</text>
          </view>
        </view>
      </view>

      <view v-if="keyword && !filteredAllSpots.length && !loading" class="section">
        <view class="empty-result">
          <text class="empty-text">未找到匹配的地点</text>
        </view>
      </view>

      <view v-if="loading" class="loading-section">
        <text class="loading-text">加载中...</text>
      </view>
    </scroll-view>

    <view v-if="availableLetters.length" class="side-index">
      <text v-if="history.length" class="side-tag" @click="pickLetter('history')">历史</text>
      <text
        v-for="letter in availableLetters"
        :key="`side-${letter}`"
        class="side-letter"
        @click="pickLetter(letter)"
      >{{ letter }}</text>
    </view>
  </view>
</template>

<style scoped>
.page {
  height: 100vh;
  overflow: hidden;
  background: var(--app-page-bg);
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
  position: relative;
}

.nav-bar {
  position: relative;
  height: 88rpx;
  padding-top: var(--status-bar-height);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: content-box;
}

.nav-title {
  font-size: 34rpx;
  font-weight: 600;
  color: var(--app-text);
  line-height: 1;
}

.nav-close {
  position: absolute;
  right: 28rpx;
  top: calc(var(--status-bar-height) + 18rpx);
  width: 52rpx;
  height: 52rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-left {
  position: absolute;
  left: 28rpx;
  top: calc(var(--status-bar-height) + 18rpx);
  display: flex;
  align-items: center;
  gap: 8rpx;
  padding: 8rpx 16rpx;
  border-radius: 16rpx;
  background: var(--app-primary-soft);
  border: 2rpx solid var(--app-primary);
}

.nav-left-icon {
  width: 28rpx;
  height: 28rpx;
}

.nav-left-text {
  font-size: 24rpx;
  color: var(--app-primary);
  font-weight: 600;
}

.nav-close-icon {
  font-size: 44rpx;
  line-height: 1;
  color: var(--app-text-muted);
}

.search-wrap {
  padding: 16rpx 32rpx 24rpx;
}

.search-box {
  height: 76rpx;
  border-radius: 999rpx;
  background: var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  padding: 0 28rpx;
  gap: 16rpx;
}

.search-icon {
  font-size: 32rpx;
  color: var(--app-text-soft);
  line-height: 1;
}

.search-input {
  flex: 1;
  font-size: 28rpx;
  color: var(--app-text);
  height: 100%;
}

.search-placeholder {
  color: var(--app-text-soft);
}

.location-btn {
  display: flex;
  align-items: center;
  gap: 6rpx;
  padding-left: 16rpx;
  border-left: 1rpx solid var(--app-border);
}

.location-icon {
  font-size: 32rpx;
  color: var(--app-primary);
  position: relative;
  top: -2rpx;
}

.location-text {
  font-size: 26rpx;
  color: var(--app-primary);
}

.scroll-area {
  flex: 1;
  min-height: 0;
  padding: 0 72rpx 48rpx 32rpx;
  box-sizing: border-box;
}

.section {
  margin-top: 28rpx;
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20rpx;
}

.section-title {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
  line-height: 1;
}

.clear-btn {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.clear-icon,
.clear-text {
  font-size: 26rpx;
  color: var(--app-text-soft);
  line-height: 1;
}

.spot-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16rpx;
}

.spot-chip {
  min-height: 88rpx;
  border-radius: 14rpx;
  background: var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  padding: 14rpx 12rpx;
}

.spot-chip-text {
  font-size: 26rpx;
  color: var(--app-text);
  line-height: 1.35;
  text-align: center;
  white-space: normal;
  word-break: break-all;
}

.letter-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.letter-chip {
  width: calc((100% - 112rpx) / 8);
  height: 72rpx;
  border-radius: 14rpx;
  background: var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
  display: flex;
  align-items: center;
  justify-content: center;
}

.letter-text {
  font-size: 28rpx;
  font-weight: 600;
  color: var(--app-text);
  line-height: 1;
}

.side-index {
  position: fixed;
  right: 16rpx;
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2rpx;
  padding: 8rpx 6rpx;
}

.side-tag {
  font-size: 20rpx;
  color: var(--app-primary);
  line-height: 1.2;
  writing-mode: vertical-rl;
  letter-spacing: 2rpx;
  margin-bottom: 6rpx;
}

.side-letter {
  font-size: 22rpx;
  color: var(--app-primary);
  line-height: 1.2;
  font-weight: 500;
}

.empty-result {
  padding: 60rpx 0;
  text-align: center;
}

.empty-text {
  font-size: 28rpx;
  color: var(--app-text-soft);
}

.loading-section {
  padding: 60rpx 0;
  text-align: center;
}

.loading-text {
  font-size: 28rpx;
  color: var(--app-text-soft);
}
</style>

