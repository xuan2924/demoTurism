<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

import {
  deleteTrip,
  fetchTripDetail,
  type TripDetail,
  type TripSegment,
} from '../../utils/trip-api'
import { addCheckIn } from '../../utils/auth-api'
import { resolveCurrentSpotByLocation } from '../../utils/spot-api'
import { saveDiaryTripDraft, type TravelNoteDraft } from '../../utils/diary-note'

const STOP_COLORS = ['#2F80ED', '#27AE60', '#F2994A', '#9B51E0', '#EB5757', '#14B8A6', '#F2C94C']

const tripId = shallowRef(0)
const trip = ref<TripDetail | null>(null)
const loading = shallowRef(false)
const checkingSegmentKey = shallowRef<string | null>(null)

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
    checkedIn: false,
    stops: trip.value.stops,
  }]
})
const segmentCountText = computed(() => `${displaySegments.value.length} 个大景点`)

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

function getSegmentKey(segment: TripSegment) {
  return String(segment.id ?? segment.displayOrder)
}

function getSegmentAccent(displayOrder: number) {
  return STOP_COLORS[(displayOrder - 1) % STOP_COLORS.length]
}

function markSegmentCheckedIn(spotId: number) {
  if (!trip.value) return
  if (Array.isArray(trip.value.segments)) {
    trip.value.segments = trip.value.segments.map((segment) =>
      segment.spotId === spotId ? { ...segment, checkedIn: true } : segment,
    )
    return
  }
  if (trip.value.spotId === spotId) {
    trip.value = { ...trip.value, segments: displaySegments.value.map((segment) => ({ ...segment, checkedIn: true })) }
  }
}

async function checkInSegment(segment: TripSegment) {
  const segmentKey = getSegmentKey(segment)
  if (checkingSegmentKey.value) return
  checkingSegmentKey.value = segmentKey
  uni.showLoading({ title: '打卡中' })

  try {
    const location = await resolveCurrentSpotByLocation()
    if (location.spotName !== segment.spotName) {
      throw new Error(`请到${segment.spotName}后打卡`)
    }

    const result = await addCheckIn(location.latitude, location.longitude)
    if (result.spotId !== segment.spotId) {
      throw new Error(`请到${segment.spotName}后打卡`)
    }

    markSegmentCheckedIn(segment.spotId)
    uni.hideLoading()
    uni.showToast({
      title: result.alreadyCheckedIn ? `已打卡 ${segment.spotName}` : `打卡成功 ${segment.spotName}`,
      icon: 'none',
    })
  } catch (error) {
    uni.hideLoading()
    uni.showToast({ title: error instanceof Error ? error.message : '打卡失败', icon: 'none' })
  } finally {
    checkingSegmentKey.value = null
  }
}

function startNavigation(segment: TripSegment) {
  if (!segment.stops.length) {
    uni.showToast({ title: '本段没有小景点', icon: 'none' })
    return
  }
  if (segment.stops.length < 2) {
    uni.showToast({ title: '至少需要 2 个小景点才能导航', icon: 'none' })
    return
  }

  uni.setStorageSync('selectedSpot', segment.spotName)
  uni.setStorageSync('forceNavigationMapRefresh', true)
  uni.setStorageSync('pendingTripRoute', {
    segments: [{
      spotId: segment.spotId,
      spotName: segment.spotName,
      displayOrder: 1,
      stops: segment.stops.map((item) => ({
        id: item.internalPointId,
        name: item.internalPointName,
      })),
    }],
  })
  uni.switchTab({ url: '/pages/navigation/outdoor' })
}

