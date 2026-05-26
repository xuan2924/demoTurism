<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onLoad } from '@dcloudio/uni-app'

import TripOverviewMap from '../../components/trip/TripOverviewMap.vue'
import {
  deleteTrip,
  fetchTripDetail,
  type TripDetail,
  type TripSegment,
  type TripStop,
} from '../../utils/trip-api'
import { addCheckIn } from '../../utils/auth-api'
import { resolveCurrentSpotByLocation } from '../../utils/spot-api'
import { saveDiaryTripDraft, type TravelNoteDraft } from '../../utils/diary-note'
import { requestRoute } from '../../utils/route-api'
import { requestSpotOsm } from '../../utils/osm-api'
import { getInternalSpots, type InternalSpotItem } from '../../utils/internal-spot'

const STOP_COLORS = ['#2F80ED', '#27AE60', '#F2994A', '#9B51E0', '#EB5757', '#14B8A6', '#F2C94C']

type DisplayTripSegment = Omit<TripSegment, 'stops'> & {
  checkedIn: boolean
  stops: TripStop[]
}

const tripId = shallowRef(0)
const trip = ref<TripDetail | null>(null)
const loading = shallowRef(false)
const checkingSegmentKey = shallowRef<string | null>(null)
const stopLegMetaMap = ref<Record<string, { distance: number | null; duration: number | null }>>({})
const spotInternalMapCache = new Map<string, Map<number, InternalSpotItem>>()

const displaySegments = computed<DisplayTripSegment[]>(() => {
  if (!trip.value) return []

  const normalizeSegment = (segment: Partial<TripSegment>, fallbackOrder: number): DisplayTripSegment => ({
    id: segment.id ?? null,
    spotId: typeof segment.spotId === 'number' ? segment.spotId : trip.value!.spotId,
    spotName: typeof segment.spotName === 'string' && segment.spotName.trim()
      ? segment.spotName
      : trip.value!.spotName,
    displayOrder: typeof segment.displayOrder === 'number' && segment.displayOrder > 0
      ? segment.displayOrder
      : fallbackOrder,
    checkedIn: Boolean(segment.checkedIn),
    stops: Array.isArray(segment.stops) ? segment.stops : [],
  })

  if (Array.isArray(trip.value.segments) && trip.value.segments.length) {
    return trip.value.segments.map((segment, index) => normalizeSegment(segment, index + 1))
  }

  return [normalizeSegment({
    id: null,
    spotId: trip.value.spotId,
    spotName: trip.value.spotName,
    displayOrder: 1,
    checkedIn: false,
    stops: Array.isArray(trip.value.stops) ? trip.value.stops : [],
  }, 1)]
})
const segmentCountText = computed(() => `${displaySegments.value.length} 个大景点`)
const overviewSegments = computed(() =>
  displaySegments.value.map((segment) => ({
    spotName: segment.spotName,
    displayOrder: segment.displayOrder,
  })),
)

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

function formatWalkMeta(distance: number | null, duration: number | null) {
  if (typeof distance !== 'number' || typeof duration !== 'number') {
    return '--'
  }
  const distanceText = distance >= 1000 ? `${(distance / 1000).toFixed(1)}km` : `${Math.round(distance)}m`
  const minutes = Math.max(1, Math.round(duration / 60))
  return `${distanceText} · ${minutes}min`
}

function getDistanceMeters(a: [number, number], b: [number, number]): number {
  const earthRadiusMeters = 6371000
  const toRadians = (value: number) => (value * Math.PI) / 180
  const lat1 = toRadians(a[0])
  const lat2 = toRadians(b[0])
  const deltaLat = lat2 - lat1
  const deltaLon = toRadians(b[1] - a[1])
  const sinLat = Math.sin(deltaLat / 2)
  const sinLon = Math.sin(deltaLon / 2)
  const haversine =
    sinLat * sinLat + Math.cos(lat1) * Math.cos(lat2) * sinLon * sinLon
  return 2 * earthRadiusMeters * Math.asin(Math.min(1, Math.sqrt(haversine)))
}

function estimateWalkMetaFromCoordinates(origin: InternalSpotItem, destination: InternalSpotItem) {
  if (
    typeof origin.lat !== 'number' ||
    typeof origin.lon !== 'number' ||
    typeof destination.lat !== 'number' ||
    typeof destination.lon !== 'number'
  ) {
    return null
  }

  const straightDistance = getDistanceMeters([origin.lat, origin.lon], [destination.lat, destination.lon])
  const walkingDistance = Math.max(30, Math.round(straightDistance * 1.25))
  const walkingDuration = Math.max(60, Math.round((walkingDistance / 70) * 60))
  return {
    distance: walkingDistance,
    duration: walkingDuration,
  }
}

