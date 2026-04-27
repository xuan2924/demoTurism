<template>
  <view class="page">
    <view class="nav-bar">
      <view class="nav-back" @click="goBack">
        <text class="nav-back-icon">‹</text>
      </view>
      <view class="nav-copy">
        <text class="nav-title">选择地点</text>
        <text class="nav-subtitle">{{ selectedSpotName || '当前景区' }}</text>
      </view>
      <view class="nav-placeholder"></view>
    </view>

    <view class="search-wrap">
      <view class="search-box">
        <text class="search-icon">⌕</text>
        <input
          class="search-input"
          v-model="keyword"
          placeholder="搜索景点或设施"
          placeholder-class="search-placeholder"
          confirm-type="search"
        />
      </view>
    </view>

    <scroll-view scroll-y class="scroll-area" :scroll-into-view="scrollIntoViewId" scroll-with-animation>
      <view v-if="loading" class="state-section">
        <text class="state-text">加载中...</text>
      </view>

      <view v-else-if="!hasOsmData" class="state-section">
        <text class="state-text">请先返回导航页选择景点并等待地图加载</text>
      </view>

      <view v-else>
        <view class="section" v-if="filteredHistory.length">
          <view class="section-head">
            <text class="section-title">历史选择</text>
            <view class="clear-btn" @click="clearHistory">
              <text class="clear-text">清除</text>
            </view>
          </view>
          <view class="spot-grid">
            <view
              class="spot-chip"
              v-for="item in filteredHistory"
              :key="'h-' + item.id"
              @click="pickSpot(item)"
            >
              <text class="spot-chip-text">{{ item.name }}</text>
            </view>
          </view>
        </view>

        <view class="section">
          <view class="section-head">
            <text class="section-title">字母索引</text>
          </view>
          <view class="letter-grid">
            <view
              class="letter-chip"
              v-for="ch in availableLetters"
              :key="ch"
              @click="pickLetter(ch)"
            >
              <text class="letter-text">{{ ch }}</text>
            </view>
          </view>
        </view>

        <view v-if="!keyword">
          <view v-for="section in groupedSpotSections" :key="section.initial" class="section" :id="`section-${section.initial}`">
            <view class="section-head">
              <text class="section-title">{{ section.initial }}</text>
            </view>
            <view class="spot-grid">
              <view
                class="spot-chip"
                v-for="spot in section.items"
                :key="spot.id"
                @click="pickSpot(spot)"
              >
                <text class="spot-chip-text">{{ spot.name }}</text>
              </view>
            </view>
          </view>
        </view>

        <view v-if="keyword && filteredSpots.length" class="section">
          <view class="section-head">
            <text class="section-title">搜索结果</text>
          </view>
          <view class="spot-grid">
            <view
              class="spot-chip"
              v-for="spot in filteredSpots"
              :key="spot.id"
              @click="pickSpot(spot)"
            >
              <text class="spot-chip-text">{{ spot.name }}</text>
            </view>
          </view>
        </view>

        <view v-if="keyword && !filteredSpots.length" class="state-section">
          <text class="state-text">未找到匹配的地点</text>
        </view>
      </view>
    </scroll-view>

    <view class="side-index" v-if="hasOsmData && availableLetters.length">
      <text class="side-tag" v-if="history.length">历史</text>
      <text
        class="side-letter"
        v-for="ch in availableLetters"
        :key="'s-' + ch"
        @click="pickLetter(ch)"
      >{{ ch }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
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
const hasOsmData = shallowRef(false)
const selectedSpotName = shallowRef('')
const scrollIntoViewId = shallowRef('')

const spots = ref<InternalSpotItem[]>([])
const history = ref<InternalSpotItem[]>([])

const filteredHistory = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  return q ? history.value.filter(item => item.name.toLowerCase().includes(q)) : history.value
})

const filteredSpots = computed(() => {
  const q = keyword.value.trim().toLowerCase()
  return q ? spots.value.filter(item => item.name.toLowerCase().includes(q)) : spots.value
})

const spotsByInitial = computed(() => {
  const groups: Record<string, InternalSpotItem[]> = {}
  spots.value.forEach((spot) => {
    const key = spot.initial || '#'
    if (!groups[key]) groups[key] = []
    groups[key].push(spot)
  })

  return Object.keys(groups)
    .sort((a, b) => {
      if (a === '#') return 1
      if (b === '#') return -1
      return a.localeCompare(b)
    })
    .reduce<Record<string, InternalSpotItem[]>>((result, key) => {
      result[key] = groups[key]
      return result
    }, {})
})

