<script setup lang="ts">
import { computed, ref, shallowRef } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'

import { createTrip, fetchTripDetail, updateTrip, type TripSegment as ApiTripSegment, type TripStop as ApiTripStop, type TripSource } from '../../utils/trip-api'
import { ensureAuthenticated } from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import { getAllSpots, type SpotItem } from '../../utils/spot-api'
import { getInternalSpots, type InternalSpotItem } from '../../utils/internal-spot'
import { requestSpotOsm } from '../../utils/osm-api'
import type { OverpassJson } from '../../utils/osm-render'
import { requestRoute, type RouteResponse } from '../../utils/route-api'

const MAX_SEGMENT_STOPS = 7
const STOP_COLORS = ['#2F80ED', '#27AE60', '#F2994A', '#9B51E0', '#EB5757', '#14B8A6', '#F2C94C']
const internalSpotLookupCache = new Map<string, Map<number, InternalSpotItem>>()

interface DraftTripStop extends InternalSpotItem {
  color: string
  legDistance?: number | null
  legDuration?: number | null
}

interface DraftTripSegment {
  spotId: number
  spotName: string
  displayOrder: number
  stops: DraftTripStop[]
}

interface PendingSpotSelection {
  id: number
  name: string
  lat?: number
  lon?: number
  role?: string
  index?: number
}

const allSpots = ref<SpotItem[]>([])
const draftSegments = ref<DraftTripSegment[]>([])
const tripTitle = ref('')
const creating = shallowRef(false)
const loadingInternal = shallowRef(false)
const loadingSpots = shallowRef(false)
const loadingEditTrip = shallowRef(false)
const activeDraftSegmentIndex = shallowRef(-1)
const editingTripId = shallowRef<number | null>(null)
const loadedEditTripId = shallowRef<number | null>(null)
const editingTripSource = shallowRef<TripSource>('manual')

const activeDraftSegment = computed(() => {
  if (activeDraftSegmentIndex.value < 0) {
    return null
  }
  return draftSegments.value[activeDraftSegmentIndex.value] || null
})

const isEditMode = computed(() => Boolean(editingTripId.value))
const createButtonLabel = computed(() => {
  if (creating.value) {
    return isEditMode.value ? '修改中' : '创建中'
  }
  return isEditMode.value ? '修改' : '创建'
})
const headerEyebrow = computed(() => 'TRIP BUILDER')
const headerTitle = computed(() => (isEditMode.value ? '修改行程' : '创建行程'))
const normalizedTripTitle = computed(() => tripTitle.value.trim())
const canSelectInternalSpot = computed(() => Boolean(activeDraftSegment.value) && !loadingInternal.value)
const activeSegmentStopsText = computed(() => {
  if (!activeDraftSegment.value) {
    return '先选择一个大景点，系统会立即生成当前草稿段'
  }
  if (!activeDraftSegment.value.stops.length) {
    return '当前段还没有小景点，可继续去添加'
  }
  return `已添加 ${activeDraftSegment.value.stops.length} 个小景点，最多支持 ${MAX_SEGMENT_STOPS} 个`
})

function formatWalkMeta(distance?: number | null, duration?: number | null) {
  if (typeof distance !== 'number' || typeof duration !== 'number') {
    return '--'
  }
  const distanceText = distance >= 1000 ? `${(distance / 1000).toFixed(1)}km` : `${Math.round(distance)}m`
  const minutes = Math.max(1, Math.round(duration / 60))
  return `${distanceText} · ${minutes}min`
}

function formatSegmentTotalMeta(stops: DraftTripStop[]) {
  const totalDistance = stops.reduce((sum, stop) => sum + (typeof stop.legDistance === 'number' ? stop.legDistance : 0), 0)
  const totalDuration = stops.reduce((sum, stop) => sum + (typeof stop.legDuration === 'number' ? stop.legDuration : 0), 0)
  if (totalDistance <= 0 && totalDuration <= 0) {
    return '0m · 0min'
  }
  const distanceText = totalDistance >= 1000 ? `${(totalDistance / 1000).toFixed(1)}km` : `${Math.round(totalDistance)}m`
  const minutes = Math.max(1, Math.round(totalDuration / 60))
  return `${distanceText} · ${minutes}min`
}

function calculateDraftTripTotals() {
  return draftSegments.value.reduce(
    (totals, segment) => {
      segment.stops.forEach((stop) => {
        if (typeof stop.legDistance === 'number') {
          totals.totalDistance += stop.legDistance
        }
        if (typeof stop.legDuration === 'number') {
          totals.totalDuration += stop.legDuration
        }
      })
      return totals
    },
    { totalDistance: 0, totalDuration: 0 },
  )
}

