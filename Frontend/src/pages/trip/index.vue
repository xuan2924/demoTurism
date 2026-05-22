<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { createTrip, fetchMyTrips, type TripSummary } from '../../utils/trip-api'
import { ensureAuthenticated } from '../../utils/auth-api'
import { getAllSpots, type SpotItem } from '../../utils/spot-api'
import { getInternalSpots, type InternalSpotItem } from '../../utils/internal-spot'
import type { OverpassJson } from '../../utils/osm-render'

type FilterKey = 'all' | 'planned' | 'active' | 'completed'

interface TabItem {
  text: string
  icon: string
  iconActive: string
  active: boolean
  path: string
}

const trips = ref<TripSummary[]>([])
const allSpots = ref<SpotItem[]>([])
const internalSpots = ref<InternalSpotItem[]>([])
const selectedStops = ref<InternalSpotItem[]>([])
const loading = shallowRef(false)
const creating = shallowRef(false)
const filterKey = shallowRef<FilterKey>('all')
const selectedSpotName = shallowRef('')

const tabs: TabItem[] = [
  { text: '首页', icon: '/static/icons/home.svg', iconActive: '/static/icons/home-active.svg', active: false, path: '/pages/index/index' },
  { text: '导航', icon: '/static/icons/nav.svg', iconActive: '/static/icons/nav-active.svg', active: false, path: '/pages/navigation/outdoor' },
  { text: '我的行程', icon: '/static/icons/trip.svg', iconActive: '/static/icons/trip-active.svg', active: true, path: '/pages/trip/index' },
  { text: '发现', icon: '/static/icons/location.svg', iconActive: '/static/icons/location-active.svg', active: false, path: '/pages/diary/index' },
]

const filters: { key: FilterKey; label: string }[] = [
  { key: 'all', label: '全部' },
  { key: 'planned', label: '计划中' },
  { key: 'active', label: '进行中' },
  { key: 'completed', label: '已完成' },
]

const filteredTrips = computed(() => {
  if (filterKey.value === 'all') {
    return trips.value
  }
  return trips.value.filter((trip) => trip.status === filterKey.value)
})

const currentSpot = computed(() =>
  allSpots.value.find((spot) => spot.name === selectedSpotName.value) || null,
)

const selectedStopIds = computed(() => new Set(selectedStops.value.map((stop) => stop.id)))
const suggestedStops = computed(() => internalSpots.value.slice(0, 12))

function statusLabel(status: TripSummary['status']) {
  if (status === 'active') return '进行中'
  if (status === 'completed') return '已完成'
  return '计划中'
}

function sourceLabel(source: TripSummary['source']) {
  return source === 'navigation' ? '导航保存' : '手动创建'
}

function formatDistance(distance: number | null) {
  if (typeof distance !== 'number') return '未计算距离'
  if (distance >= 1000) return `${(distance / 1000).toFixed(1)} km`
  return `${distance} m`
}

function formatDuration(duration: number | null) {
  if (typeof duration !== 'number') return '未计算时间'
  if (duration < 60) return '<1 分钟'
  return `${Math.round(duration / 60)} 分钟`
}

function redirectToLogin() {
  uni.showToast({ title: '请先登录', icon: 'none' })
  setTimeout(() => {
    uni.reLaunch({ url: '/pages/login/index' })
  }, 180)
}

