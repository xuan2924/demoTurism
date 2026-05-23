<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

import {
  deleteTrip,
  fetchTripDetail,
  updateTripStopCheckIn,
  type TripDetail,
  type TripStop,
} from '../../utils/trip-api'
import { saveDiaryTripDraft, type TravelNoteDraft } from '../../utils/diary-note'

const tripId = shallowRef(0)
const trip = ref<TripDetail | null>(null)
const loading = shallowRef(false)
const updatingStopId = shallowRef<number | null>(null)

const checkedStops = computed(() => trip.value?.stops.filter((stop) => stop.checkedIn) || [])
const displaySegments = computed(() => {
  if (!trip.value) return []
  if (Array.isArray(trip.value.segments) && trip.value.segments.length) {
    return trip.value.segments
  }
  return [{
    id: null,
    spotId: trip.value.spotId,
    spotName: trip.value.spotName,
    displayOrder: 1,
    stops: trip.value.stops,
  }]
})
const progressText = computed(() => {
  if (!trip.value) return '0/0'
  return `${checkedStops.value.length}/${trip.value.stops.length}`
})

function goBack() {
  uni.navigateBack()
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

async function loadTrip() {
  if (!tripId.value) return
  loading.value = true
  try {
    trip.value = await fetchTripDetail(tripId.value)
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '行程加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

async function toggleStop(stop: TripStop) {
  if (!trip.value || updatingStopId.value) return
  updatingStopId.value = stop.id
  try {
    const updatedStop = await updateTripStopCheckIn(trip.value.id, stop.id, !stop.checkedIn)
    const index = trip.value.stops.findIndex((item) => item.id === stop.id)
    if (index >= 0) {
      trip.value.stops[index] = updatedStop
    }
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '打卡失败', icon: 'none' })
  } finally {
    updatingStopId.value = null
  }
}

function startNavigation(stop?: TripStop) {
  if (!trip.value) return
  const selectedSegments = stop
    ? displaySegments.value
        .map((segment) => ({ ...segment, stops: segment.stops.filter((item) => item.id === stop.id) }))
        .filter((segment) => segment.stops.length)
    : displaySegments.value

  if (!selectedSegments.length) {
    uni.showToast({ title: '行程没有景点段', icon: 'none' })
    return
  }
  const firstSegment = selectedSegments[0]
  uni.setStorageSync('selectedSpot', firstSegment.spotName)
  uni.setStorageSync('forceNavigationMapRefresh', true)
  uni.setStorageSync('pendingTripRoute', {
    segments: selectedSegments.map((segment, index) => ({
      spotId: segment.spotId,
      spotName: segment.spotName,
      displayOrder: index + 1,
      stops: segment.stops.map((item) => ({
        id: item.internalPointId,
        name: item.internalPointName,
      })),
    })),
  })
  uni.switchTab({ url: '/pages/navigation/outdoor' })
}

function buildDiaryDraft(): TravelNoteDraft | null {
  if (!trip.value) return null
  const stops = checkedStops.value
  if (!stops.length) {
    return null
  }

  return {
    title: '',
    coverImage: '',
    intro: '',
    outro: '',
    reviews: stops.map((stop, index) => ({
      localId: `trip-${trip.value!.id}-${stop.id}`,
      spotId: trip.value!.spotId,
      spotName: trip.value!.spotName,
      navigationId: trip.value!.spotId,
      internalPointId: stop.internalPointId,
      internalPointName: stop.internalPointName,
      score: null,
      content: '',
      images: [],
      displayOrder: index + 1,
    })),
  }
}

function generateDiary() {
  const draft = buildDiaryDraft()
  if (!draft) {
    uni.showToast({ title: '请先打卡至少 1 个参观点', icon: 'none' })
    return
  }
  saveDiaryTripDraft(draft)
  uni.navigateTo({ url: '/pages/diary/editor?source=trip' })
}

function confirmDelete() {
  if (!trip.value) return
  uni.showModal({
    title: '删除行程',
    content: '删除后不会影响已经发布的游记。',
    confirmText: '删除',
    success: async (res) => {
      if (!res.confirm || !trip.value) return
      try {
        await deleteTrip(trip.value.id)
        uni.showToast({ title: '行程已删除', icon: 'none' })
        setTimeout(() => {
          uni.navigateBack()
        }, 180)
      } catch (error) {
        uni.showToast({ title: error instanceof Error ? error.message : '删除失败', icon: 'none' })
      }
    },
  })
}

onLoad((options) => {
  tripId.value = Number.parseInt(String(options.tripId || ''), 10) || 0
  void loadTrip()
})
</script>

<template>
  <view class="page">
    <view class="header-main">
      <view class="nav-content">
        <view class="back-btn" @click="goBack">
          <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
        </view>
        <text class="nav-title">行程详情</text>
        <view class="delete-btn" @click="confirmDelete">
          <text class="delete-text">删除</text>
        </view>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view v-if="loading" class="empty-state">
        <text class="empty-title">行程加载中</text>
      </view>

      <template v-else-if="trip">
        <view class="cover-area">
          <view class="cover-content">
            <text class="trip-title">{{ trip.title }}</text>
            <text class="trip-subtitle">{{ trip.spotName }} · {{ progressText }} 已打卡</text>
            <view class="trip-stats">
              <view class="stat-item">
                <text class="stat-value">{{ formatDistance(trip.totalDistance) }}</text>
                <text class="stat-label">总距离</text>
              </view>
              <view class="stat-divider"></view>
              <view class="stat-item">
                <text class="stat-value">{{ formatDuration(trip.totalDuration) }}</text>
                <text class="stat-label">预计时间</text>
              </view>
            </view>
          </view>
        </view>

        <view class="stop-list">
          <view class="segment-block" v-for="segment in displaySegments" :key="segment.id ?? segment.displayOrder">
            <view class="segment-title-row">
              <text class="segment-title">{{ segment.displayOrder }}. {{ segment.spotName }}</text>
              <text class="segment-count">{{ segment.stops.length }} 个参观点</text>
            </view>
            <view class="stop-item" v-for="(stop, index) in segment.stops" :key="stop.id">
              <view class="stop-marker">
                <view class="marker-dot" :class="{ 'marker-dot-checked': stop.checkedIn }">
                  <text class="marker-text">{{ stop.checkedIn ? '✓' : index + 1 }}</text>
                </view>
                <view class="marker-line" v-if="index < segment.stops.length - 1"></view>
              </view>
              <view class="stop-content">
                <view class="stop-card">
                  <view class="stop-copy" @click="startNavigation(stop)">
                    <text class="stop-name">{{ stop.internalPointName }}</text>
                    <text class="stop-meta">{{ stop.checkedIn ? '已打卡' : '未打卡' }}</text>
                  </view>
                  <view
                    class="check-btn"
                    :class="{ 'check-btn-active': stop.checkedIn }"
                    @click="toggleStop(stop)"
                  >
                    <text class="check-text">{{ updatingStopId === stop.id ? '...' : (stop.checkedIn ? '取消' : '打卡') }}</text>
                  </view>
                </view>
              </view>
            </view>
          </view>
        </view>

        <view class="action-section">
          <view class="action-btn secondary" @click="startNavigation()">
            <text class="action-text action-text-secondary">开始导航</text>
          </view>
          <view class="action-btn primary" @click="generateDiary">
            <text class="action-text">生成日记</text>
          </view>
        </view>
      </template>

      <view v-else class="empty-state">
        <text class="empty-title">行程不存在</text>
      </view>

      <view class="content-bottom-space"></view>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background: #e7edf1;
}