function hasPendingSelections() {
  const pendingSelectedSpot = uni.getStorageSync('pendingSelectedSpot')
  const pendingSelection = uni.getStorageSync('pendingSpotSelection')
  return (typeof pendingSelectedSpot === 'string' && pendingSelectedSpot.trim()) || Boolean(pendingSelection?.id)
}

function clearPendingSelections() {
  uni.removeStorageSync('pendingSelectedSpot')
  uni.removeStorageSync('pendingSpotSelection')
}

interface AiDraftSegment {
  spotId: number
  spotName: string
  displayOrder: number
  stops: AiDraftStop[]
}

interface AiDraftStop {
  internalPointId: number
  internalPointName: string
  displayOrder: number
}

interface AiDraft {
  title: string
  summary: string
  segments: AiDraftSegment[]
}

function mapAiDraftStopToDraftInput(stop: AiDraftStop): InternalSpotItem {
  return {
    id: stop.internalPointId,
    name: stop.internalPointName,
    initial: stop.internalPointName.trim().charAt(0).toUpperCase() || '#',
  }
}

async function buildDraftSegmentFromAi(segment: AiDraftSegment): Promise<DraftTripSegment> {
  const stops = await buildDraftStopsWithLegMeta(
    segment.spotName,
    segment.stops.map(mapAiDraftStopToDraftInput),
  )

  return {
    spotId: segment.spotId,
    spotName: segment.spotName,
    displayOrder: segment.displayOrder,
    stops,
  }
}

