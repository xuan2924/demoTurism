<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <image class="message-icon" src="/static/icons/chat-bubble.svg" mode="aspectFit" />

        <view class="switch-row">
          <text class="switch-text muted" @click="switchTab('nearby')">附近</text>
          <text class="switch-text muted" @click="switchTab('diary')">日记</text>
          <view class="switch-tab active">
            <text class="switch-text active">美食</text>
            <view class="switch-line"></view>
          </view>
        </view>

        <view class="avatar" @click="goProfile">
          <AppAvatarBadge text="旅" :size="75" :font-size="34" :core-inset="6" />
        </view>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="spot-strip">
        <view class="spot-texts">
          <text class="spot-label">当前景点</text>
          <text class="spot-name">{{ selectedSpotName }}</text>
        </view>
        <view class="spot-action" @click="goSelectSpot">
          <text class="spot-action-text">切换</text>
        </view>
      </view>

      <view class="search-row">
        <input
          class="search-input"
          v-model="keyword"
          confirm-type="search"
          placeholder="菜名 / 菜系 / 饭店 / 窗口"
          placeholder-class="search-placeholder"
          @confirm="refreshFoods"
        />
        <view class="search-btn" @click="refreshFoods">
          <text class="search-btn-text">搜索</text>
        </view>
      </view>

      <scroll-view scroll-x class="filter-scroll" enhanced show-scrollbar="false">
        <view class="filter-row">
          <view
            class="filter-chip"
            :class="{ active: currentCuisine === 'all' }"
            @click="switchCuisine('all')"
          >
            <text class="filter-text">全部</text>
          </view>
          <view
            class="filter-chip"
            v-for="cuisine in cuisines"
            :key="cuisine"
            :class="{ active: currentCuisine === cuisine }"
            @click="switchCuisine(cuisine)"
          >
            <text class="filter-text">{{ cuisine }}</text>
          </view>
        </view>
      </scroll-view>

      <view class="sort-row">
        <view
          v-for="option in sortOptions"
          :key="option.value"
          class="sort-item"
          :class="{ active: sortBy === option.value }"
          @click="switchSort(option.value)"
        >
          <text class="sort-text">{{ option.label }}</text>
        </view>
      </view>

      <view class="summary-row">
        <view class="summary-copy">
          <text class="summary-title">{{ topKMode === 'top10' ? 'Top 10 推荐' : '全部推荐' }}</text>
          <text class="summary-sub">{{ resultCount }} 项</text>
        </view>
        <view class="summary-switch">
          <view
            class="summary-switch-btn"
            :class="{ active: topKMode === 'top10' }"
            @click="switchTopKMode('top10')"
          >
            <text class="summary-switch-text" :class="{ active: topKMode === 'top10' }">Top 10</text>
          </view>
          <view
            class="summary-switch-btn"
            :class="{ active: topKMode === 'all' }"
            @click="switchTopKMode('all')"
          >
            <text class="summary-switch-text" :class="{ active: topKMode === 'all' }">全部</text>
          </view>
        </view>
      </view>

      <view v-if="isLoading" class="state-box">
        <text class="state-text">加载中...</text>
      </view>
      <view v-else-if="errorMessage" class="state-box">
        <text class="state-text">{{ errorMessage }}</text>
        <view class="retry-btn" @click="refreshFoods">
          <text class="retry-text">重试</text>
        </view>
      </view>
      <view v-else-if="foods.length === 0" class="state-box">
        <text class="state-text">暂无匹配美食</text>
      </view>

      <view v-else class="food-list">
        <view class="food-card" v-for="item in foods" :key="item.id" @click="showFoodDetail(item)">
          <view class="food-cover" :class="{ 'food-cover-fallback': !item.imageUrl }">
            <image v-if="item.imageUrl" class="food-cover-image" :src="item.imageUrl" mode="aspectFill" />
            <view class="food-cover-mask"></view>
            <text class="cover-cuisine">{{ item.cuisine }}</text>
            <text class="cover-score">{{ item.rating.toFixed(1) }}</text>
          </view>
          <view class="food-info">
            <view class="food-title-row">
              <text class="food-name">{{ item.name }}</text>
              <text v-if="item.signature" class="signature">招牌</text>
            </view>
            <text class="food-desc">{{ item.description }}</text>
            <view class="food-meta-row">
              <text class="food-meta">评分 {{ item.rating.toFixed(1) }}</text>
              <text class="food-meta">热度 {{ item.popularity }}</text>
              <text class="food-meta">{{ item.distanceMeters }}m</text>
            </view>
            <view class="food-place-row">
              <text class="food-place">{{ item.restaurant }} · {{ item.window || item.location }}</text>
              <text class="food-price">¥{{ item.avgPrice }}</text>
            </view>
          </view>
        </view>
      </view>

      <view class="content-bottom-space"></view>
    </scroll-view>

    <AppBottomTabBar
      active-key="discovery"
      :items="tabs.map(tab => ({ key: tab.key, label: tab.text, icon: tab.icon, activeIcon: tab.iconActive }))"
      @select="handleTabSelect"
    />
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import AppAvatarBadge from '../../components/common/AppAvatarBadge.vue'
import AppBottomTabBar from '../../components/common/AppBottomTabBar.vue'
import {
  fetchFoodCuisines,
  fetchFoodRecommendations,
  searchFoodRecommendations,
  type FoodRecommendationItem,
  type FoodSortBy,
} from '../../utils/food-api'