function buildDiaryDraft(): TravelNoteDraft | null {
  if (!trip.value) return null
  const reviews = displaySegments.value.reduce<TravelNoteDraft['reviews']>((items, segment) => {
    if (items.some((item) => item.spotId === segment.spotId)) {
      return items
    }

    items.push({
      localId: `trip-${trip.value!.id}-segment-${segment.spotId}`,
      spotId: segment.spotId,
      spotName: segment.spotName,
      navigationId: segment.spotId,
      internalPointId: null,
      internalPointName: '',
      score: null,
      content: '',
      images: [],
      displayOrder: items.length + 1,
    })
    return items
  }, [])

  if (!reviews.length) {
    return null
  }

  return {
    title: trip.value.title,
    coverImage: '',
    intro: '',
    outro: '',
    reviews,
  }
}

function generateDiary() {
  const draft = buildDiaryDraft()
  if (!draft) {
    uni.showToast({ title: '行程没有可写入日记的参观点', icon: 'none' })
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

function goEditTrip() {
  if (!trip.value) {
    return
  }
  uni.navigateTo({ url: `/pages/trip/create?tripId=${trip.value.id}` })
}

onLoad((options) => {
  tripId.value = Number.parseInt(String(options.tripId || ''), 10) || 0
  void loadTrip()
})
</script>

<template>
  <view class="page">
    <view class="page-glow page-glow-left"></view>
    <view class="page-glow page-glow-right"></view>
    <view class="page-grid"></view>

    <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
      <view class="scroll-inner">
        <view class="page-header">
          <view class="header-topline">
            <view class="back-btn" @click="goBack">
              <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
            </view>
            <view class="header-actions">
              <view class="edit-btn" @click="goEditTrip">
                <text class="edit-text">修改</text>
              </view>
              <view class="delete-btn" @click="confirmDelete">
                <text class="delete-text">删除</text>
              </view>
            </view>
          </view>
          <view class="header-copy">
            <text class="header-eyebrow">TRIP RECORD</text>
            <text class="nav-title">行程详情</text>
          </view>
        </view>

        <view v-if="loading" class="empty-state">
          <text class="empty-title">行程加载中</text>
        </view>

        <template v-else-if="trip">
          <view class="hero-shell">
            <view class="hero-card">
              <view class="hero-glow"></view>
              <view class="hero-copy">
                <text class="hero-eyebrow">TRIP DETAIL</text>
                <text class="trip-title">{{ trip.title }}</text>
                <text class="trip-subtitle">{{ segmentCountText }}</text>
              </view>
              <view class="trip-stats">
                <view class="stat-chip">
                  <text class="stat-value">{{ formatDistance(trip.totalDistance) }}</text>
                  <text class="stat-label">总距离</text>
                </view>
                <view class="stat-chip">
                  <text class="stat-value">{{ formatDuration(trip.totalDuration) }}</text>
                  <text class="stat-label">预计时间</text>
                </view>
              </view>
            </view>
          </view>

          <view class="stop-list">
            <view class="segment-block" v-for="segment in displaySegments" :key="segment.id ?? segment.displayOrder">
              <view class="segment-topline" :style="{ background: `linear-gradient(90deg, ${getSegmentAccent(segment.displayOrder)}, rgba(255,255,255,0))` }"></view>
              <view class="segment-title-row">
                <view class="segment-title-copy">
                  <text class="segment-title">{{ segment.displayOrder }}. {{ segment.spotName }}</text>
                  <text class="segment-count">{{ segment.stops.length }} 个小景点</text>
                </view>
                <view class="segment-actions">
                  <view class="segment-action-btn secondary" @click="startNavigation(segment)">
                    <text class="segment-action-text segment-action-text-secondary">导航</text>
                  </view>
                  <view
                    class="segment-action-btn primary"
                    :class="{ 'segment-action-btn-done': segment.checkedIn }"
                    @click="checkInSegment(segment)"
                  >
                    <text class="segment-action-text">{{ checkingSegmentKey === getSegmentKey(segment) ? '...' : (segment.checkedIn ? '已打卡' : '打卡') }}</text>
                  </view>
                </view>
              </view>
              <view v-if="segment.stops.length" class="segment-stop-list">
                <view class="segment-stop-item" v-for="(stop, index) in segment.stops" :key="stop.id">
                  <view class="segment-stop-index" :style="{ backgroundColor: STOP_COLORS[index % STOP_COLORS.length] }">
                    <text class="segment-stop-index-text">{{ index + 1 }}</text>
                  </view>
                  <view class="segment-stop-copy">
                    <text v-if="index > 0" class="segment-stop-step">第 {{ index }} 段</text>
                    <text class="segment-stop-name" :style="{ color: STOP_COLORS[index % STOP_COLORS.length] }">{{ stop.internalPointName }}</text>
                  </view>
                </view>
              </view>
              <view v-else class="segment-empty">
                <text class="segment-empty-text">本段没有小景点</text>
              </view>
            </view>
          </view>

          <view class="action-section">
            <view class="action-btn primary" @click="generateDiary">
              <text class="action-text">写日记</text>
            </view>
          </view>
        </template>

        <view v-else class="empty-state">
          <text class="empty-title">行程不存在</text>
        </view>

        <view class="content-bottom-space"></view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  position: relative;
  height: 100vh;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(150, 211, 255, 0.28), transparent 32%),
    radial-gradient(circle at top right, rgba(186, 225, 255, 0.32), transparent 28%),
    linear-gradient(180deg, #edf5fb 0%, #e5edf4 38%, #e7edf1 100%);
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

.page-header {
  margin: calc(var(--status-bar-height) + 30rpx) 30rpx 0;
  display: flex;
  flex-direction: column;
  gap: 18rpx;
}

.scroll-inner {
  min-height: 100vh;
  box-sizing: border-box;
}

.header-topline {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.header-main {
  display: flex;
  align-items: center;
  gap: 18rpx;
  min-width: 0;
}

.back-btn,
.edit-btn,
.delete-btn {
  display: flex;
  align-items: center;
  justify-content: center;
}

.back-btn {
  width: 64rpx;
  height: 64rpx;
  border-radius: 18rpx;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 8rpx 16rpx rgba(79, 127, 165, 0.08);
  flex-shrink: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12rpx;
  flex-shrink: 0;
}

.edit-btn,
.delete-btn {
  min-width: 112rpx;
  height: 64rpx;
  padding: 0 20rpx;
  border-radius: 20rpx;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 10rpx 18rpx rgba(79, 127, 165, 0.08);
}

.edit-btn {
  background: rgba(233, 244, 255, 0.96);
  border: 1rpx solid rgba(209, 225, 239, 0.72);
}

.edit-text {
  font-size: 24rpx;
  color: #007aff;
  font-weight: 700;
}

.delete-text {
  font-size: 24rpx;
  color: #9a5b5b;
  font-weight: 700;
}

.back-icon {
  width: 34rpx;
  height: 34rpx;
}

.header-copy {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  min-width: 0;
}

.header-eyebrow {
  display: block;
  font-size: 20rpx;
  letter-spacing: 5rpx;
  color: #97aeca;
}

.nav-title {
  font-size: 44rpx;
  font-weight: 700;
  color: #253447;
}

.content-scroll {
  position: relative;
  z-index: 1;
  height: 100%;
}

.hero-shell {
  margin: 18rpx 30rpx 0;
}

.hero-card {
  position: relative;
  overflow: hidden;
  padding: 36rpx 30rpx 30rpx;
  border-radius: 34rpx;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(246, 250, 255, 0.94));
  box-shadow:
    0 16rpx 32rpx rgba(79, 127, 165, 0.08),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.86);
}

.hero-glow {
  position: absolute;
  right: -42rpx;
  top: -34rpx;
  width: 180rpx;
  height: 180rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(182, 226, 255, 0.4) 0%, rgba(182, 226, 255, 0) 70%);
}