async function consumeAiDraftIfPresent(): Promise<boolean> {
  const raw = uni.getStorageSync('aiTripDraft')
  if (typeof raw !== 'string' || !raw.trim()) {
    return false
  }
  uni.removeStorageSync('aiTripDraft')

  try {
    const draft: AiDraft = JSON.parse(raw)
    if (!draft.segments?.length) {
      return false
    }

    tripTitle.value = draft.title || ''

    const nextSegments: DraftTripSegment[] = []
    for (const segment of draft.segments) {
      nextSegments.push(await buildDraftSegmentFromAi(segment))
    }

    draftSegments.value = normalizeDraftSegments(nextSegments)
    activeDraftSegmentIndex.value = 0

    const firstSegment = draftSegments.value[0]
    if (firstSegment) {
      const spot = allSpots.value.find((item) => item.id === firstSegment.spotId)
      if (spot) {
        void prepareSpotContext(spot)
      }
    }

    return true
  } catch {
    return false
  }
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

function createInternalSpotLookup(spots: InternalSpotItem[]) {
  return new Map(spots.map((spot) => [spot.id, spot]))
}

function getStoredInternalSpotLookup(spotName: string) {
  const currentStoredSpotName = uni.getStorageSync('currentOsmSpotName')
  const currentOsmData = uni.getStorageSync('currentOsmData') as OverpassJson | undefined
  if (currentStoredSpotName !== spotName || !currentOsmData?.elements?.length) {
    return null
  }
  return createInternalSpotLookup(getInternalSpots(currentOsmData))
}

async function getInternalSpotLookupForSpot(spotName: string) {
  const cachedLookup = internalSpotLookupCache.get(spotName)
  if (cachedLookup) {
    return cachedLookup
  }

  const storedLookup = getStoredInternalSpotLookup(spotName)
  if (storedLookup) {
    internalSpotLookupCache.set(spotName, storedLookup)
    return storedLookup
  }

  try {
    const osm = await requestSpotOsm(spotName)
    const fetchedLookup = createInternalSpotLookup(getInternalSpots(osm))
    internalSpotLookupCache.set(spotName, fetchedLookup)
    return fetchedLookup
  } catch (error) {
    console.warn('加载小景点坐标失败', error)
    return null
  }
}

async function hydrateStopsWithCoordinates(spotName: string, stops: InternalSpotItem[]) {
  if (!stops.some((stop) => typeof stop.lat !== 'number' || typeof stop.lon !== 'number')) {
    return stops
  }

  const lookup = await getInternalSpotLookupForSpot(spotName)
  if (!lookup) {
    return stops
  }

  return stops.map((stop) => {
    if (typeof stop.lat === 'number' && typeof stop.lon === 'number') {
      return stop
    }

    const matchedStop = lookup.get(stop.id)
    if (!matchedStop) {
      return stop
    }

    return {
      ...stop,
      initial: matchedStop.initial || stop.initial,
      lat: matchedStop.lat,
      lon: matchedStop.lon,
    }
  })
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

async function requestPairLegMeta(spotName: string, origin: InternalSpotItem, destination: InternalSpotItem) {
  try {
    const route = await requestRoute({
      spot: spotName,
      origin: origin.id,
      destination: destination.id,
      strategy: 'distance',
    })
    return {
      distance: route.totalDistance,
      duration: route.totalDuration,
    }
  } catch (error) {
    console.warn('计算相邻小景点距离失败', error)
    const estimated = estimateWalkMetaFromCoordinates(origin, destination)
    if (estimated) {
      return estimated
    }
    return {
      distance: null,
      duration: null,
    }
  }
}

async function buildDraftStopsWithLegMeta(spotName: string, stops: InternalSpotItem[]): Promise<DraftTripStop[]> {
  if (stops.length <= 1) {
    return stops.map((stop, index) => ({
      ...stop,
      color: STOP_COLORS[index % STOP_COLORS.length],
      legDistance: null,
      legDuration: null,
    }))
  }

  const hydratedStops = await hydrateStopsWithCoordinates(spotName, stops)

  let route: RouteResponse | null = null
  try {
    route = await requestRoute({
      spot: spotName,
      origin: hydratedStops[0].id,
      destination: hydratedStops[hydratedStops.length - 1].id,
      waypoints: hydratedStops.slice(1, -1).map((stop) => stop.id),
      strategy: 'distance',
    })
  } catch (error) {
    console.warn('自动排序小景点失败，回退到当前顺序', error)
  }

  const stopMap = new Map(hydratedStops.map((stop) => [stop.id, stop]))
  const orderedStops = route?.order?.length
    ? route.order
        .map((id) => stopMap.get(id) || null)
        .filter((item): item is InternalSpotItem => item !== null)
    : [...hydratedStops]

  const uniqueOrderedStops = orderedStops.filter(
    (stop, index, array) => array.findIndex((item) => item.id === stop.id) === index,
  )
  const missingStops = hydratedStops.filter((stop) => !uniqueOrderedStops.some((item) => item.id === stop.id))
  const normalizedStops = [...uniqueOrderedStops, ...missingStops]
  const result: DraftTripStop[] = []

  for (let index = 0; index < normalizedStops.length; index += 1) {
    const stop = normalizedStops[index]
    let legDistance: number | null = null
    let legDuration: number | null = null

    if (index > 0) {
      const segment = route?.segments?.[index - 1]
      if (typeof segment?.distance === 'number' && typeof segment?.duration === 'number') {
        legDistance = segment.distance
        legDuration = segment.duration
      } else {
        const fallback = await requestPairLegMeta(
          spotName,
          normalizedStops[index - 1],
          stop,
        )
        legDistance = fallback.distance
        legDuration = fallback.duration
      }
    }

    result.push({
      ...stop,
      color: STOP_COLORS[index % STOP_COLORS.length],
      legDistance,
      legDuration,
    })
  }

  return result
}

function resolveSelectionSpot(selection: PendingSpotSelection): InternalSpotItem {
  if (typeof selection.lat === 'number' && typeof selection.lon === 'number') {
    return {
      id: selection.id,
      name: selection.name,
      initial: selection.name.trim().charAt(0).toUpperCase() || '#',
      lat: selection.lat,
      lon: selection.lon,
    }
  }

  const osmData = uni.getStorageSync('currentOsmData') as OverpassJson | undefined
  const matchedSpot = osmData?.elements?.length
    ? getInternalSpots(osmData).find((spot) => spot.id === selection.id)
    : null

  return {
    id: selection.id,
    name: selection.name,
    initial: matchedSpot?.initial || selection.name.trim().charAt(0).toUpperCase() || '#',
    lat: matchedSpot?.lat,
    lon: matchedSpot?.lon,
  }
}

function mapTripStopToDraftInput(stop: ApiTripStop): InternalSpotItem {
  return {
    id: stop.internalPointId,
    name: stop.internalPointName,
    initial: stop.internalPointName.trim().charAt(0).toUpperCase() || '#',
  }
}

async function buildDraftSegmentFromApi(segment: ApiTripSegment): Promise<DraftTripSegment> {
  const stops = await buildDraftStopsWithLegMeta(
    segment.spotName,
    segment.stops.map(mapTripStopToDraftInput),
  )

  return {
    spotId: segment.spotId,
    spotName: segment.spotName,
    displayOrder: segment.displayOrder,
    stops,
  }
}

function redirectToLogin() {
  uni.showToast({ title: '请先登录', icon: 'none' })
  setTimeout(() => {
    openLoginPage({
      redirectUrl: getCurrentPageUrl(),
      mode: 'reLaunch',
    })
  }, 180)
}

function goBack() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }
  uni.switchTab({ url: '/pages/trip/index' })
}

