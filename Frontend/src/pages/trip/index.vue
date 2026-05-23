<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import { createTrip, fetchMyTrips, type TripSummary } from '../../utils/trip-api'
import { ensureAuthenticated } from '../../utils/auth-api'
import { getAllSpots, type SpotItem } from '../../utils/spot-api'
import { getInternalSpots, type InternalSpotItem } from '../../utils/internal-spot'
import { requestSpotOsm } from '../../utils/osm-api'
import type { OverpassJson } from '../../utils/osm-render'

type FilterKey = 'all' | 'planned' | 'active' | 'completed'

interface TabItem {
  text: string
  icon: string
  iconActive: string
  active: boolean
  path: string
}

interface DraftTripSegment {
  spotId: number
  spotName: string
  displayOrder: number
  stops: InternalSpotItem[]
}

const trips = ref<TripSummary[]>([])
const allSpots = ref<SpotItem[]>([])
const internalSpots = ref<InternalSpotItem[]>([])
const selectedStops = ref<InternalSpotItem[]>([])
const draftSegments = ref<DraftTripSegment[]>([])
const loading = shallowRef(false)
const creating = shallowRef(false)
const loadingInternal = shallowRef(false)
const filterKey = shallowRef<FilterKey>('all')
const selectedSpotName = shallowRef('')
const spotKeyword = shallowRef('')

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
const plannerSpotOptions = computed(() => {
  const keyword = spotKeyword.value.trim().toLowerCase()
  if (!keyword) {
    return allSpots.value.slice(0, 8)
  }
  return allSpots.value
    .filter((spot) => spot.name.toLowerCase().includes(keyword) || spot.initial.toLowerCase().includes(keyword))
    .slice(0, 24)
})
const currentDraftSpot = computed(() => currentSpot.value)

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

async function selectDraftSpot(spot: SpotItem) {
  if (loadingInternal.value) return
  selectedSpotName.value = spot.name
  spotKeyword.value = spot.name
  selectedStops.value = []
  loadingInternal.value = true
  try {
    const osm = await requestSpotOsm(spot.name)
    internalSpots.value = getInternalSpots(osm)
    uni.setStorageSync('selectedSpot', spot.name)
    uni.setStorageSync('currentOsmData', osm)
    uni.setStorageSync('currentOsmSpotName', spot.name)
  } catch (error) {
    internalSpots.value = []
    uni.showToast({ title: error instanceof Error ? error.message : '景点点位加载失败', icon: 'none' })
  } finally {
    loadingInternal.value = false
  }
}

function toggleStop(stop: InternalSpotItem) {
  if (selectedStopIds.value.has(stop.id)) {
    selectedStops.value = selectedStops.value.filter((item) => item.id !== stop.id)
    return
  }
  selectedStops.value = [...selectedStops.value, stop]
}

function addDraftSegment() {
  if (!currentDraftSpot.value) {
    uni.showToast({ title: '请先选择大景点', icon: 'none' })
    return
  }
  if (!selectedStops.value.length && internalSpots.value.length) {
    uni.showToast({ title: '请至少选择 1 个内部点位', icon: 'none' })
    return
  }

  const nextSegment: DraftTripSegment = {
    spotId: currentDraftSpot.value.id,
    spotName: currentDraftSpot.value.name,
    displayOrder: draftSegments.value.length + 1,
    stops: [...selectedStops.value],
  }
  draftSegments.value = [...draftSegments.value, nextSegment].map((segment, index) => ({
    ...segment,
    displayOrder: index + 1,
  }))
  selectedStops.value = []
}

function removeDraftSegment(index: number) {
  draftSegments.value = draftSegments.value
    .filter((_, currentIndex) => currentIndex !== index)
    .map((segment, nextIndex) => ({ ...segment, displayOrder: nextIndex + 1 }))
}

