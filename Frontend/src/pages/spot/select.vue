<template>
  <view class="page">
    <view class="nav-bar">
      <text class="nav-title">选择景点</text>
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
          placeholder="搜索景点"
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
            <text class="clear-icon">🗑</text>
            <text class="clear-text">清除</text>
          </view>
        </view>
        <view class="spot-grid">
          <view
            v-for="item in filteredHistory"
            :key="'h-' + item"
            class="spot-chip"
            @click="pickSpot(item)"
          >
            <text class="spot-chip-text">{{ item }}</text>
          </view>
        </view>
      </view>

      <view v-if="showRecommendedSection" id="section-recommend" class="section">
        <view class="section-head">
          <text class="section-title recommend-title">推荐景点</text>
        </view>
        <view class="spot-grid">
          <view
            v-for="item in filteredRecommended"
            :key="'r-' + item"
            class="spot-chip"
            @click="pickSpot(item)"
          >
            <text class="spot-chip-text">{{ item }}</text>
          </view>
        </view>
      </view>

      <view id="section-hot" class="section">
        <view class="section-head">
          <text class="section-title hot-title">热门景点</text>
        </view>
        <view class="spot-grid">
          <view
            v-for="item in filteredHot"
            :key="'p-' + item"
            class="spot-chip"
            @click="pickSpot(item)"
          >
            <text class="spot-chip-text">{{ item }}</text>
          </view>
        </view>
      </view>

      <view class="section">
        <view class="section-head">
          <text class="section-title">字母索引</text>
        </view>
        <view class="letter-grid">
          <view
            v-for="ch in availableLetters"
            :key="ch"
            class="letter-chip"
            @click="pickLetter(ch)"
          >
            <text class="letter-text">{{ ch }}</text>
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
              :key="spot.name"
              class="spot-chip"
              @click="pickSpot(spot.name)"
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
            :key="spot.name"
            class="spot-chip"
            @click="pickSpot(spot.name)"
          >
            <text class="spot-chip-text">{{ spot.name }}</text>
          </view>
        </view>
      </view>

      <view v-if="keyword && !filteredAllSpots.length" class="section">
        <view class="empty-result">
          <text class="empty-text">未找到匹配的景点</text>
        </view>
      </view>

      <view v-if="loading" class="loading-section">
        <text class="loading-text">加载中...</text>
      </view>
    </scroll-view>

    <view v-if="availableLetters.length" class="side-index">
      <text v-if="history.length" class="side-tag" @click="pickLetter('history')">历史</text>
      <text v-if="hasRecommendedSection" class="side-tag" @click="pickLetter('recommend')">推荐</text>
      <text class="side-tag" @click="pickLetter('hot')">热门</text>
      <text
        v-for="ch in availableLetters"
        :key="'s-' + ch"
        class="side-letter"
        @click="pickLetter(ch)"
      >{{ ch }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, shallowRef } from 'vue'
import { getAuthSession } from '../../utils/auth-api'
import {
  clearSpotHistory,
  getAllSpots,
  getHotSpots,
  getNearestSpot,
  getRecommendedSpots,
  getSpotHistory,
  saveSpotToHistory,
  type SpotItem,
} from '../../utils/spot-api'

const keyword = shallowRef('')
const loading = shallowRef(true)
const scrollIntoViewId = shallowRef('')
const isLoggedIn = shallowRef(false)
const EXTERNAL_SPOT_SECTION_LIMIT = 9

const history = ref<string[]>([])
const recommendedSpots = ref<string[]>([])
const hotSpots = ref<string[]>([])
const allSpots = ref<SpotItem[]>([])

function filterSpotNames(names: string[]) {
  return keyword.value ? names.filter((name) => name.includes(keyword.value)) : names
}

const filteredHistory = computed(() => filterSpotNames(history.value))
const filteredRecommended = computed(() => filterSpotNames(recommendedSpots.value))
const filteredHot = computed(() => filterSpotNames(hotSpots.value))
const hasRecommendedSection = computed(() => isLoggedIn.value && recommendedSpots.value.length > 0)
const showRecommendedSection = computed(() => isLoggedIn.value && filteredRecommended.value.length > 0)

const spotsByInitial = computed(() => {
  const groups: Record<string, SpotItem[]> = {}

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

const filteredAllSpots = computed(() => {
  if (!keyword.value) return allSpots.value

  const normalizedKeyword = keyword.value.toLowerCase()
  return allSpots.value.filter((spot) => spot.name.toLowerCase().includes(normalizedKeyword))
})

async function loadData() {
  try {
    loading.value = true
    isLoggedIn.value = Boolean(getAuthSession()?.token)

    const recommendPromise = isLoggedIn.value
      ? getRecommendedSpots(EXTERNAL_SPOT_SECTION_LIMIT).catch((error) => {
          console.error('加载推荐景点失败:', error)
          return []
        })
      : Promise.resolve([])

    const [historyData, recommendData, hotData, allData] = await Promise.all([
      Promise.resolve(getSpotHistory()),
      recommendPromise,
      getHotSpots(EXTERNAL_SPOT_SECTION_LIMIT),
      getAllSpots(),
    ])

    history.value = historyData
    recommendedSpots.value = recommendData
    hotSpots.value = hotData
    allSpots.value = allData
  } catch (error) {
    console.error('加载景点数据失败:', error)
    uni.showToast({
      title: error instanceof Error ? error.message : '加载景点数据失败',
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
  clearSpotHistory()
  history.value = []
}

function pickSpot(name: string) {
  saveSpotToHistory(name)
  uni.setStorageSync('selectedSpot', name)
  uni.setStorageSync('pendingSelectedSpot', name)
  uni.$emit('spotChanged', name)
  uni.navigateBack()
}

function pickLetter(ch: string) {
  if (keyword.value) return
  if (!availableLetters.value.includes(ch) && ch !== 'history' && ch !== 'recommend' && ch !== 'hot') return

  scrollIntoViewId.value = ''
  setTimeout(() => {
    scrollIntoViewId.value = `section-${ch}`
  }, 50)
}

function useMyLocation() {
  uni.showLoading({ title: '定位中' })
  uni.getLocation({
    type: 'wgs84',
    success: async (res) => {
      try {
        const spotName = await getNearestSpot(res.latitude, res.longitude)
        uni.hideLoading()
        if (spotName) {
          pickSpot(spotName)
        }
      } catch (err) {
        uni.hideLoading()
        uni.showToast({ title: err instanceof Error ? err.message : '您当前不在支持的景区中', icon: 'none' })
      }
    },
    fail: () => {
      uni.hideLoading()
      uni.showToast({ title: '定位失败，请检查权限', icon: 'none' })
    },
  })
}

onMounted(() => {
  loadData()
})
</script>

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

.hot-title {
  color: var(--app-text);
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