async function loadSpotOptions() {
  if (loadingSpots.value || allSpots.value.length) {
    return
  }

  loadingSpots.value = true
  try {
    allSpots.value = await getAllSpots()
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '景点列表加载失败', icon: 'none' })
  } finally {
    loadingSpots.value = false
  }
}

async function loadEditingTrip() {
  if (!editingTripId.value || loadingEditTrip.value) {
    return
  }

  loadingEditTrip.value = true
  try {
    const detail = await fetchTripDetail(editingTripId.value)
    editingTripSource.value = detail.source
    tripTitle.value = detail.title

    const sourceSegments = Array.isArray(detail.segments) && detail.segments.length
      ? detail.segments
      : [{
          id: null,
          spotId: detail.spotId,
          spotName: detail.spotName,
          displayOrder: 1,
          checkedIn: false,
          stops: detail.stops,
        }]

    const nextSegments: DraftTripSegment[] = []
    for (const segment of sourceSegments) {
      nextSegments.push(await buildDraftSegmentFromApi(segment))
    }

    draftSegments.value = normalizeDraftSegments(nextSegments)
    activeDraftSegmentIndex.value = draftSegments.value.length ? 0 : -1
    loadedEditTripId.value = editingTripId.value

    const firstSegment = draftSegments.value[0]
    if (firstSegment) {
      const spot = allSpots.value.find((item) => item.id === firstSegment.spotId) || null
      if (spot) {
        await prepareSpotContext(spot)
      }
    }
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '行程加载失败', icon: 'none' })
  } finally {
    loadingEditTrip.value = false
  }
}

function normalizeDraftSegments(segments: DraftTripSegment[]) {
  return segments.map((segment, index) => ({
    ...segment,
    displayOrder: index + 1,
  }))
}

async function prepareSpotContext(spot: SpotItem) {
  loadingInternal.value = true
  try {
    const osm = await requestSpotOsm(spot.name)
    internalSpotLookupCache.set(spot.name, createInternalSpotLookup(getInternalSpots(osm)))
    uni.setStorageSync('selectedSpot', spot.name)
    uni.setStorageSync('currentOsmData', osm)
    uni.setStorageSync('currentOsmSpotName', spot.name)
    return true
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '景点点位加载失败', icon: 'none' })
    return false
  } finally {
    loadingInternal.value = false
  }
}

function setActiveDraftSegment(index: number) {
  if (index < 0 || index >= draftSegments.value.length) {
    return
  }
  activeDraftSegmentIndex.value = index
}

async function handleSelectedSpot(spotName: string) {
  const spot = allSpots.value.find((item) => item.name === spotName)
  if (!spot) {
    uni.showToast({ title: '未找到所选大景点', icon: 'none' })
    return
  }

  const nextSegments = normalizeDraftSegments([
    ...draftSegments.value,
    {
      spotId: spot.id,
      spotName: spot.name,
      displayOrder: draftSegments.value.length + 1,
      stops: [],
    },
  ])
  draftSegments.value = nextSegments
  activeDraftSegmentIndex.value = nextSegments.length - 1
  await prepareSpotContext(spot)
}

async function appendInternalSpotToActiveSegment(selection: PendingSpotSelection) {
  const currentIndex = activeDraftSegmentIndex.value
  const currentSegment = draftSegments.value[currentIndex]
  if (!currentSegment) {
    uni.showToast({ title: '请先选择大景点', icon: 'none' })
    return
  }

  if (currentSegment.stops.some((stop) => stop.id === selection.id)) {
    return
  }

  if (currentSegment.stops.length >= MAX_SEGMENT_STOPS) {
    uni.showToast({ title: '每段最多添加 7 个小景点', icon: 'none' })
    return
  }

  const nextStops = await buildDraftStopsWithLegMeta(currentSegment.spotName, [
    ...currentSegment.stops,
    resolveSelectionSpot(selection),
  ])

  draftSegments.value = draftSegments.value.map((segment, index) =>
    index === currentIndex
      ? { ...segment, stops: nextStops }
      : segment,
  )
}

async function removeStopFromSegment(segmentIndex: number, stopIndex: number) {
  const segment = draftSegments.value[segmentIndex]
  if (!segment) {
    return
  }

  const remainingStops = segment.stops.filter((_, currentIndex) => currentIndex !== stopIndex)
  const rebuiltStops = await buildDraftStopsWithLegMeta(segment.spotName, remainingStops)

  draftSegments.value = draftSegments.value.map((item, index) =>
    index === segmentIndex
      ? { ...item, stops: rebuiltStops }
      : item,
  )
}