type TopKMode = 'top10' | 'all'

interface TabItem {
  key: string
  text: string
  icon: string
  iconActive: string
  active: boolean
  url: string
  tabBar: boolean
}

const DEFAULT_SPOT_NAME = '北京邮电大学'
const TOP_K_TOP10 = 10
const TOP_K_ALL = 50

const selectedSpotName = ref(DEFAULT_SPOT_NAME)
const keyword = ref('')
const currentCuisine = ref('all')
const sortBy = ref<FoodSortBy>('popularity')
const topKMode = ref<TopKMode>('top10')
const foods = ref<FoodRecommendationItem[]>([])
const cuisines = ref<string[]>([])
const isLoading = ref(false)
const errorMessage = ref('')

const tabs: TabItem[] = [
  { key: 'home', text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false, url: '/pages/index/index', tabBar: true },
  { key: 'nav', text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false, url: '/pages/navigation/outdoor', tabBar: true },
  { key: 'trip', text: '我的行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: false, url: '/pages/trip/index', tabBar: true },
  { key: 'discovery', text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: true, url: '/pages/diary/index', tabBar: true },
]

const sortOptions: { label: string; value: FoodSortBy }[] = [
  { label: '热度', value: 'popularity' },
  { label: '评分', value: 'rating' },
  { label: '距离', value: 'distance' },
]

const resultCount = computed(() => foods.value.length)
const currentTopK = computed(() => (topKMode.value === 'top10' ? TOP_K_TOP10 : TOP_K_ALL))

function syncSelectedSpot() {
  const storedSpot = uni.getStorageSync('selectedSpot')
  selectedSpotName.value = typeof storedSpot === 'string' && storedSpot.trim()
    ? storedSpot.trim()
    : DEFAULT_SPOT_NAME
}

async function loadCuisines() {
  try {
    const data = await fetchFoodCuisines(selectedSpotName.value)
    cuisines.value = data.items || []
    if (currentCuisine.value !== 'all' && !cuisines.value.includes(currentCuisine.value)) {
      currentCuisine.value = 'all'
    }
  } catch {
    cuisines.value = []
  }
}

async function refreshFoods() {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const query = {
      spotName: selectedSpotName.value,
      cuisine: currentCuisine.value,
      sortBy: sortBy.value,
      topK: currentTopK.value,
    }
    const trimmedKeyword = keyword.value.trim()
    const data = trimmedKeyword
      ? await searchFoodRecommendations(trimmedKeyword, query)
      : await fetchFoodRecommendations(query)
    foods.value = data.items || []
  } catch (error) {
    foods.value = []
    errorMessage.value = error instanceof Error ? error.message : '美食数据加载失败'
  } finally {
    isLoading.value = false
  }
}

async function reloadPageData() {
  syncSelectedSpot()
  await loadCuisines()
  await refreshFoods()
}