async function handleCreateManualTrip() {
  if (creating.value) return
  if (!draftSegments.value.length) {
    uni.showToast({ title: '请先添加至少 1 个大景点段', icon: 'none' })
    return
  }

  creating.value = true
  try {
    const titleSpots = draftSegments.value.map((segment) => segment.spotName).slice(0, 3)
    const detail = await createTrip({
      title: `${titleSpots.join('-')}行程`,
      spotId: draftSegments.value[0].spotId,
      spotName: draftSegments.value[0].spotName,
      source: 'manual',
      segments: draftSegments.value.map((segment, segmentIndex) => ({
        spotId: segment.spotId,
        spotName: segment.spotName,
        displayOrder: segmentIndex + 1,
        stops: segment.stops.map((stop, stopIndex) => ({
          internalPointId: stop.id,
          internalPointName: stop.name,
          displayOrder: stopIndex + 1,
        })),
      })),
    })
    uni.showToast({ title: '行程已创建', icon: 'none' })
    selectedStops.value = []
    draftSegments.value = []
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
              <text class="quick-title">多景点行程规划</text>
              <text class="quick-desc">{{ draftSegments.length ? `已添加 ${draftSegments.length} 个大景点` : '选择大景点，再添加该景点内部路线' }}</text>
            </view>
            <view class="quick-action" @click="handleCreateManualTrip">
              <text class="quick-action-text">{{ creating ? '创建中' : '创建' }}</text>
            </view>
          </view>

          <view class="spot-search-box">
            <text class="spot-search-icon">⌕</text>
            <input
              v-model="spotKeyword"
              class="spot-search-input"
              placeholder="搜索并添加大景点"
              placeholder-class="spot-search-placeholder"
              confirm-type="search"
            />
          </view>

          <view v-if="plannerSpotOptions.length" class="spot-picker">
            <view
              v-for="spot in plannerSpotOptions"
              :key="spot.id"
              class="spot-chip"
              :class="{ 'spot-chip-active': selectedSpotName === spot.name }"
              @click="selectDraftSpot(spot)"
            >
              <text class="spot-chip-text">{{ spot.name }}</text>
            </view>
          </view>
          <view v-else class="empty-inline">
            <text class="empty-inline-text">未找到匹配的大景点</text>
          </view>

          <view class="segment-editor">
            <view class="segment-editor-head">
              <text class="segment-editor-title">{{ selectedSpotName || '未选择大景点' }}</text>
              <view class="segment-add-btn" @click="addDraftSegment">
                <text class="segment-add-text">添加本段</text>
              </view>
            </view>

            <view v-if="loadingInternal" class="empty-inline">
              <text class="empty-inline-text">内部点位加载中</text>
            </view>
            <view v-else-if="suggestedStops.length" class="stop-picker">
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
              <text class="empty-inline-text">{{ selectedSpotName ? '该景点暂无内部点位，可直接添加本段' : '选择大景点后加载可用内部点位' }}</text>
            </view>
          </view>

          <view v-if="draftSegments.length" class="draft-segment-list">
            <view
              v-for="(segment, index) in draftSegments"
              :key="`${segment.spotId}-${segment.displayOrder}`"
              class="draft-segment-item"
            >
              <view class="draft-segment-copy">
                <text class="draft-segment-name">{{ index + 1 }}. {{ segment.spotName }}</text>
                <text class="draft-segment-stops">{{ segment.stops.map((stop) => stop.name).join(' → ') }}</text>
              </view>
              <text class="draft-segment-remove" @click="removeDraftSegment(index)">移除</text>
            </view>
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

.spot-search-box {
  margin-top: 24rpx;
  height: 72rpx;
  padding: 0 22rpx;
  border-radius: 18rpx;
  background: #f3f7fb;
  border: 1rpx solid #dfe9f4;
  display: flex;
  align-items: center;
  gap: 14rpx;
  box-sizing: border-box;
}

.spot-search-icon {
  font-size: 28rpx;
  color: #8aa0b7;
  line-height: 1;
}

.spot-search-input {
  flex: 1;
  min-width: 0;
  height: 100%;
  font-size: 25rpx;
  color: #253447;
}

.spot-search-placeholder {
  color: #9aa8b8;
}

.spot-picker,
.stop-picker {
  margin-top: 18rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 14rpx;
}

.spot-chip,
.stop-chip,
.filter-chip {
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.spot-chip,
.stop-chip {
  max-width: 100%;
  min-height: 58rpx;
  padding: 0 20rpx;
  background: #eef4fa;
}

.spot-chip-active,
.stop-chip-active {
  background: #d9edff;
}

.spot-chip-text,
.stop-chip-text {
  font-size: 23rpx;
  color: #365979;
}

.segment-editor {
  margin-top: 24rpx;
  padding: 20rpx;
  border-radius: 16rpx;
  background: #f7faff;
  border: 1rpx solid #dfe9f4;
}

.segment-editor-head,
.draft-segment-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.segment-editor-title {
  font-size: 26rpx;
  font-weight: 700;
  color: #253447;
}

.segment-add-btn {
  height: 52rpx;
  padding: 0 18rpx;
  border-radius: 14rpx;
  background: #1f8f65;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.segment-add-text {
  font-size: 22rpx;
  color: #ffffff;
  font-weight: 700;
}

.draft-segment-list {
  margin-top: 22rpx;
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.draft-segment-item {
  min-height: 86rpx;
  padding: 16rpx 18rpx;
  border-radius: 16rpx;
  background: #f5f8fb;
}

.draft-segment-copy {
  flex: 1;
  min-width: 0;
}

.draft-segment-name,
.draft-segment-stops {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.draft-segment-name {
  font-size: 25rpx;
  font-weight: 700;
  color: #253447;
}

.draft-segment-stops {
  margin-top: 6rpx;
  font-size: 22rpx;
  color: #73869c;
}

.draft-segment-remove {
  font-size: 22rpx;
  color: #9a5b5b;
  flex-shrink: 0;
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