async function syncActiveSegmentContext() {
  const segment = activeDraftSegment.value
  if (!segment) {
    return false
  }

  const currentStoredSpotName = uni.getStorageSync('currentOsmSpotName')
  const currentOsmData = uni.getStorageSync('currentOsmData')
  uni.setStorageSync('selectedSpot', segment.spotName)
  if (currentStoredSpotName === segment.spotName && currentOsmData?.elements?.length) {
    return true
  }

  const spot = allSpots.value.find((item) => item.id === segment.spotId)
  if (!spot) {
    uni.showToast({ title: '当前草稿段景点不存在', icon: 'none' })
    return false
  }

  return prepareSpotContext(spot)
}

function removeDraftSegment(index: number) {
  const nextSegments = normalizeDraftSegments(
    draftSegments.value.filter((_, currentIndex) => currentIndex !== index),
  )
  draftSegments.value = nextSegments
  if (!nextSegments.length) {
    activeDraftSegmentIndex.value = -1
    return
  }
  activeDraftSegmentIndex.value = Math.min(index, nextSegments.length - 1)
  void syncActiveSegmentContext()
}

function goSelectSpot() {
  uni.navigateTo({ url: '/pages/spot/select' })
}

async function goSelectInternalSpot() {
  if (!activeDraftSegment.value) {
    uni.showToast({ title: '请先选择大景点', icon: 'none' })
    return
  }

  const ready = await syncActiveSegmentContext()
  if (!ready) {
    return
  }

  uni.navigateTo({
    url: `/pages/navigation/internal-select?role=waypoint&index=${activeDraftSegmentIndex.value}`,
  })
}

async function consumeSelectionResults() {
  const pendingSelectedSpot = uni.getStorageSync('pendingSelectedSpot')
  if (typeof pendingSelectedSpot === 'string' && pendingSelectedSpot.trim()) {
    uni.removeStorageSync('pendingSelectedSpot')
    await handleSelectedSpot(pendingSelectedSpot)
  }

  const pendingSelection = uni.getStorageSync('pendingSpotSelection') as PendingSpotSelection | undefined
  if (pendingSelection?.id && pendingSelection.name) {
    uni.removeStorageSync('pendingSpotSelection')
    await appendInternalSpotToActiveSegment(pendingSelection)
  }
}

async function handleCreateManualTrip() {
  if (creating.value) return
  if (!normalizedTripTitle.value) {
    uni.showToast({ title: '请输入行程名称', icon: 'none' })
    return
  }
  if (!draftSegments.value.length) {
    uni.showToast({ title: '请先添加至少 1 个大景点段', icon: 'none' })
    return
  }

  creating.value = true
  try {
    const tripTotals = calculateDraftTripTotals()
    const payload = {
      title: normalizedTripTitle.value,
      spotId: draftSegments.value[0].spotId,
      spotName: draftSegments.value[0].spotName,
      source: isEditMode.value ? editingTripSource.value : 'manual',
      totalDistance: tripTotals.totalDistance,
      totalDuration: tripTotals.totalDuration,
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
    }
    const detail = isEditMode.value && editingTripId.value
      ? await updateTrip(editingTripId.value, payload)
      : await createTrip(payload)
    uni.showToast({ title: isEditMode.value ? '行程已更新' : '行程已创建', icon: 'none' })
    tripTitle.value = ''
    draftSegments.value = []
    activeDraftSegmentIndex.value = -1
    loadedEditTripId.value = editingTripId.value
    if (isEditMode.value) {
      uni.redirectTo({ url: `/pages/trip/detail?tripId=${detail.id}` })
    } else {
      uni.navigateTo({ url: `/pages/trip/detail?tripId=${detail.id}` })
    }
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : (isEditMode.value ? '保存失败' : '创建失败'), icon: 'none' })
  } finally {
    creating.value = false
  }
}

onLoad((options) => {
  const tripId = Number.parseInt(String(options.tripId || ''), 10) || 0
  if (tripId > 0) {
    editingTripId.value = tripId
  }
})