async function loadTrips() {
  try {
    loading.value = true
    await ensureAuthenticated()
    const [tripPage, spots] = await Promise.all([
      fetchMyTrips(1, 30),
      getAllSpots(),
    ])
    trips.value = tripPage.items
    allSpots.value = spots
  } catch (error) {
    if (error instanceof Error && error.message.includes('登录')) {
      redirectToLogin()
      return
    }
    uni.showToast({ title: error instanceof Error ? error.message : '行程加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function loadManualSpotContext() {
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
  selectedStops.value = []

  const osm = uni.getStorageSync('currentOsmData') as OverpassJson | undefined
  const cachedSpotName = uni.getStorageSync('currentOsmSpotName')
  if (!selectedSpotName.value || cachedSpotName !== selectedSpotName.value || !osm?.elements?.length) {
    internalSpots.value = []
    return
  }
  internalSpots.value = getInternalSpots(osm)
}

function toggleStop(stop: InternalSpotItem) {
  if (selectedStopIds.value.has(stop.id)) {
    selectedStops.value = selectedStops.value.filter((item) => item.id !== stop.id)
    return
  }
  selectedStops.value = [...selectedStops.value, stop]
}

async function handleCreateManualTrip() {
  if (creating.value) return
  if (!currentSpot.value) {
    uni.showToast({ title: '请先在导航页选择景区', icon: 'none' })
    return
  }
  if (!selectedStops.value.length) {
    uni.showToast({ title: '请至少选择 1 个参观点', icon: 'none' })
    return
  }

  creating.value = true
  try {
    const detail = await createTrip({
      title: `${selectedSpotName.value}自定义行程`,
      spotId: currentSpot.value.id,
      spotName: selectedSpotName.value,
      source: 'manual',
      stops: selectedStops.value.map((stop, index) => ({
        internalPointId: stop.id,
        internalPointName: stop.name,
        displayOrder: index + 1,
      })),
    })
    uni.showToast({ title: '行程已创建', icon: 'none' })
    selectedStops.value = []
    await loadTrips()
    uni.navigateTo({ url: `/pages/trip/detail?tripId=${detail.id}` })
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '创建失败', icon: 'none' })
  } finally {
    creating.value = false
  }
}

function goDetail(item: TripSummary) {
  uni.navigateTo({ url: `/pages/trip/detail?tripId=${item.id}` })
}

function switchTab(path: string) {
  if (path === '/pages/trip/index') return
  uni.switchTab({ url: path })
}

onShow(() => {
  loadManualSpotContext()
  void loadTrips()
})
</script>

<template>
  <view class="page">
    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="scroll-inner">
        <view class="top-row">
          <view class="page-title">
            <text class="title-text">我的行程</text>
            <text class="subtitle-text">保存参观点顺序，游完直接写日记</text>
          </view>
          <view class="avatar" @click="uni.navigateTo({ url: '/pages/profile/index' })"></view>
        </view>

        <view class="quick-card">
          <view class="quick-head">
            <view>
              <text class="quick-title">手动创建行程</text>
              <text class="quick-desc">{{ selectedSpotName || '先在导航页选择一个景区/校园' }}</text>
            </view>
            <view class="quick-action" @click="handleCreateManualTrip">
              <text class="quick-action-text">{{ creating ? '创建中' : '创建' }}</text>
            </view>
          </view>

          <view v-if="suggestedStops.length" class="stop-picker">
            <view
              v-for="stop in suggestedStops"
              :key="stop.id"
              class="stop-chip"
              :class="{ 'stop-chip-active': selectedStopIds.has(stop.id) }"
              @click="toggleStop(stop)"
            >
              <text class="stop-chip-text">{{ stop.name }}</text>
            </view>
          </view>
          <view v-else class="empty-inline">
            <text class="empty-inline-text">当前没有可用的内部点位缓存，先去导航页加载地图</text>
          </view>
        </view>

        <view class="filter-row">
          <view
            v-for="item in filters"
            :key="item.key"
            class="filter-chip"
            :class="{ 'filter-chip-active': filterKey === item.key }"
            @click="filterKey = item.key"
          >
            <text class="filter-text" :class="{ 'filter-text-active': filterKey === item.key }">{{ item.label }}</text>
          </view>
        </view>

        <view class="trip-list">
          <view v-if="loading" class="empty-card">
            <text class="empty-title">行程加载中</text>
          </view>

          <view v-else-if="!filteredTrips.length" class="empty-card">
            <text class="empty-title">还没有行程</text>
            <text class="empty-desc">从导航页保存路线，或在上方选择参观点创建</text>
          </view>

          <view class="trip-card" v-for="item in filteredTrips" :key="item.id" @click="goDetail(item)">
            <view class="card-main">
              <view class="card-head">
                <text class="trip-title">{{ item.title }}</text>
                <text class="status-pill">{{ statusLabel(item.status) }}</text>
              </view>
              <text class="trip-spot">{{ item.spotName }} · {{ sourceLabel(item.source) }}</text>
              <view class="metric-row">
                <text class="metric-text">{{ item.checkedInCount }}/{{ item.stopCount }} 已打卡</text>
                <text class="metric-text">{{ formatDistance(item.totalDistance) }}</text>
                <text class="metric-text">{{ formatDuration(item.totalDuration) }}</text>
              </view>
            </view>
            <text class="detail-arrow">›</text>
          </view>
        </view>

        <view class="bottom-space"></view>
      </view>
    </scroll-view>

    <view class="tabbar">
      <view class="tabbar-bg"></view>
      <view class="tab-item" :class="{ active: tab.active }" v-for="tab in tabs" :key="tab.text" @click="switchTab(tab.path)">
        <image class="tab-icon" :src="tab.active ? tab.iconActive : tab.icon" mode="aspectFit" />
        <text class="tab-text" :class="{ active: tab.active }">{{ tab.text }}</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  background: #e7edf1;
}

.content-scroll {
  height: 100%;
}