const availableLetters = computed(() => Object.keys(spotsByInitial.value))

const groupedSpotSections = computed(() =>
  Object.entries(spotsByInitial.value).map(([initial, items]) => ({ initial, items }))
)

function loadSpots() {
  loading.value = true
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
  history.value = getInternalSpotHistory(selectedSpotName.value)

  const cachedSpotName = uni.getStorageSync('currentOsmSpotName')
  const osmData = uni.getStorageSync('currentOsmData') as OverpassJson | undefined

  if (!selectedSpotName.value || cachedSpotName !== selectedSpotName.value || !osmData?.elements) {
    spots.value = []
    hasOsmData.value = false
    loading.value = false
    return
  }

  spots.value = getInternalSpots(osmData)
  hasOsmData.value = true
  loading.value = false
}

function pickSpot(spot: InternalSpotItem) {
  saveInternalSpotHistory(selectedSpotName.value, spot)
  history.value = getInternalSpotHistory(selectedSpotName.value)

  const payload = {
    id: spot.id,
    name: spot.name,
    role: role.value,
    index: index.value,
  }

  uni.setStorageSync('pendingSpotSelection', payload)
  uni.navigateBack()
}

function pickLetter(ch: string) {
  scrollIntoViewId.value = `section-${ch}`
  setTimeout(() => {
    scrollIntoViewId.value = ''
  }, 100)
}

function clearHistory() {
  clearInternalSpotHistory(selectedSpotName.value)
  history.value = []
}

function goBack() {
  uni.navigateBack()
}

onLoad((options) => {
  if (options.role === 'destination' || options.role === 'waypoint' || options.role === 'origin') {
    role.value = options.role
  }
  if (options.index) {
    const parsed = Number.parseInt(String(options.index), 10)
    index.value = Number.isNaN(parsed) ? 0 : parsed
  }
  loadSpots()
})
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
  position: relative;
}

.nav-bar {
  position: relative;
  min-height: 88rpx;
  padding: var(--status-bar-height) 32rpx 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-sizing: content-box;
}

.nav-back,
.nav-placeholder {
  width: 60rpx;
  height: 60rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.nav-back-icon {
  font-size: 52rpx;
  line-height: 1;
  color: #333;
}

.nav-copy {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.nav-title {
  font-size: 34rpx;
  font-weight: 600;
  color: #111;
  line-height: 1;
}

.nav-subtitle {
  max-width: 420rpx;
  font-size: 22rpx;
  color: #8a8a8a;
  line-height: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.search-wrap {
  padding: 16rpx 32rpx 24rpx;
}

.search-box {
  height: 76rpx;
  border-radius: 999rpx;
  background: #f2f3f5;
  display: flex;
  align-items: center;
  padding: 0 28rpx;
  gap: 16rpx;
}

.search-icon {
  font-size: 32rpx;
  color: #9a9a9a;
  line-height: 1;
}

.search-input {
  flex: 1;
  font-size: 28rpx;
  color: #222;
  height: 100%;
}

.search-placeholder {
  color: #b4b4b4;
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
  color: #111;
  line-height: 1;
}

.clear-btn {
  padding: 8rpx 0 8rpx 16rpx;
}

.clear-text {
  font-size: 26rpx;
  color: #9a9a9a;
  line-height: 1;
}

.spot-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.spot-chip {
  width: calc((100% - 48rpx) / 4);
  min-height: 72rpx;
  border-radius: 14rpx;
  background: #f5f6f8;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  padding: 10rpx 8rpx;
}

.spot-chip-text {
  font-size: 26rpx;
  color: #222;
  line-height: 1.2;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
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
  background: #f5f6f8;
  display: flex;
  align-items: center;
  justify-content: center;
}

.letter-text {
  font-size: 28rpx;
  font-weight: 600;
  color: #222;
  line-height: 1;
}

.state-section {
  min-height: 240rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 32rpx;
  box-sizing: border-box;
}

.state-text {
  font-size: 28rpx;
  color: #999;
  text-align: center;
  line-height: 1.5;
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
  color: #5ac8fa;
  line-height: 1.2;
  writing-mode: vertical-rl;
  letter-spacing: 2rpx;
  margin-bottom: 6rpx;
}

.side-letter {
  font-size: 22rpx;
  color: #5ac8fa;
  line-height: 1.2;
  font-weight: 500;
}
</style>