onShow(async () => {
  try {
    await ensureAuthenticated()
  } catch {
    redirectToLogin()
    return
  }

  await loadSpotOptions()
  if (isEditMode.value && loadedEditTripId.value !== editingTripId.value) {
    clearPendingSelections()
    await loadEditingTrip()
    return
  }
  if (await consumeAiDraftIfPresent()) {
    return
  }
  if (hasPendingSelections()) {
    await consumeSelectionResults()
  }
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
          <view class="header-main">
            <view class="back-btn" @click="goBack">
              <view class="back-arrow"></view>
            </view>
            <view class="header-copy">
              <text class="header-eyebrow">{{ headerEyebrow }}</text>
              <text class="header-title">{{ headerTitle }}</text>
            </view>
          </view>
          <view class="header-create-btn" @click="handleCreateManualTrip">
            <text class="header-create-text">{{ createButtonLabel }}</text>
          </view>
        </view>

        <view class="planner-shell">
          <view class="trip-name-panel planner-card">
            <view class="panel-head">
              <text class="trip-name-label">行程名称</text>
              <text class="panel-head-note">必填</text>
            </view>
            <input
              v-model="tripTitle"
              class="trip-name-input"
              type="text"
              maxlength="100"
              placeholder="请输入当前行程名称"
              placeholder-class="trip-name-placeholder"
            />
          </view>

          <view class="spot-search-trigger planner-card" @click="goSelectSpot">
            <view class="spot-search-orb"></view>
            <text class="spot-search-icon">⌕</text>
            <view class="spot-search-copy">
              <text class="spot-search-label">大景点</text>
              <text class="spot-search-text">{{ activeDraftSegment ? '继续添加大景点' : '搜索并添加大景点' }}</text>
            </view>
            <view class="spot-search-arrow">›</view>
          </view>

          <view class="draft-panel planner-card">
            <view class="draft-panel-head">
              <view>
                <text class="draft-panel-title">当前草稿</text>
                <text class="draft-panel-desc">{{ activeDraftSegment ? `当前编辑第 ${activeDraftSegment.displayOrder} 段` : '还没有草稿段' }}</text>
              </view>
              <view v-if="activeDraftSegment" class="segment-badge">
                <text class="segment-badge-text">{{ activeDraftSegment.spotName }}</text>
              </view>
            </view>

            <view class="draft-summary-card">
              <text class="draft-summary-text">{{ activeSegmentStopsText }}</text>
            </view>

            <view v-if="draftSegments.length" class="draft-segment-list">
              <view
                v-for="(segment, index) in draftSegments"
                :key="`${segment.spotId}-${segment.displayOrder}`"
                class="draft-segment-item"
                :class="{ 'draft-segment-item-active': index === activeDraftSegmentIndex }"
                @click="setActiveDraftSegment(index)"
              >
                <view
                  class="draft-segment-topline"
                  :style="{ background: `linear-gradient(90deg, ${STOP_COLORS[index % STOP_COLORS.length]}, rgba(255,255,255,0))` }"
                ></view>
                <view class="draft-segment-copy">
                  <view class="draft-segment-title-row">
                    <text class="draft-segment-name">{{ index + 1 }}. {{ segment.spotName }}</text>
                    <text class="draft-segment-remove-inline" @click.stop="removeDraftSegment(index)">×</text>
                  </view>
                  <view
                    v-if="index === activeDraftSegmentIndex"
                    class="segment-inline-search"
                    :class="{ 'segment-inline-search-disabled': !canSelectInternalSpot }"
                    @click.stop="goSelectInternalSpot"
                  >
                    <text class="segment-inline-search-icon">⌕</text>
                    <text class="segment-inline-search-label">小景点</text>
                    <text class="segment-inline-search-text">{{ loadingInternal ? '搜索小景点中' : segment.stops.length ? '继续搜索添加小景点' : '搜索添加小景点' }}</text>
                  </view>
                  <view v-if="index === activeDraftSegmentIndex && segment.stops.length" class="segment-stop-list">
                    <view
                      v-for="(stop, stopIndex) in segment.stops"
                      :key="`${segment.spotId}-${stop.id}-${stopIndex}`"
                      class="segment-stop-item"
                    >
                      <view class="segment-stop-index" :style="{ backgroundColor: stop.color }">
                        <text class="segment-stop-index-text">{{ stopIndex + 1 }}</text>
                      </view>
                      <view class="segment-stop-copy">
                        <text v-if="stopIndex > 0" class="segment-stop-step">第 {{ stopIndex }} 段</text>
                        <text class="segment-stop-name" :style="{ color: stop.color }">{{ stop.name }}</text>
                      </view>
                      <text
                        v-if="stopIndex > 0"
                        class="segment-stop-meta"
                        :style="{ color: stop.color }"
                      >{{ formatWalkMeta(stop.legDistance, stop.legDuration) }}</text>
                      <text class="segment-stop-remove" @click.stop="removeStopFromSegment(index, stopIndex)">×</text>
                    </view>
                  </view>
                  <text
                    v-else-if="index === activeDraftSegmentIndex"
                    class="draft-segment-empty"
                  >本段未选择内部点位</text>
                  <text
                    v-else
                    class="draft-segment-stops"
                  >{{ segment.stops.length ? segment.stops.map((stop) => stop.name).join(' → ') : '本段未选择内部点位' }}</text>
                </view>
                <text
                  v-if="index !== activeDraftSegmentIndex"
                  class="draft-segment-total-meta"
                >{{ formatSegmentTotalMeta(segment.stops) }}</text>
              </view>
            </view>
          </view>
        </view>

        <view class="bottom-space"></view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  height: 100vh;
  position: relative;
  overflow: hidden;
  background:
    radial-gradient(circle at top left, rgba(150, 211, 255, 0.28), transparent 32%),
    radial-gradient(circle at top right, rgba(186, 225, 255, 0.32), transparent 28%),
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 38%, var(--app-page-grad-bottom) 100%);
}