.hero-copy {
  position: relative;
  z-index: 1;
}

.hero-eyebrow {
  display: block;
  font-size: 20rpx;
  letter-spacing: 5rpx;
  color: #97aeca;
}

.trip-title {
  margin-top: 12rpx;
  font-size: 44rpx;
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
  align-items: stretch;
  gap: 16rpx;
  flex-wrap: wrap;
  margin-top: 28rpx;
}

.stat-chip {
  min-width: 0;
  padding: 18rpx 20rpx;
  border-radius: 22rpx;
  background: rgba(243, 248, 253, 0.98);
  border: 1rpx solid rgba(209, 225, 239, 0.72);
  display: flex;
  flex-direction: column;
  gap: 6rpx;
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

.stop-list {
  padding: 24rpx 30rpx 18rpx;
}

.segment-block {
  position: relative;
  overflow: hidden;
  padding: 30rpx 24rpx 24rpx;
  margin-bottom: 26rpx;
  border-radius: 30rpx;
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(247, 251, 255, 0.95));
  box-shadow:
    0 14rpx 28rpx rgba(79, 127, 165, 0.08),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.88);
}

.segment-topline {
  position: absolute;
  left: 24rpx;
  right: 24rpx;
  top: 0;
  height: 10rpx;
  border-radius: 0 0 999rpx 999rpx;
}