function switchCuisine(cuisine: string) {
  if (currentCuisine.value === cuisine) return
  currentCuisine.value = cuisine
  refreshFoods()
}

function switchSort(nextSort: FoodSortBy) {
  if (sortBy.value === nextSort) return
  sortBy.value = nextSort
  refreshFoods()
}

function switchTopKMode(mode: TopKMode) {
  if (topKMode.value === mode) return
  topKMode.value = mode
  refreshFoods()
}

function switchTab(tab: 'nearby' | 'diary' | 'food') {
  if (tab === 'nearby') {
    uni.navigateTo({ url: '/pages/discovery/nearby' })
  } else if (tab === 'diary') {
    uni.switchTab({ url: '/pages/diary/index' })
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
  if (!target) {
    return
  }
  goTab(target)
}

function goSelectSpot() {
  uni.navigateTo({ url: '/pages/spot/select' })
}

function goProfile() {
  uni.navigateTo({ url: '/pages/profile/index' })
}

function showFoodDetail(item: FoodRecommendationItem) {
  uni.showModal({
    title: item.name,
    content: `${item.restaurant} · ${item.window || item.location}\n${item.description}`,
    showCancel: false,
    confirmText: '知道了',
  })
}

onShow(() => {
  reloadPageData()
})
</script>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background: #E7EDF1;
}

.header-main {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: rgba(255, 255, 255, 0.95);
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
  background: #fff;
}