.page-glow {
  position: absolute;
  z-index: 0;
  pointer-events: none;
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
  pointer-events: none;
  opacity: 0.14;
  background-image:
    linear-gradient(rgba(255, 255, 255, 0.45) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255, 255, 255, 0.38) 1px, transparent 1px);
  background-size: 40rpx 40rpx;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.35), transparent 78%);
}

.content-scroll {
  height: 100%;
  position: relative;
  z-index: 1;
}

.scroll-inner {
  min-height: 100%;
  box-sizing: border-box;
}

.page-header {
  margin: calc(var(--status-bar-height) + 30rpx) 30rpx 0;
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

.back-btn {
  width: 64rpx;
  height: 64rpx;
  border-radius: 18rpx;
  background: var(--app-surface-overlay);
  box-shadow: 0 8rpx 16rpx var(--app-shadow-color);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid var(--app-text);
  border-bottom: 4rpx solid var(--app-text);
  transform: rotate(45deg);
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
  color: var(--app-text-soft);
}

.header-title {
  font-size: 48rpx;
  font-weight: 700;
  color: var(--app-text);
}

.header-create-btn {
  min-width: 120rpx;
  height: 68rpx;
  padding: 0 22rpx;
  border-radius: 20rpx;
  background: linear-gradient(135deg, #1f7bff 0%, #0068f7 100%);
  box-shadow: 0 12rpx 24rpx rgba(0, 104, 247, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.header-create-text {
  font-size: 24rpx;
  font-weight: 700;
  color: #ffffff;
}

.page {
  --planner-surface: var(--app-surface-elevated);
  --planner-surface-soft: var(--app-surface-soft);
  --planner-surface-panel: var(--app-surface-panel);
  --planner-surface-overlay: var(--app-surface-overlay);
  --planner-border: var(--app-border);
  --planner-text: var(--app-text);
  --planner-muted: var(--app-text-muted);
  --planner-soft: var(--app-text-soft);
}

.planner-shell {
  margin: 24rpx 30rpx 0;
  display: flex;
  flex-direction: column;
  gap: 24rpx;
}

.planner-card {
  position: relative;
  overflow: hidden;
  border-radius: 30rpx;
  background: linear-gradient(180deg, var(--planner-surface), var(--planner-surface-soft));
  box-shadow:
    0 14rpx 28rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
}

.trip-name-panel {
  padding: 28rpx;
}

.panel-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14rpx;
}

.panel-head-note {
  min-height: 42rpx;
  padding: 0 14rpx;
  border-radius: 999rpx;
  background: var(--app-warning-soft);
  color: var(--app-warning);
  font-size: 20rpx;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.trip-name-label {
  display: block;
  font-size: 32rpx;
  font-weight: 700;
  color: var(--planner-text);
}

.trip-name-input {
  margin-top: 16rpx;
  height: 88rpx;
  padding: 0 24rpx;
  border-radius: 20rpx;
  background: var(--planner-surface-panel);
  border: 1rpx solid var(--planner-border);
  box-sizing: border-box;
  font-size: 26rpx;
  color: var(--planner-text);
}

.trip-name-placeholder {
  color: var(--planner-soft);
}

.spot-search-trigger {
  min-height: 94rpx;
  padding: 0 24rpx;
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.spot-search-orb {
  position: absolute;
  right: -30rpx;
  top: -26rpx;
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(182, 226, 255, 0.36) 0%, rgba(182, 226, 255, 0) 70%);
}

.spot-search-icon {
  position: relative;
  z-index: 1;
  font-size: 28rpx;
  color: var(--planner-soft);
  line-height: 1;
}

.spot-search-copy {
  position: relative;
  z-index: 1;
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 6rpx;
}

.spot-search-label {
  display: block;
  font-size: 20rpx;
  color: var(--planner-soft);
}

.spot-search-text {
  display: block;
  font-size: 27rpx;
  font-weight: 700;
  color: var(--planner-text);
}

.spot-search-arrow {
  position: relative;
  z-index: 1;
  width: 60rpx;
  height: 60rpx;
  border-radius: 50%;
  background: var(--planner-surface-panel);
  border: 1rpx solid var(--planner-border);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36rpx;
  color: var(--planner-soft);
}

.draft-panel {
  padding: 28rpx;
}

.draft-panel-head,
.draft-segment-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20rpx;
}

.draft-panel-title {
  display: block;
  font-size: 32rpx;
  font-weight: 700;
  color: var(--planner-text);
}

.draft-panel-desc {
  display: block;
  font-size: 23rpx;
  margin-top: 8rpx;
  color: var(--planner-muted);
}

.segment-badge {
  min-height: 54rpx;
  padding: 0 18rpx;
  border-radius: 16rpx;
  background: var(--app-primary-soft);
  display: flex;
  align-items: center;
  justify-content: center;
}

.segment-badge-text {
  font-size: 22rpx;
  color: var(--app-primary);
  font-weight: 700;
}

.draft-summary-card {
  margin-top: 22rpx;
  padding: 24rpx;
  border-radius: 20rpx;
  background: var(--planner-surface-panel);
  border: 1rpx solid var(--planner-border);
}

.draft-summary-text {
  font-size: 24rpx;
  line-height: 1.7;
  color: var(--planner-muted);
}

.draft-segment-list {
  margin-top: 22rpx;
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}

.draft-segment-item {
  position: relative;
  overflow: hidden;
  min-height: 94rpx;
  padding: 30rpx 24rpx 24rpx;
  border-radius: 24rpx;
  background: var(--planner-surface-panel);
  border: 1rpx solid var(--planner-border);
}

.draft-segment-item-active {
  background: linear-gradient(180deg, var(--app-primary-soft), var(--planner-surface-panel));
  border-color: rgba(191, 220, 255, 0.98);
  box-shadow:
    0 12rpx 24rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
}

.draft-segment-topline {
  position: absolute;
  left: 24rpx;
  right: 24rpx;
  top: 0;
  height: 8rpx;
  border-radius: 0 0 999rpx 999rpx;
}

.draft-segment-copy {
  flex: 1;
  min-width: 0;
}

.draft-segment-title-row {
  display: flex;
  align-items: center;
  gap: 10rpx;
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
  font-size: 30rpx;
  font-weight: 700;
  color: var(--planner-text);
}

.draft-segment-stops {
  margin-top: 10rpx;
  font-size: 22rpx;
  color: var(--planner-muted);
}

.segment-inline-search {
  margin-top: 18rpx;
  min-height: 72rpx;
  padding: 0 18rpx;
  border-radius: 18rpx;
  background: var(--planner-surface);
  border: 1rpx solid var(--planner-border);
  display: flex;
  align-items: center;
  gap: 10rpx;
}

.segment-inline-search-disabled {
  opacity: 0.62;
}

.segment-inline-search-icon {
  font-size: 24rpx;
  color: var(--planner-soft);
  line-height: 1;
  flex-shrink: 0;
}

.segment-inline-search-text {
  font-size: 22rpx;
  color: var(--planner-muted);
}

.segment-inline-search-label {
  font-size: 20rpx;
  color: var(--planner-soft);
}

.segment-stop-list {
  margin-top: 18rpx;
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.segment-stop-item {
  min-height: 72rpx;
  padding: 16rpx 16rpx;
  border-radius: 18rpx;
  background: var(--planner-surface);
  border: 1rpx solid var(--planner-border);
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
  color: var(--planner-soft);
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
  opacity: 0.58;
}

.segment-stop-remove {
  flex-shrink: 0;
  font-size: 30rpx;
  line-height: 1;
  color: var(--app-danger);
}

.draft-segment-empty {
  display: block;
  margin-top: 16rpx;
  font-size: 22rpx;
  color: var(--planner-muted);
}

.draft-segment-total-meta {
  flex-shrink: 0;
  font-size: 20rpx;
  color: var(--planner-muted);
}

.draft-segment-remove-inline {
  flex-shrink: 0;
  font-size: 30rpx;
  line-height: 1;
  color: var(--app-danger);
}

.bottom-space {
  height: calc(140rpx + env(safe-area-inset-bottom));
}
</style>