.segment-title-row {
  margin-bottom: 22rpx;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20rpx;
}

.segment-title-copy {
  min-width: 0;
  flex: 1;
}

.segment-title {
  display: block;
  font-size: 33rpx;
  font-weight: 700;
  color: #253447;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.segment-count {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  color: #73869c;
}

.segment-actions {
  display: flex;
  align-items: center;
  gap: 12rpx;
  flex-shrink: 0;
  padding-top: 4rpx;
}

.segment-action-btn {
  min-width: 94rpx;
  height: 58rpx;
  padding: 0 18rpx;
  border-radius: 20rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.segment-action-btn.primary {
  background: linear-gradient(135deg, #1f7bff 0%, #0068f7 100%);
  box-shadow: 0 10rpx 18rpx rgba(0, 104, 247, 0.18);
}

.segment-action-btn.secondary {
  background: rgba(233, 244, 255, 0.96);
  border: 1rpx solid rgba(209, 225, 239, 0.72);
}

.segment-action-btn-done {
  background: rgba(230, 246, 238, 0.98);
  box-shadow: none;
}

.segment-action-text {
  font-size: 22rpx;
  font-weight: 700;
  color: #ffffff;
}

.segment-action-text-secondary {
  color: #007aff;
}

.segment-stop-list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.segment-stop-item {
  min-height: 72rpx;
  padding: 16rpx 18rpx;
  border-radius: 18rpx;
  background: rgba(248, 251, 254, 0.98);
  border: 1rpx solid rgba(224, 232, 241, 0.96);
  display: flex;
  align-items: center;
  gap: 14rpx;
}

.segment-stop-index {
  width: 36rpx;
  height: 36rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.segment-stop-index-text {
  font-size: 20rpx;
  font-weight: 700;
  color: #ffffff;
}

.segment-stop-copy {
  flex: 1;
  min-width: 0;
}

.segment-stop-step {
  display: block;
  margin-bottom: 4rpx;
  font-size: 18rpx;
  color: #94a6b9;
}

.segment-stop-name {
  display: block;
  font-size: 23rpx;
  font-weight: 700;
  word-break: break-all;
}

.segment-empty {
  padding: 24rpx;
  border-radius: 18rpx;
  background: rgba(245, 249, 253, 0.98);
}

.segment-empty-text {
  font-size: 23rpx;
  color: #73869c;
}

.action-section {
  display: flex;
  gap: 20rpx;
  padding: 0 30rpx 32rpx;
}

.action-btn {
  flex: 1;
  height: 92rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-btn.primary {
  background: linear-gradient(135deg, #1f7bff 0%, #0068f7 100%);
  box-shadow: 0 14rpx 28rpx rgba(0, 104, 247, 0.2);
}

.action-text {
  font-size: 30rpx;
  font-weight: 700;
  color: #ffffff;
}

.empty-state {
  margin: 180rpx 30rpx 0;
  padding: 60rpx 32rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.98);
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