.header-main {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  width: 750rpx;
  height: calc(46px + var(--status-bar-height));
  box-sizing: border-box;
  background: rgba(231, 237, 241, 0.95);
  backdrop-filter: blur(10px);
  padding-top: var(--status-bar-height);
}

.nav-content {
  position: relative;
  height: 46px;
  padding: 0 32rpx;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-btn,
.delete-btn {
  position: absolute;
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-btn {
  left: 32rpx;
  width: 44rpx;
  height: 44rpx;
}

.delete-btn {
  right: 32rpx;
  height: 52rpx;
  padding: 0 18rpx;
  border-radius: 14rpx;
  background: rgba(255, 255, 255, 0.68);
}

.delete-text {
  font-size: 24rpx;
  color: #9a5b5b;
}

.back-icon {
  width: 44rpx;
  height: 44rpx;
}

.nav-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333;
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
  padding-top: calc(46px + var(--status-bar-height));
}

.cover-area {
  min-height: 330rpx;
  background: linear-gradient(135deg, #d0e4f5 0%, #b8daf5 50%, #9ed0f5 100%);
  display: flex;
  align-items: flex-end;
  padding: 32rpx;
  box-sizing: border-box;
}

.trip-title {
  font-size: 42rpx;
  font-weight: 700;
  color: #253447;
  display: block;
  line-height: 1.25;
}

.trip-subtitle {
  display: block;
  margin-top: 12rpx;
  font-size: 25rpx;
  color: #476173;
}

.trip-stats {
  display: flex;
  align-items: center;
  gap: 32rpx;
  margin-top: 24rpx;
}

.stat-item {
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.stat-value {
  font-size: 30rpx;
  font-weight: 700;
  color: #253447;
}

.stat-label {
  font-size: 22rpx;
  color: #5e7284;
}

.stat-divider {
  width: 2rpx;
  height: 42rpx;
  background: rgba(0, 122, 255, 0.2);
}

.stop-list {
  padding: 34rpx 45rpx 18rpx;
}

.segment-block {
  margin-bottom: 26rpx;
}

.segment-title-row {
  margin-bottom: 18rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.segment-title {
  font-size: 29rpx;
  font-weight: 700;
  color: #253447;
}

.segment-count {
  font-size: 22rpx;
  color: #73869c;
  flex-shrink: 0;
}

.stop-item {
  display: flex;
  gap: 20rpx;
}

.stop-marker {
  width: 50rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.marker-dot {
  width: 42rpx;
  height: 42rpx;
  border-radius: 50%;
  background: #d8e4ee;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.marker-dot-checked {
  background: #007aff;
}

.marker-text {
  font-size: 20rpx;
  color: #ffffff;
  font-weight: 700;
}

.marker-line {
  width: 2rpx;
  flex: 1;
  min-height: 50rpx;
  background: #cad6e1;
}

.stop-content {
  flex: 1;
  min-width: 0;
  padding-bottom: 24rpx;
}

.stop-card {
  min-height: 108rpx;
  padding: 22rpx;
  border-radius: 16rpx;
  background: #ffffff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
}

.stop-copy {
  flex: 1;
  min-width: 0;
}

.stop-name {
  display: block;
  font-size: 29rpx;
  font-weight: 700;
  color: #26384b;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.stop-meta {
  display: block;
  margin-top: 10rpx;
  font-size: 23rpx;
  color: #718294;
}

.check-btn {
  width: 96rpx;
  height: 60rpx;
  border-radius: 16rpx;
  background: #eef4fa;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.check-btn-active {
  background: #e5f3ff;
}

.check-text {
  font-size: 23rpx;
  font-weight: 700;
  color: #007aff;
}

.action-section {
  display: flex;
  gap: 20rpx;
  padding: 0 45rpx 32rpx;
}

.action-btn {
  flex: 1;
  height: 88rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-btn.primary {
  background: #007aff;
}

.action-btn.secondary {
  background: #ffffff;
}

.action-text {
  font-size: 30rpx;
  font-weight: 700;
  color: #ffffff;
}

.action-text-secondary {
  color: #007aff;
}

.empty-state {
  margin: 180rpx 45rpx 0;
  padding: 60rpx 32rpx;
  border-radius: 16rpx;
  background: #ffffff;
  text-align: center;
}

.empty-title {
  font-size: 30rpx;
  color: #516274;
}

.content-bottom-space {
  height: calc(100rpx + env(safe-area-inset-bottom));
}
</style>
