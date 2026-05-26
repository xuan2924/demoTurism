<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import {
  clearInternalSpotHistory,
  getInternalSpotHistory,
  getInternalSpots,
  saveInternalSpotHistory,
  type InternalSpotItem,
} from '../../utils/internal-spot'
import type { OverpassJson } from '../../utils/osm-render'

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
})
</script>

<template>
  <view class="page">
    <view class="nav-bar">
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