async function getInternalSpotMap(spotName: string) {
  const cached = spotInternalMapCache.get(spotName)
  if (cached) {
    return cached
  }

  try {
    const osm = await requestSpotOsm(spotName)
    const spotMap = new Map(getInternalSpots(osm).map((item) => [item.id, item]))
    spotInternalMapCache.set(spotName, spotMap)
    return spotMap
  } catch (error) {
    console.warn('详情页加载小景点坐标失败', error)
    const emptyMap = new Map<number, InternalSpotItem>()
    spotInternalMapCache.set(spotName, emptyMap)
    return emptyMap
  }
}

async function loadTrip() {
  if (!tripId.value) return
  loading.value = true
  try {
    trip.value = await fetchTripDetail(tripId.value)
    await loadStopLegMeta()
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '行程加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function getSegmentKey(segment: DisplayTripSegment) {
  return String(segment.id ?? segment.displayOrder)
}

function getSegmentAccent(displayOrder: number) {
  return STOP_COLORS[(displayOrder - 1) % STOP_COLORS.length]
}

function getStopLegMetaKey(segment: DisplayTripSegment, stop: TripStop, index: number) {
  return `${getSegmentKey(segment)}:${stop.internalPointId}:${index}`
}

function getStopLegMetaText(segment: DisplayTripSegment, stop: TripStop, index: number) {
  if (index === 0) {
    return ''
  }
  const meta = stopLegMetaMap.value[getStopLegMetaKey(segment, stop, index)]
  return formatWalkMeta(meta?.distance ?? null, meta?.duration ?? null)
}

async function loadStopLegMeta() {
  const nextMetaMap: Record<string, { distance: number | null; duration: number | null }> = {}

  for (const segment of displaySegments.value) {
    const internalSpotMap = await getInternalSpotMap(segment.spotName)
    for (let index = 1; index < segment.stops.length; index += 1) {
      const previousStop = segment.stops[index - 1]
      const currentStop = segment.stops[index]
      const key = getStopLegMetaKey(segment, currentStop, index)

      try {
        const route = await requestRoute({
          spot: segment.spotName,
          origin: previousStop.internalPointId,
          destination: currentStop.internalPointId,
          strategy: 'distance',
        })
        nextMetaMap[key] = {
          distance: route.totalDistance,
          duration: route.totalDuration,
        }
      } catch (error) {
        console.warn('详情页计算相邻小景点距离失败', error)
        const estimated = estimateWalkMetaFromCoordinates(
          internalSpotMap.get(previousStop.internalPointId) ?? {
            id: previousStop.internalPointId,
            name: previousStop.internalPointName,
            initial: previousStop.internalPointName.trim().charAt(0).toUpperCase() || '#',
          },
          internalSpotMap.get(currentStop.internalPointId) ?? {
            id: currentStop.internalPointId,
            name: currentStop.internalPointName,
            initial: currentStop.internalPointName.trim().charAt(0).toUpperCase() || '#',
          },
        )
        nextMetaMap[key] = {
          distance: estimated?.distance ?? null,
          duration: estimated?.duration ?? null,
        }
      }
    }
  }

  stopLegMetaMap.value = nextMetaMap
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

async function checkInSegment(segment: DisplayTripSegment) {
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

function startNavigation(segment: DisplayTripSegment) {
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
            <view class="header-main">
              <view class="back-btn" @click="goBack">
                <image class="back-icon" src="/static/icons/chevron-down.svg" mode="aspectFit" style="transform: rotate(90deg);" />
              </view>
              <view class="header-copy">
                <text class="header-eyebrow">TRIP RECORD</text>
                <text class="nav-title">行程详情</text>
              </view>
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
                <view class="trip-meta-line">
                  <text class="trip-subtitle">{{ segmentCountText }}</text>
                  <text class="trip-meta-dot">·</text>
                  <text class="trip-meta-text">{{ formatDistance(trip.totalDistance) }}</text>
                  <text class="trip-meta-dot">·</text>
                  <text class="trip-meta-text">{{ formatDuration(trip.totalDuration) }}</text>
                </view>
              </view>
            </view>
          </view>

          <TripOverviewMap :segments="overviewSegments" />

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
                <view
                  class="segment-stop-item"
                  :class="{ 'segment-stop-item-divider': index > 0 }"
                  v-for="(stop, index) in segment.stops"
                  :key="stop.id"
                >
                  <view class="segment-stop-index" :style="{ backgroundColor: STOP_COLORS[index % STOP_COLORS.length] }">
                    <text class="segment-stop-index-text">{{ index + 1 }}</text>
                  </view>
                  <view class="segment-stop-copy">
                    <text class="segment-stop-name" :style="{ color: STOP_COLORS[index % STOP_COLORS.length] }">{{ stop.internalPointName }}</text>
                  </view>
                  <text
                    v-if="index > 0"
                    class="segment-stop-meta"
                    :style="{ color: STOP_COLORS[index % STOP_COLORS.length] }"
                  >{{ getStopLegMetaText(segment, stop, index) }}</text>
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

.page-header {
  margin: calc(var(--status-bar-height) + 30rpx) 30rpx 0;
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
  flex: 1;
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
  background: var(--app-surface-overlay);
  box-shadow: 0 8rpx 16rpx var(--app-shadow-color);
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
  background: var(--app-surface-elevated);
  box-shadow: 0 10rpx 18rpx var(--app-shadow-color);
}

.edit-btn {
  background: var(--app-surface-elevated);
}

.edit-text {
  font-size: 24rpx;
  color: var(--app-primary);
  font-weight: 700;
}

.delete-text {
  font-size: 24rpx;
  color: var(--app-danger);
  font-weight: 700;
}

.back-icon {
  width: 34rpx;
  height: 34rpx;
}

.header-copy {
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 4rpx;
  min-width: 0;
  flex: 1;
  min-height: 64rpx;
}

.header-eyebrow {
  display: block;
  font-size: 20rpx;
  letter-spacing: 5rpx;
  color: var(--app-text-soft);
  line-height: 1;
}

.nav-title {
  font-size: 40rpx;
  font-weight: 700;
  color: var(--app-text);
  line-height: 1.08;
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
  background: linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft));
  box-shadow:
    0 16rpx 32rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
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
  color: var(--app-text-soft);
}

.trip-title {
  margin-top: 12rpx;
  font-size: 44rpx;
  font-weight: 700;
  color: var(--app-text);
  display: block;
  line-height: 1.25;
}

.trip-subtitle {
  display: block;
  font-size: 25rpx;
  color: var(--app-text-muted);
}

.trip-meta-line {
  display: flex;
  align-items: center;
  gap: 10rpx;
  flex-wrap: wrap;
  margin-top: 14rpx;
}

.trip-meta-dot,
.trip-meta-text {
  font-size: 25rpx;
  color: var(--app-text-muted);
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
  background: linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft));
  box-shadow:
    0 14rpx 28rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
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
  color: var(--app-text);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.segment-count {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  color: var(--app-text-muted);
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
  background: var(--app-surface-elevated);
  border: 1rpx solid var(--app-border);
}

.segment-action-btn-done {
  background: var(--app-success-soft);
  box-shadow: none;
}

.segment-action-text {
  font-size: 22rpx;
  font-weight: 700;
  color: #ffffff;
}

.segment-action-text-secondary {
  color: var(--app-primary);
}

.segment-stop-list {
  display: flex;
  flex-direction: column;
  margin-top: 4rpx;
}

.segment-stop-item {
  min-height: 60rpx;
  padding: 14rpx 4rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14rpx;
}

.segment-stop-item-divider {
  border-top: 1rpx solid var(--app-border);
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

.segment-stop-name {
  display: block;
  font-size: 22rpx;
  font-weight: 700;
  word-break: break-all;
}

.segment-stop-meta {
  flex-shrink: 0;
  font-size: 20rpx;
  font-weight: 600;
  text-align: right;
}

.segment-empty {
  padding: 24rpx;
  border-radius: 18rpx;
  background: var(--app-surface-panel);
}

.segment-empty-text {
  font-size: 23rpx;
  color: var(--app-text-muted);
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
  background: var(--app-surface-elevated);
  text-align: center;
}

.empty-title {
  font-size: 30rpx;
  color: var(--app-text-muted);
}

.content-bottom-space {
  height: calc(100rpx + env(safe-area-inset-bottom));
}
</style>