.message-icon {
  position: absolute;
  left: 45rpx;
  top: 50%;
  transform: translateY(-50%);
  width: 50rpx;
  height: 50rpx;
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

.switch-text {
  font-size: 30rpx;
  line-height: 42rpx;
  white-space: nowrap;
}

.switch-text.muted {
  color: #8A8A8A;
  font-weight: 400;
}

.switch-text.active {
  color: #000;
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
  background: #007AFF;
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

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  padding-top: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
}

.spot-strip {
  margin: 24rpx 28rpx 0;
  padding: 22rpx 24rpx;
  border-radius: 16rpx;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 8rpx 22rpx rgba(39, 87, 118, 0.08);
}

.spot-texts {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.spot-label {
  font-size: 22rpx;
  color: #8A8A8A;
}

.spot-name {
  font-size: 32rpx;
  font-weight: 700;
  color: #1E2A32;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.spot-action {
  flex-shrink: 0;
  padding: 12rpx 24rpx;
  border-radius: 999rpx;
  background: #E5F3FF;
}

.spot-action-text {
  font-size: 24rpx;
  color: #007AFF;
  font-weight: 600;
}

.search-row {
  margin: 20rpx 28rpx 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.search-input {
  flex: 1;
  height: 76rpx;
  padding: 0 24rpx;
  border-radius: 16rpx;
  background: #fff;
  color: #1E2A32;
  font-size: 26rpx;
  box-sizing: border-box;
}

.search-placeholder {
  color: #A2AAB2;
}

.search-btn {
  width: 116rpx;
  height: 76rpx;
  border-radius: 16rpx;
  background: #007AFF;
  display: flex;
  align-items: center;
  justify-content: center;
}

.search-btn-text {
  font-size: 26rpx;
  color: #fff;
  font-weight: 600;
}

.filter-scroll {
  margin-top: 20rpx;
}

.filter-row {
  display: flex;
  gap: 16rpx;
  padding: 0 28rpx;
}

.filter-chip {
  flex-shrink: 0;
  padding: 14rpx 24rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.86);
  border: 1rpx solid rgba(95, 132, 154, 0.12);
}

.filter-chip.active {
  background: #1E2A32;
  border-color: #1E2A32;
}

.filter-text {
  font-size: 24rpx;
  color: #5A6872;
  white-space: nowrap;
}

.filter-chip.active .filter-text {
  color: #fff;
  font-weight: 600;
}

.sort-row {
  margin: 18rpx 28rpx 0;
  padding: 6rpx;
  border-radius: 16rpx;
  background: rgba(255, 255, 255, 0.76);
  display: flex;
  gap: 6rpx;
}

.sort-item {
  flex: 1;
  height: 58rpx;
  border-radius: 12rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.sort-item.active {
  background: #fff;
  box-shadow: 0 6rpx 16rpx rgba(30, 42, 50, 0.08);
}

.sort-text {
  font-size: 24rpx;
  color: #6C7882;
}

.sort-item.active .sort-text {
  color: #007AFF;
  font-weight: 700;
}

.summary-row {
  margin: 24rpx 28rpx 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.summary-copy {
  min-width: 0;
  display: flex;
  align-items: baseline;
  gap: 12rpx;
}

.summary-switch {
  flex-shrink: 0;
  display: inline-flex;
  align-items: center;
  gap: 8rpx;
  padding: 6rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.76);
  box-shadow: 0 6rpx 18rpx rgba(39, 87, 118, 0.06);
}

.summary-switch-btn {
  min-width: 88rpx;
  height: 48rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.summary-switch-btn.active {
  background: #007AFF;
  box-shadow: 0 8rpx 18rpx rgba(0, 122, 255, 0.18);
}

.summary-switch-text {
  font-size: 22rpx;
  color: #66737D;
}

.summary-switch-text.active {
  color: #FFFFFF;
}

.summary-title {
  font-size: 30rpx;
  font-weight: 700;
  color: #1E2A32;
}

.summary-sub {
  font-size: 23rpx;
  color: #7B8790;
}

.state-box {
  margin: 28rpx;
  min-height: 260rpx;
  border-radius: 18rpx;
  background: rgba(255, 255, 255, 0.86);
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  align-items: center;
  justify-content: center;
}

.state-text {
  font-size: 26rpx;
  color: #66737D;
}

.retry-btn {
  padding: 12rpx 28rpx;
  border-radius: 999rpx;
  background: #007AFF;
}

.retry-text {
  font-size: 24rpx;
  color: #fff;
}

.food-list {
  padding: 18rpx 28rpx 0;
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.food-card {
  padding: 18rpx;
  border-radius: 18rpx;
  background: #fff;
  box-shadow: 0 8rpx 24rpx rgba(39, 87, 118, 0.08);
  display: flex;
  gap: 18rpx;
}

.food-cover {
  width: 148rpx;
  height: 148rpx;
  position: relative;
  flex-shrink: 0;
  border-radius: 16rpx;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 16rpx;
  box-sizing: border-box;
  overflow: hidden;
}

.food-cover-fallback {
  background: linear-gradient(145deg, #FFE2AF 0%, #96D8C8 100%);
}

.food-cover-image {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
}

.food-cover-mask {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(11, 22, 32, 0.16) 0%, rgba(11, 22, 32, 0.1) 42%, rgba(11, 22, 32, 0.42) 100%);
}

.cover-cuisine {
  position: relative;
  z-index: 1;
  font-size: 22rpx;
  color: #FFFFFF;
  font-weight: 700;
  text-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.28);
}

.cover-score {
  position: relative;
  z-index: 1;
  font-size: 34rpx;
  color: #FFFFFF;
  font-weight: 800;
  text-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.28);
}

.food-info {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
}

.food-title-row {
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.food-name {
  min-width: 0;
  font-size: 30rpx;
  font-weight: 700;
  color: #1E2A32;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.signature {
  flex-shrink: 0;
  padding: 4rpx 10rpx;
  border-radius: 8rpx;
  background: #FFF1D6;
  color: #A86600;
  font-size: 20rpx;
}

.food-desc {
  margin-top: 8rpx;
  font-size: 23rpx;
  line-height: 32rpx;
  color: #6A767F;
  display: -webkit-box;
  overflow: hidden;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.food-meta-row {
  margin-top: 10rpx;
  display: flex;
  gap: 10rpx;
  flex-wrap: wrap;
}

.food-meta {
  font-size: 21rpx;
  color: #007AFF;
}

.food-place-row {
  margin-top: auto;
  padding-top: 10rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
}

.food-place {
  min-width: 0;
  flex: 1;
  font-size: 22rpx;
  color: #909AA2;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.food-price {
  flex-shrink: 0;
  font-size: 26rpx;
  color: #1E2A32;
  font-weight: 800;
}

.content-bottom-space { height: calc(180rpx + env(safe-area-inset-bottom)); }

</style>