.scroll-inner {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.top-row {
  margin: calc(var(--status-bar-height) + 40rpx) 45rpx 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-title {
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}

.title-text {
  font-size: 48rpx;
  font-weight: 700;
  color: #253447;
}

.subtitle-text {
  font-size: 25rpx;
  color: #7f8d9e;
}

.avatar {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  border: 3rpx solid #a7d6ff;
  box-sizing: border-box;
  background: radial-gradient(circle at 35% 30%, #d9f4ff 0%, #89d7ff 68%, #5ab7f5 100%);
}

.quick-card,
.empty-card,
.trip-card {
  border-radius: 16rpx;
  background: #ffffff;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
}

.quick-card {
  margin: 34rpx 45rpx 0;
  padding: 28rpx;
}

.quick-head,
.card-head,
.metric-row,
.filter-row {
  display: flex;
  align-items: center;
}

.quick-head {
  justify-content: space-between;
  gap: 20rpx;
}

.quick-title {
  display: block;
  font-size: 32rpx;
  font-weight: 700;
  color: #253447;
}

.quick-desc {
  display: block;
  margin-top: 8rpx;
  font-size: 24rpx;
  color: #7b8797;
}

.quick-action {
  width: 112rpx;
  height: 64rpx;
  border-radius: 16rpx;
  background: #007aff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.quick-action-text {
  font-size: 24rpx;
  font-weight: 700;
  color: #ffffff;
}

.stop-picker {
  margin-top: 24rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}

.stop-chip,
.filter-chip {
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stop-chip {
  max-width: 100%;
  min-height: 58rpx;
  padding: 0 20rpx;
  background: #eef4fa;
}

.stop-chip-active {
  background: #d9edff;
}

.stop-chip-text {
  font-size: 23rpx;
  color: #365979;
}

.empty-inline {
  margin-top: 24rpx;
  padding: 24rpx;
  border-radius: 12rpx;
  background: #f3f6f9;
}

.empty-inline-text,
.empty-desc {
  font-size: 24rpx;
  color: #7b8797;
}

.filter-row {
  margin: 30rpx 45rpx 0;
  gap: 14rpx;
}

.filter-chip {
  height: 62rpx;
  padding: 0 24rpx;
  background: rgba(255, 255, 255, 0.72);
}

.filter-chip-active {
  background: #007aff;
}

.filter-text {
  font-size: 24rpx;
  color: #6f7f90;
}

.filter-text-active {
  color: #ffffff;
}

.trip-list {
  margin: 26rpx 45rpx 0;
  display: flex;
  flex-direction: column;
  gap: 22rpx;
}

.empty-card {
  padding: 52rpx 28rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12rpx;
}

.empty-title {
  font-size: 30rpx;
  font-weight: 700;
  color: #2e4155;
}

.trip-card {
  min-height: 180rpx;
  padding: 28rpx;
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.card-main {
  flex: 1;
  min-width: 0;
}

.card-head {
  justify-content: space-between;
  gap: 16rpx;
}

.trip-title {
  flex: 1;
  min-width: 0;
  font-size: 32rpx;
  font-weight: 700;
  color: #253447;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status-pill {
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  background: #e5f3ff;
  font-size: 22rpx;
  color: #007aff;
  flex-shrink: 0;
}

.trip-spot {
  display: block;
  margin-top: 14rpx;
  font-size: 24rpx;
  color: #6f7f90;
}

.metric-row {
  margin-top: 18rpx;
  gap: 14rpx;
  flex-wrap: wrap;
}

.metric-text {
  font-size: 22rpx;
  color: #3d6388;
}

.detail-arrow {
  font-size: 52rpx;
  color: #9eb0c2;
}

.bottom-space {
  height: calc(170rpx + env(safe-area-inset-bottom));
}

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  display: flex;
  align-items: center;
  justify-content: space-around;
  z-index: 100;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  box-shadow: 0 8rpx 32rpx rgba(0, 122, 255, 0.12);
}

.tab-item {
  position: relative;
  z-index: 1;
  flex: 1;
  height: 100rpx;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  gap: 4rpx;
}

.tab-item.active::before {
  content: '';
  position: absolute;
  left: 8rpx;
  right: 8rpx;
  top: 6rpx;
  bottom: 6rpx;
  border-radius: 999rpx;
  background: #e5f3ff;
}

.tab-icon {
  position: relative;
  z-index: 1;
  width: 44rpx;
  height: 44rpx;
}

.tab-text {
  position: relative;
  z-index: 1;
  font-size: 20rpx;
  line-height: 1;
  font-weight: 500;
  color: #8a8a8a;
  white-space: nowrap;
}

.tab-text.active {
  color: #007aff;
}
</style>
