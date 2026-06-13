<template>
  <view class="page">
    <view class="map-area" :style="mapAreaStyle">
      <!-- #ifdef H5 || APP-PLUS -->
      <view id="leaflet-map" class="leaflet-map"></view>
      <!-- #endif -->
      <!-- #ifndef H5 || APP-PLUS -->
      <view class="map-texture"></view>
      <!-- #endif -->

      <NavigationSceneSwitch
        active="outdoor"
        @change-scene="handleSceneChange"
        @profile-click="goPage('/pages/profile/index')"
      />
    </view>

    <view class="floating-radar-btn" :style="{ bottom: floatingRadarBottom + 'px' }" @click="getCurrentLocation">
      <text class="radar-icon"></text>
    </view>

    <view class="content-area" :style="contentAreaStyle">
      <view class="drag-handle" @touchstart="onDragStart" @touchmove="onDragMove" @touchend="onDragEnd">
        <view class="drag-bar"></view>
      </view>

      <view class="content-scroll-wrap">
        <scroll-view show-scrollbar="false" scroll-y class="content-scroll">
          <view class="content-scroll-inner">
            <OutdoorPlannerPanel
              :points="points"
              :selected-spot-name="selectedSpotName"
              :strategy="strategyType"
              @select-spot="selectSpot"
              @add-point="addPoint"
              @remove-point="removePoint"
              @select-point="handlePointClick"
              @swap-route="swapRoute"
              @change-strategy="switchStrategy"
            />

            <OutdoorRouteSummary
              :distance="formatDistance(routeResult?.totalDistance)"
              :duration="formatTime(routeResult?.totalDuration)"
            />

            <view v-if="routeResult" class="save-trip-card" @click="saveCurrentRouteToTrip">
              <view class="save-trip-copy">
                <text class="save-trip-title">保存到我的行程</text>
                <text class="save-trip-desc">记录参观点顺序，游完可一键生成日记段落</text>
              </view>
              <text class="save-trip-action">{{ savingTrip ? '保存中' : '保存' }}</text>
            </view>

            <OutdoorPathList :items="pathList" />
          </view>
        </scroll-view>
      </view>
    </view>

    <NavigationBottomDock
      active-key="navigation"
      :tabs="navigationTabs"
      @tab-click="goTab"
      @ai-navigate="handleAiNavigate"
    />
  </view>
</template>

<script setup lang="ts">
import { computed, getCurrentInstance, nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue'
import { onShow } from '@dcloudio/uni-app'
import NavigationBottomDock from '../../components/navigation/NavigationBottomDock.vue'
import NavigationSceneSwitch from '../../components/navigation/NavigationSceneSwitch.vue'
import OutdoorPathList from '../../components/navigation/OutdoorPathList.vue'
import OutdoorPlannerPanel from '../../components/navigation/OutdoorPlannerPanel.vue'
import OutdoorRouteSummary from '../../components/navigation/OutdoorRouteSummary.vue'
import {
  applyNavigationDestinationToPoints,
  normalizeNavigationDestination,
} from '../../utils/navigation-destination'
import type {
  NavigationScene,
  NavigationTabItem,
  PathListDetailItem,
  PathListItem,
  RoutePoint,
  StrategyType,
} from '../../components/navigation/navigation.types'

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { requestSpotOsm } from '../../utils/osm-api'
import { requestRoute, type RouteRequest, type RouteResponse, type RouteStep, validateRouteRequest } from '../../utils/route-api'
import { buildOsmIndexes, buildOrderMarkers } from '../../utils/route-render'
import { renderOsm, type OverpassJson } from '../../utils/osm-render'
// #endif
import { createTrip } from '../../utils/trip-api'
import { getAllSpots } from '../../utils/spot-api'
import { requestAgentNavigate } from '../../utils/agent-api'

const systemInfo = uni.getSystemInfoSync()
const pageInstance = getCurrentInstance()

const MAX_WAYPOINTS = 5
const DEFAULT_PANEL_HEIGHT_RATIO = 0.66
const MIN_CONTENT_HEIGHT = 220
const CONTENT_AREA_TOP_GAP = uni.upx2px(72)
const CONTENT_AREA_GAP = uni.upx2px(96)
const CONTENT_AREA_PADDING_BOTTOM = uni.upx2px(24)
const SEGMENT_COLORS = ['#3b82f6', '#f97316', '#10b981', '#8b5cf6', '#ef4444', '#14b8a6']
const SNAP_HEIGHT_RATIOS = [0.42, 0.58, 0.74, 0.88]

const selectedSpotName = shallowRef('')
const strategyType = shallowRef<StrategyType>('distance')
const contentAreaHeight = ref(0)
const bottomReservedHeight = shallowRef(getFallbackBottomReservedHeight())
const points = ref<RoutePoint[]>([
  { name: '选择起点', closable: false, role: 'origin' },
  { name: '选择终点', closable: false, role: 'destination' },
])
const idToName = ref<Map<number, string>>(new Map())
const customCoords = ref<Map<number, [number, number]>>(new Map())
const routeResult = ref<RouteResponse | null>(null)
const savingTrip = shallowRef(false)

const navigationTabs: NavigationTabItem[] = [
  { key: 'home', label: '首页', icon: '/static/icons/home.svg', url: '/pages/index/index' },
  { key: 'navigation', label: '导航', icon: '/static/icons/nav-active.svg', activeIcon: '/static/icons/nav-active.svg', url: '/pages/navigation/outdoor' },
  { key: 'trip', label: '行程', icon: '/static/icons/trip.svg', url: '/pages/trip/index' },
  { key: 'discovery', label: '发现', icon: '/static/icons/location.svg', url: '/pages/diary/index' },
]

interface PendingTripRouteStop {
  id: number
  name: string
}

interface PendingTripRoute {
  spotName?: string
  stops: PendingTripRouteStop[]
}

let isDragging = false
let startY = 0
let startHeight = 0
let debounceTimer: ReturnType<typeof setTimeout> | null = null

function getFallbackBottomReservedHeight() {
  const inputBarHeight = uni.upx2px(88)
  const tabbarHeight = uni.upx2px(100)
  const tabbarGap = uni.upx2px(12)
  const stackBottomOffset = uni.upx2px(40) + (systemInfo.safeAreaInsets?.bottom ?? 0)
  return Math.round(stackBottomOffset + inputBarHeight + tabbarGap + tabbarHeight)
}

function getContentAreaHeightBounds(reservedHeight = bottomReservedHeight.value) {
  const max = Math.max(MIN_CONTENT_HEIGHT, systemInfo.windowHeight - reservedHeight - CONTENT_AREA_TOP_GAP)
  const min = Math.min(MIN_CONTENT_HEIGHT, max)
  return { min, max }
}

function clampContentAreaHeight(height: number, reservedHeight = bottomReservedHeight.value) {
  const { min, max } = getContentAreaHeightBounds(reservedHeight)
  return Math.min(max, Math.max(min, height))
}

function getDefaultContentAreaHeight() {
  const { min, max } = getContentAreaHeightBounds(getFallbackBottomReservedHeight())
  return Math.min(max, Math.max(min, Math.round(max * DEFAULT_PANEL_HEIGHT_RATIO)))
}

contentAreaHeight.value = getDefaultContentAreaHeight()

const effectiveContentAreaHeight = computed(() => clampContentAreaHeight(contentAreaHeight.value))
const floatingRadarBottom = computed(() => bottomReservedHeight.value + effectiveContentAreaHeight.value + CONTENT_AREA_GAP)
const mapAreaStyle = computed(() => ({
  height: `${Math.max(260, systemInfo.windowHeight - bottomReservedHeight.value)}px`,
}))
const contentAreaStyle = computed(() => ({
  bottom: `${bottomReservedHeight.value}px`,
  height: `${effectiveContentAreaHeight.value}px`,
  paddingBottom: `${CONTENT_AREA_PADDING_BOTTOM}px`,
}))

const routeVehicleLabels: Record<RouteStep['vehicle'] | RouteResponse['segments'][number]['vehicle'], string> = {
  walk: '步行',
  bike: '自行车',
  ebike: '电瓶车',
  mixed: '组合交通',
}

function formatStepMeta(step: RouteStep) {
  return `${step.distance}m · ${step.duration < 60 ? '<1min' : `${Math.round(step.duration / 60)}min`}`
}

function buildSegmentDetails(segment: RouteResponse['segments'][number]): PathListDetailItem[] {
  if (strategyType.value !== 'transport' || !Array.isArray(segment.steps) || segment.steps.length === 0) {
    return []
  }

  return segment.steps.map((step, index) => ({
    key: `${segment.nodeIds[0] ?? 'segment'}-${index}-${step.vehicle}`,
    name: `${index + 1}. ${routeVehicleLabels[step.vehicle] || step.vehicle}`,
    meta: formatStepMeta(step),
  }))
}

const pathList = computed<PathListItem[]>(() => {
  if (!routeResult.value) return []

  return routeResult.value.segments.map((segment, index) => {
    const fromName = idToName.value.get(routeResult.value!.order[index]) || `地点${routeResult.value!.order[index]}`
    const toName = idToName.value.get(routeResult.value!.order[index + 1]) || `地点${routeResult.value!.order[index + 1]}`

    const meta = `${segment.distance}m · ${segment.duration < 60 ? '<1min' : `${Math.round(segment.duration / 60)}min`}`

    return {
      idx: index + 1,
      name: `${fromName} → ${toName}`,
      meta,
      color: SEGMENT_COLORS[index % SEGMENT_COLORS.length],
      details: buildSegmentDetails(segment),
    }
  })
})

function measureBottomStack() {
  nextTick(() => {
    const query = uni.createSelectorQuery()
    if (pageInstance?.proxy) {
      query.in(pageInstance.proxy)
    }

    query.select('.bottom-stack').boundingClientRect((rect) => {
      if (!rect) return

      const reservedHeight = Math.round(systemInfo.windowHeight - rect.top)
      bottomReservedHeight.value = Math.max(getFallbackBottomReservedHeight(), reservedHeight)
      contentAreaHeight.value = clampContentAreaHeight(contentAreaHeight.value, bottomReservedHeight.value)
    }).exec()
  })
}

function goTab(url: string) {
  uni.switchTab({ url })
}

function goPage(url: string) {
  uni.navigateTo({ url })
}

function handleSceneChange(scene: NavigationScene) {
  if (scene === 'indoor') {
    goPage('/pages/navigation/indoor')
  }
}

function onDragStart(event: any) {
  isDragging = true
  startY = event.touches[0].clientY
  startHeight = effectiveContentAreaHeight.value
}

function onDragMove(event: any) {
  if (!isDragging) return

  const currentY = event.touches[0].clientY
  const deltaY = startY - currentY
  const { min, max } = getContentAreaHeightBounds()
  contentAreaHeight.value = Math.min(max, Math.max(min, startHeight + deltaY))
}

function onDragEnd() {
  const { min, max } = getContentAreaHeightBounds()
  const snapTargets = SNAP_HEIGHT_RATIOS
    .map((ratio) => clampContentAreaHeight(Math.round(max * ratio)))
    .filter((value, index, arr) => arr.indexOf(value) === index)

  const nearestHeight = snapTargets.reduce((closest, current) => {
    return Math.abs(current - contentAreaHeight.value) < Math.abs(closest - contentAreaHeight.value)
      ? current
      : closest
  }, clampContentAreaHeight(Math.round(max * DEFAULT_PANEL_HEIGHT_RATIO)))

  contentAreaHeight.value = Math.min(max, Math.max(min, nearestHeight))
  isDragging = false
}

function selectSpot() {
  uni.navigateTo({ url: '/pages/spot/select' })
}

function resetRouteResult() {
  routeResult.value = null
  // #ifdef H5 || APP-PLUS
  clearRouteLayer()
  // #endif
}

function resetNavigationSelection() {
  points.value = [
    { name: '选择起点', closable: false, role: 'origin' },
    { name: '选择终点', closable: false, role: 'destination' },
  ]
  idToName.value = new Map()
  resetRouteResult()
}

function normalizePendingTripRoute(value: unknown): PendingTripRoute | null {
  if (!value || typeof value !== 'object') return null
  const source = value as { stops?: unknown; segments?: unknown; spotName?: unknown }

  if (Array.isArray(source.segments) && source.segments.length > 0) {
    const firstSegment = source.segments
      .map((segment, index) => {
        if (!segment || typeof segment !== 'object') return null
        const segmentSource = segment as Record<string, unknown>
        const spotName = typeof segmentSource.spotName === 'string' ? segmentSource.spotName.trim() : ''
        const displayOrder = typeof segmentSource.displayOrder === 'number'
          ? segmentSource.displayOrder
          : index + 1
        const stops = normalizePendingTripStops(segmentSource.stops)
        if (!spotName) return null
        return {
          spotName,
          displayOrder,
          stops,
        }
      })
      .filter((segment): segment is { spotName: string; displayOrder: number; stops: PendingTripRouteStop[] } => segment !== null)
      .sort((left, right) => left.displayOrder - right.displayOrder)
      .find((segment) => segment.stops.length > 0)

    if (firstSegment) {
      return {
        spotName: firstSegment.spotName,
        stops: firstSegment.stops,
      }
    }
  }

  const normalizedStops = normalizePendingTripStops(source.stops)
  const spotName = typeof source.spotName === 'string' ? source.spotName.trim() : ''
  return normalizedStops.length ? { spotName: spotName || undefined, stops: normalizedStops } : null
}

function normalizePendingTripStops(value: unknown): PendingTripRouteStop[] {
  if (!Array.isArray(value) || value.length === 0) return []
  return value
    .map((item) => {
      if (!item || typeof item !== 'object') return null
      const source = item as Record<string, unknown>
      const id = typeof source.id === 'number' ? source.id : Number(source.id)
      const name = typeof source.name === 'string' ? source.name.trim() : ''
      if (!Number.isFinite(id) || id <= 0 || !name) return null
      return { id, name }
    })
    .filter((item): item is PendingTripRouteStop => item !== null)
    .filter((item, index, array) => array.findIndex((target) => target.id === item.id) === index)
}

function applyPendingTripRoute(route: PendingTripRoute) {
  if (route.spotName) {
    selectedSpotName.value = route.spotName
    uni.setStorageSync('selectedSpot', route.spotName)
  }
  applyTripStops(route.stops)
}

function applyTripStops(stops: PendingTripRouteStop[]) {
  if (stops.length === 0) {
    points.value = [
      { name: '选择起点', closable: false, role: 'origin' },
      { name: '选择终点', closable: false, role: 'destination' },
    ]
    idToName.value = new Map()
    resetRouteResult()
    return
  }

  if (stops.length === 1) {
    points.value = [
      { name: '选择起点', closable: false, role: 'origin' },
      {
        id: stops[0].id,
        name: stops[0].name,
        closable: false,
        role: 'destination',
      },
    ]
  } else {
    const origin = stops[0]
    const destination = stops[stops.length - 1]
    const waypoints = stops.slice(1, -1).slice(0, MAX_WAYPOINTS)
    points.value = [
      {
        id: origin.id,
        name: origin.name,
        closable: false,
        role: 'origin',
      },
      ...waypoints.map((item, index) => ({
        id: item.id,
        name: item.name,
        closable: true,
        role: 'waypoint' as const,
        index,
      })),
      {
        id: destination.id,
        name: destination.name,
        closable: false,
        role: 'destination',
      },
    ]
  }

  idToName.value = new Map(stops.map((item) => [item.id, item.name]))
  resetRouteResult()
  debouncedCalculateRoute()
}

function syncWaypointIndexes() {
  let waypointIndex = 0

  points.value.forEach((point) => {
    if (point.role === 'waypoint') {
      point.index = waypointIndex
      point.closable = true
      waypointIndex += 1
      return
    }

    point.index = undefined
    point.closable = false
  })
}

function addPoint() {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景区', icon: 'none' })
    return
  }

  const currentWaypointCount = points.value.filter((point) => point.role === 'waypoint').length
  if (currentWaypointCount >= MAX_WAYPOINTS) {
    uni.showToast({ title: '最多添加 5 个途经点', icon: 'none' })
    return
  }

  const insertIndex = points.value.length - 1
  points.value.splice(insertIndex, 0, {
    name: '选择途经点',
    closable: true,
    role: 'waypoint',
    index: currentWaypointCount,
  })
  syncWaypointIndexes()
  selectWaypoint(currentWaypointCount)
}

function removePoint(index: number) {
  if (points.value[index]?.role !== 'waypoint') return
  points.value.splice(index, 1)
  syncWaypointIndexes()
  debouncedCalculateRoute()
}

function formatDistance(distance?: number) {
  if (!distance) return '--'
  return `${distance}m`
}

function formatTime(duration?: number) {
  if (!duration) return '--'
  if (duration < 60) return '<1min'
  return `${Math.round(duration / 60)}min`
}

function isValidRouteStep(step: unknown): step is RouteStep {
  if (!step || typeof step !== 'object') return false

  const candidate = step as Partial<RouteStep>
  return (
    typeof candidate.distance === 'number' &&
    typeof candidate.duration === 'number' &&
    ['walk', 'bike', 'ebike'].includes(String(candidate.vehicle)) &&
    Array.isArray(candidate.nodeIds)
  )
}

function selectOrigin() {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景区', icon: 'none' })
    return
  }

  uni.navigateTo({ url: '/pages/navigation/internal-select?role=origin' })
}

function selectDestination() {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景区', icon: 'none' })
    return
  }

  uni.navigateTo({ url: '/pages/navigation/internal-select?role=destination' })
}

function selectWaypoint(index: number) {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景区', icon: 'none' })
    return
  }

  uni.navigateTo({ url: `/pages/navigation/internal-select?role=waypoint&index=${index}` })
}

function handlePointClick(point: RoutePoint) {
  if (point.role === 'origin') {
    selectOrigin()
    return
  }

  if (point.role === 'destination') {
    selectDestination()
    return
  }

  selectWaypoint(point.index ?? 0)
}

function switchStrategy(strategy: StrategyType) {
  if (strategyType.value === strategy) return
  strategyType.value = strategy
  debouncedCalculateRoute()
}

async function handleAiNavigate(message: string) {
  if (!message.trim()) return

  try {
    uni.showLoading({ title: 'AI 识别中...' })
    const result = await requestAgentNavigate({
      message: message.trim(),
      currentSpotName: selectedSpotName.value || undefined,
    })

    // Update major spot if changed
    if (result.spotName !== selectedSpotName.value) {
      selectedSpotName.value = result.spotName
      uni.setStorageSync('selectedSpot', result.spotName)
      // #ifdef H5 || APP-PLUS
      await loadSpotOsm(result.spotName)
      // #endif
    }

    // Build points array
    const newPoints: RoutePoint[] = []

    // Origin
    if (result.origin) {
      newPoints.push({
        id: result.origin.id,
        name: result.origin.name,
        closable: false,
        role: 'origin',
      })
    } else {
      newPoints.push({ name: '选择起点', closable: false, role: 'origin' })
    }

    // Waypoints
    result.waypoints.forEach((wp, index) => {
      newPoints.push({
        id: wp.id,
        name: wp.name,
        closable: true,
        role: 'waypoint',
        index,
      })
    })

    // Destination
    newPoints.push({
      id: result.destination.id,
      name: result.destination.name,
      closable: false,
      role: 'destination',
    })

    points.value = newPoints
    idToName.value = new Map(
      newPoints.filter((p) => p.id).map((p) => [p.id!, p.name]),
    )

    uni.hideLoading()

    // Auto-calculate route if endpoints are ready
    // #ifdef H5 || APP-PLUS
    if (hasReadyEndpoints()) {
      await calculateRoute()
    }
    // #endif
  } catch (error) {
    uni.hideLoading()
    uni.showModal({
      title: '识别失败',
      content: error instanceof Error ? error.message : '无法识别目的地，请重试',
      showCancel: false,
    })
  }
}

function swapRoute() {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
    debounceTimer = null
  }

  const reversedPoints = [...points.value].reverse().map((point) => ({ ...point }))
  reversedPoints.forEach((point, index) => {
    if (index === 0) {
      point.role = 'origin'
      point.closable = false
      return
    }

    if (index === reversedPoints.length - 1) {
      point.role = 'destination'
      point.closable = false
      return
    }

    point.role = 'waypoint'
    point.closable = true
    point.index = index - 1
  })

  points.value = reversedPoints
  syncWaypointIndexes()

  if (!routeResult.value) return

  routeResult.value = {
    totalDistance: routeResult.value.totalDistance,
    totalDuration: routeResult.value.totalDuration,
    order: [...routeResult.value.order].reverse(),
    segments: [...routeResult.value.segments].reverse().map((segment) => ({
      ...segment,
      nodeIds: [...segment.nodeIds].reverse(),
      steps: [...segment.steps].reverse().map((step) => ({
        ...step,
        nodeIds: [...step.nodeIds].reverse(),
      })),
    })),
  }

  // #ifdef H5 || APP-PLUS
  renderRouteOnMap(routeResult.value)
  // #endif
}

function hasReadyEndpoints() {
  const originPoint = points.value.find((point) => point.role === 'origin')
  const destinationPoint = points.value.find((point) => point.role === 'destination')
  return Boolean(originPoint?.id && destinationPoint?.id)
}

function getSelectedRouteRequest(): RouteRequest | null {
  const originPoint = points.value.find((point) => point.role === 'origin')
  const destinationPoint = points.value.find((point) => point.role === 'destination')

  if (!selectedSpotName.value || !originPoint?.id || !destinationPoint?.id) {
    return null
  }

  const waypoints = points.value
    .filter((point) => point.role === 'waypoint' && point.id)
    .map((point) => point.id!)

  // 去重途经点
  const uniqueWaypoints = [...new Set(waypoints)]

  return {
    spot: selectedSpotName.value,
    origin: originPoint.id,
    destination: destinationPoint.id,
    waypoints: uniqueWaypoints.length > 0 ? uniqueWaypoints : undefined,
    strategy: strategyType.value,
  }
}

function handleSpotSelected(data: { id: number; name: string; role: string; index: number; lat?: number; lon?: number }) {
  const { id, name, role, index, lat, lon } = data
  if (!id || !name || !role) {
    uni.showToast({ title: '数据错误，请重试', icon: 'none' })
    return
  }

  let targetIndex = -1
  if (role === 'origin') {
    targetIndex = points.value.findIndex((point) => point.role === 'origin')
  } else if (role === 'destination') {
    targetIndex = points.value.findIndex((point) => point.role === 'destination')
  } else if (role === 'waypoint') {
    targetIndex = points.value.findIndex((point) => point.role === 'waypoint' && point.index === index)
  }

  if (targetIndex === -1) return

  points.value[targetIndex] = {
    ...points.value[targetIndex],
    id,
    name,
  }

  idToName.value.set(id, name)

  // 存储设施原始坐标（用于标记显示）
  if (lat && lon && lat !== 0 && lon !== 0) {
    customCoords.value.set(id, [lat, lon])
  }

  debouncedCalculateRoute()
}

function debouncedCalculateRoute() {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
  }

  debounceTimer = setTimeout(() => {
    calculateRoute()
  }, 300)
}

async function calculateRoute() {
  // #ifdef H5 || APP-PLUS
  try {
    if (!hasReadyEndpoints()) {
      resetRouteResult()
      return
    }

    const request = getSelectedRouteRequest()
    if (!request) {
      resetRouteResult()
      return
    }

    const validation = validateRouteRequest(request)
    if (!validation.valid) {
      uni.showToast({ title: validation.error, icon: 'none' })
      resetRouteResult()
      return
    }

    uni.showLoading({ title: '计算路径中...' })
    const result = await requestRoute(request)
    if (
      !result ||
      !Array.isArray(result.order) ||
      !Array.isArray(result.segments) ||
      result.order.length < 2 ||
      result.segments.length !== result.order.length - 1 ||
      result.segments.some((segment) => (
        !segment ||
        typeof segment.distance !== 'number' ||
        typeof segment.duration !== 'number' ||
        !['walk', 'mixed'].includes(String(segment.vehicle)) ||
        !Array.isArray(segment.nodeIds) ||
        !Array.isArray(segment.steps) ||
        segment.steps.some((step) => !isValidRouteStep(step))
      ))
    ) {
      throw new Error('璺緞鏁版嵁鏃犳晥')
    }

    routeResult.value = result
    renderRouteOnMap(result)
    uni.hideLoading()
  } catch (error) {
    uni.hideLoading()
    console.error('路径计算失败:', error)

    let errorMessage = '路径计算失败'
    if (error instanceof Error) {
      if (error.message.includes('网络')) {
        errorMessage = '网络连接失败，请检查网络'
      } else if (error.message.includes('超时')) {
        errorMessage = '请求超时，请重试'
      } else if (error.message.includes('无可行路径')) {
        errorMessage = '无法找到可行路径，请调整起点和终点'
      } else {
        errorMessage = error.message
      }
    }

    uni.showToast({
      title: errorMessage,
      icon: 'none',
      duration: 3000,
    })

    resetRouteResult()
  }
  // #endif

  // #ifndef H5 || APP-PLUS
  uni.showToast({ title: '小程序环境暂不支持路径规划', icon: 'none' })
  // #endif
}

async function saveCurrentRouteToTrip() {
  if (savingTrip.value) return
  if (!routeResult.value || !selectedSpotName.value) {
    uni.showToast({ title: '请先规划路线', icon: 'none' })
    return
  }

  const stops = routeResult.value.order
    .map((id, index) => ({
      internalPointId: id,
      internalPointName: idToName.value.get(id) || `地点${id}`,
      displayOrder: index + 1,
    }))
    .filter((stop, index, array) =>
      array.findIndex((item) => item.internalPointId === stop.internalPointId) === index,
    )

  if (!stops.length) {
    uni.showToast({ title: '路线没有可保存的参观点', icon: 'none' })
    return
  }

  savingTrip.value = true
  try {
    const spots = await getAllSpots()
    const spot = spots.find((item) => item.name === selectedSpotName.value)
    if (!spot) {
      throw new Error('当前景区信息不存在')
    }

    const detail = await createTrip({
      title: `${selectedSpotName.value}路线行程`,
      spotId: spot.id,
      spotName: selectedSpotName.value,
      source: 'navigation',
      strategy: strategyType.value,
      totalDistance: routeResult.value.totalDistance,
      totalDuration: routeResult.value.totalDuration,
      stops,
    })

    uni.showToast({ title: '已保存到行程', icon: 'none' })
    setTimeout(() => {
      uni.navigateTo({ url: `/pages/trip/detail?tripId=${detail.id}` })
    }, 200)
  } catch (error) {
    uni.showToast({ title: error instanceof Error ? error.message : '保存失败', icon: 'none' })
  } finally {
    savingTrip.value = false
  }
}

// #ifdef H5 || APP-PLUS
const TIANANMEN: [number, number] = [39.9055, 116.3976]
const DEFAULT_ZOOM = 15

let leafletMap: L.Map | null = null
let osmLayer: L.FeatureGroup | null = null
let routeLayer: L.FeatureGroup | null = null
let locationMarker: L.Marker | null = null
let locationIcon: L.DivIcon | null = null
let isListenerRegistered = false

function clamp(value: number, min: number, max: number) {
  return Math.min(max, Math.max(min, value))
}

function getRouteZoomMetrics(zoom: number) {
  const normalized = clamp((zoom - 15) / 3, -1, 1)
  const markerSize = clamp(6 + normalized * 3, 4.5, 9)
  const borderWidth = clamp(1.1 + normalized * 0.6, 0.8, 1.8)
  const iconSize = markerSize + borderWidth * 2

  return {
    routeWeight: clamp(2 + normalized * 1.1, 1.4, 3.2),
    routeOpacity: clamp(0.62 + Math.max(normalized, 0) * 0.14, 0.58, 0.76),
    markerSize,
    borderWidth,
    iconSize,
    shadowBlur: clamp(2 + normalized * 1.5, 1.5, 3.5),
  }
}

function clearOsmLayer() {
  if (osmLayer && leafletMap) {
    leafletMap.removeLayer(osmLayer)
  }
  osmLayer = null
}

function clearRouteLayer() {
  if (routeLayer && leafletMap) {
    leafletMap.removeLayer(routeLayer)
    routeLayer = null
  }
}

function rerenderMapOverlays() {
  if (!leafletMap) return

  const cachedData = uni.getStorageSync('currentOsmData') as OverpassJson | undefined
  if (cachedData?.elements?.length) {
    clearOsmLayer()
    osmLayer = renderOsm(leafletMap, cachedData)
  }

  if (routeLayer) {
    routeLayer.eachLayer((layer) => {
      if (layer instanceof L.Path) {
        layer.bringToFront()
      }
      if (layer instanceof L.Marker) {
        layer.setZIndexOffset(1000)
      }
    })
  }

  updateRouteLayerStyles()
}

function resetToTiananmen() {
  if (!leafletMap) return
  clearOsmLayer()
  leafletMap.setView(TIANANMEN, DEFAULT_ZOOM)
}

async function loadSpotOsm(name: string) {
  if (!leafletMap) return

  try {
    const osm = await requestSpotOsm(name)
    if (!leafletMap) return

    clearOsmLayer()
    osmLayer = renderOsm(leafletMap, osm)
    uni.setStorageSync('currentOsmData', osm)
    uni.setStorageSync('currentOsmSpotName', name)

    const bounds = osmLayer.getBounds()
    if (bounds.isValid()) {
      const bottomPad = contentAreaHeight.value || 0
      leafletMap.fitBounds(bounds, {
        paddingTopLeft: [24, 120],
        paddingBottomRight: [24, bottomPad + 24],
        maxZoom: 18,
      })
    }
  } catch (error) {
    const cachedData = uni.getStorageSync('currentOsmData') as OverpassJson | undefined
    const cachedSpotName = uni.getStorageSync('currentOsmSpotName')

    if (cachedData?.elements && cachedSpotName === name && leafletMap) {
      try {
        clearOsmLayer()
        osmLayer = renderOsm(leafletMap, cachedData)
        const bounds = osmLayer.getBounds()
        if (bounds.isValid()) {
          const bottomPad = contentAreaHeight.value || 0
          leafletMap.fitBounds(bounds, {
            paddingTopLeft: [24, 120],
            paddingBottomRight: [24, bottomPad + 24],
            maxZoom: 18,
          })
        }
      } catch (cacheError) {
        console.error('缓存 OSM 渲染失败:', cacheError)
      }
    }

    uni.showToast({
      title: error instanceof Error ? error.message : '景点地图加载失败',
      icon: 'none',
    })
  }
}

function initLeafletMap() {
  if (leafletMap) return

  const container = document.getElementById('leaflet-map') as (HTMLElement & { _leaflet_id?: number }) | null
  if (!container) return

  // In uni-app H5, page caching can preserve the DOM node after route switches.
  // Clear Leaflet's internal marker so the container can be safely re-initialized.
  if (container._leaflet_id) {
    container.innerHTML = ''
    delete container._leaflet_id
  }

  leafletMap = L.map(container, {
    zoomControl: false,
    attributionControl: true,
  })

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors',
  }).addTo(leafletMap)

  leafletMap.on('zoomend', rerenderMapOverlays)

  if (selectedSpotName.value) {
    loadSpotOsm(selectedSpotName.value)
  } else {
    resetToTiananmen()
  }
}

// 强制刷新当前景点的地图（用于从景点选择页返回时，即使名称相同也刷新）
function refreshCurrentSpotMap() {
  if (!leafletMap) return
  const name = selectedSpotName.value || uni.getStorageSync('selectedSpot') || ''
  if (name) {
    if (selectedSpotName.value !== name) {
      selectedSpotName.value = name
    } else {
      // 名称相同，手动触发刷新（watch 不会触发）
      osmLayer = null
      loadSpotOsm(name)
    }
  }
}

function tryRegisterListener() {
  if (isListenerRegistered) return
  uni.$on('spotSelected', handleSpotSelected)
  isListenerRegistered = true
}

function isCurrentLocationInsideSelectedSpot(latitude: number, longitude: number) {
  return Boolean(osmLayer?.getBounds().isValid() && osmLayer.getBounds().contains([latitude, longitude]))
}

function upsertLocationMarker(latitude: number, longitude: number) {
  if (!leafletMap) return

  if (locationMarker) {
    leafletMap.removeLayer(locationMarker)
  }

  if (!locationIcon) {
    locationIcon = L.divIcon({
      className: 'location-marker',
      html: '<div style="background:#4285f4;width:16px;height:16px;border-radius:50%;border:3px solid white;box-shadow:0 2px 6px rgba(0,0,0,0.3);"></div>',
      iconSize: [22, 22],
      iconAnchor: [11, 11],
    })
  }

  locationMarker = L.marker([latitude, longitude], { icon: locationIcon })
  locationMarker.addTo(leafletMap)
}

function getOverlayAdjustedCenter(latitude: number, longitude: number, zoom: number) {
  if (!leafletMap) return L.latLng(latitude, longitude)

  const targetPoint = leafletMap.project([latitude, longitude], zoom)
  const overlayOffsetY = Math.max(0, contentAreaHeight.value / 2)
  return leafletMap.unproject(targetPoint.add([0, overlayOffsetY]), zoom)
}

function getRouteStopColor(index: number, total: number) {
  if (index === 0) return '#22c55e'
  if (index === total - 1) return '#ef4444'
  return '#3b82f6'
}

function getRouteStopIconClass(index: number, total: number) {
  if (index === 0) return 'start-marker'
  if (index === total - 1) return 'end-marker'
  return 'waypoint-marker'
}

function createRouteMarkerIcon(color: string, zoomMetrics: ReturnType<typeof getRouteZoomMetrics>, iconClass: string) {
  return L.divIcon({
    className: `custom-marker ${iconClass}`,
    html: `<div style="background:${color};width:${zoomMetrics.markerSize}px;height:${zoomMetrics.markerSize}px;border-radius:50%;border:${zoomMetrics.borderWidth}px solid white;box-shadow:0 1px ${zoomMetrics.shadowBlur}px rgba(0,0,0,0.22);"></div>`,
    iconSize: [zoomMetrics.iconSize, zoomMetrics.iconSize],
    iconAnchor: [zoomMetrics.iconSize / 2, zoomMetrics.iconSize / 2],
  })
}

function updateRouteLayerStyles() {
  if (!leafletMap || !routeLayer) return

  const zoomMetrics = getRouteZoomMetrics(leafletMap.getZoom())
  routeLayer.eachLayer((layer) => {
    if (layer instanceof L.Polyline) {
      layer.setStyle({
        weight: zoomMetrics.routeWeight,
        opacity: zoomMetrics.routeOpacity,
      })
      return
    }

    if (layer instanceof L.Marker) {
      const className = String(layer.options.icon?.options?.className || '')
      let color = '#22c55e'
      let iconClass = 'start-marker'

      if (className.includes('end-marker')) {
        color = '#ef4444'
        iconClass = 'end-marker'
      } else if (className.includes('waypoint-marker')) {
        color = '#3b82f6'
        iconClass = 'waypoint-marker'
      }

      layer.setIcon(createRouteMarkerIcon(color, zoomMetrics, iconClass))
    }
  })
}

function getCurrentLocation() {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景区', icon: 'none' })
    return
  }

  uni.getLocation({
    type: 'wgs84',
    success: (res) => {
      const { latitude, longitude } = res

      if (!leafletMap) return
      if (!isCurrentLocationInsideSelectedSpot(latitude, longitude)) {
        uni.showToast({ title: '您不在选定景区范围内', icon: 'none' })
        return
      }

      upsertLocationMarker(latitude, longitude)
      const nextZoom = Math.max(leafletMap.getZoom(), DEFAULT_ZOOM)
      const adjustedCenter = getOverlayAdjustedCenter(latitude, longitude, nextZoom)
      leafletMap.setView(adjustedCenter, nextZoom)
    },
    fail: (error) => {
      console.error('定位失败:', error)
      uni.showToast({ title: '定位失败，请检查定位权限', icon: 'none' })
    },
  })
}

function renderRouteOnMap(routeResponse: RouteResponse, options: { fitBounds?: boolean } = {}) {
  if (!leafletMap || !routeResponse) return

  try {
    clearRouteLayer()
    routeLayer = L.featureGroup()

    const zoomMetrics = getRouteZoomMetrics(leafletMap.getZoom())
    const osmData = uni.getStorageSync('currentOsmData') as OverpassJson
    if (!osmData || !Array.isArray(osmData.elements)) {
      uni.showToast({ title: '缺少地图数据，请重新选择景点', icon: 'none' })
      return
    }

    const indexes = buildOsmIndexes(osmData)
    const { nodeMap } = indexes
    if (nodeMap.size === 0) {
      uni.showToast({ title: '地图数据无效', icon: 'none' })
      return
    }

    let validSegments = 0
    routeResponse.segments.forEach((segment, index) => {
      const coordinates: [number, number][] = []
      segment.nodeIds.forEach((nodeId) => {
        const coordinate = nodeMap.get(nodeId)
        if (coordinate) {
          coordinates.push(coordinate)
        }
      })

      if (coordinates.length < 2) return

      validSegments += 1
      const polyline = L.polyline(coordinates, {
        color: SEGMENT_COLORS[index % SEGMENT_COLORS.length],
        weight: zoomMetrics.routeWeight,
        opacity: zoomMetrics.routeOpacity,
      })
      routeLayer!.addLayer(polyline)
    })

    if (validSegments === 0) {
      uni.showToast({ title: '路径数据无效', icon: 'none' })
      return
    }

    let validMarkers = 0
    buildOrderMarkers(routeResponse.order, indexes).forEach(({ elementId, index, coordinate }) => {
      // 优先使用自定义坐标（设施原始位置）
      const finalCoordinate = customCoords.value.get(elementId) ?? coordinate
      if (!finalCoordinate) return

      validMarkers += 1
      const color = getRouteStopColor(index, routeResponse.order.length)
      const iconClass = getRouteStopIconClass(index, routeResponse.order.length)
      const pointName = idToName.value.get(elementId) || `点位${index + 1}`
      const marker = L.marker(finalCoordinate, {
        icon: createRouteMarkerIcon(color, zoomMetrics, iconClass),
      })
      marker.setZIndexOffset(1000)
      marker.bindTooltip(pointName, {
        permanent: true,
        direction: 'top',
        offset: [0, -Math.max(14, zoomMetrics.iconSize)],
        className: 'route-stop-label',
      })
      routeLayer!.addLayer(marker)
    })

    if (validMarkers === 0) {
      uni.showToast({ title: '路径节点数据无效', icon: 'none' })
      return
    }

    leafletMap.addLayer(routeLayer)
    routeLayer.eachLayer((layer) => {
      if (layer instanceof L.Path) {
        layer.bringToFront()
      }
    })

    if (options.fitBounds !== false && routeLayer.getBounds().isValid()) {
      const bottomPad = contentAreaHeight.value || 0
      leafletMap.fitBounds(routeLayer.getBounds(), {
        paddingTopLeft: [24, 120],
        paddingBottomRight: [24, bottomPad + 24],
        maxZoom: 18,
      })
    }
  } catch (error) {
    console.error('渲染路径失败:', error)
    uni.showToast({ title: '路径渲染失败', icon: 'none' })
    clearRouteLayer()
  }
}

watch(selectedSpotName, (name) => {
  if (!leafletMap) return
  if (name) {
    loadSpotOsm(name)
  } else {
    resetToTiananmen()
  }
})

// 处理从附近页面传来的导航请求
function handleNavigateToFacility(data: { name: string; category: string; roadNodeId: number; lat?: number; lon?: number }) {
  // 确保景区已加载（同步景区名称，避免 onShow 重置导航选择）
  const storedSpotName = uni.getStorageSync('selectedSpot') || ''
  if (storedSpotName) {
    selectedSpotName.value = storedSpotName
    if (!osmLayer) {
      loadSpotOsm(storedSpotName)
    }
  }

  // 验证 roadNodeId 是否有效
  if (!data.roadNodeId || data.roadNodeId === 0) {
    uni.showToast({ title: '该设施无法导航，未找到附近道路', icon: 'none' })
    return
  }

  // 使用响应式方式更新终点
  const destinationIndex = points.value.findIndex(p => p.role === 'destination')
  if (destinationIndex !== -1) {
    points.value[destinationIndex] = {
      ...points.value[destinationIndex],
      name: data.name,
      id: data.roadNodeId,
    }
  }

  // 更新 idToName 映射，这样地图标记会显示正确的名称
  idToName.value.set(data.roadNodeId, data.name)

  // 存储设施原始坐标（用于标记显示）
  if (data.lat && data.lon) {
    customCoords.value.set(data.roadNodeId, [data.lat, data.lon])
  }

  resetRouteResult()

  // 检查起点是否已设置，如果已设置则自动计算路线
  const originPoint = points.value.find(p => p.role === 'origin')
  if (!originPoint?.id) {
    uni.showToast({ title: `终点已设置为：${data.name}，请选择起点`, icon: 'none' })
  } else {
    uni.showToast({ title: `终点：${data.name}，正在计算路线...`, icon: 'none' })
    // 自动计算路线
    debouncedCalculateRoute()
  }
}

onMounted(() => {
  nextTick(() => {
    initLeafletMap()
    measureBottomStack()
  })
  tryRegisterListener()

  // 监听从附近页面传来的导航事件
  uni.$on('navigateToFacility', handleNavigateToFacility)
  // 监听景点选择页的变更（包括重复选择同一景点）
  uni.$on('spotChanged', refreshCurrentSpotMap)
})

onBeforeUnmount(() => {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
    debounceTimer = null
  }

  if (isListenerRegistered) {
    uni.$off('spotSelected', handleSpotSelected)
    isListenerRegistered = false
  }

  // 移除附近页面导航事件监听
  uni.$off('navigateToFacility', handleNavigateToFacility)
  uni.$off('spotChanged', refreshCurrentSpotMap)

  if (leafletMap) {
    leafletMap.off('zoomend', rerenderMapOverlays)
    if (locationMarker) {
      leafletMap.removeLayer(locationMarker)
    }
    leafletMap.remove()
    leafletMap = null
  }

  const container = document.getElementById('leaflet-map') as (HTMLElement & { _leaflet_id?: number }) | null
  if (container?._leaflet_id) {
    container.innerHTML = ''
    delete container._leaflet_id
  }

  osmLayer = null
  routeLayer = null
  locationMarker = null
  locationIcon = null
})
// #endif

// #ifndef H5 || APP-PLUS
function getCurrentLocation() {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景区', icon: 'none' })
    return
  }
  uni.showToast({ title: '小程序环境暂不支持定位', icon: 'none' })
}
// #endif

onShow(() => {
  const storedSpotName = uni.getStorageSync('selectedSpot') || ''
  const forceMapRefresh = Boolean(uni.getStorageSync('forceNavigationMapRefresh'))
  if (forceMapRefresh) {
    uni.removeStorageSync('forceNavigationMapRefresh')
  }

  if (selectedSpotName.value && storedSpotName !== selectedSpotName.value) {
    resetNavigationSelection()
  }
  selectedSpotName.value = storedSpotName

  // #ifdef H5 || APP-PLUS
  if (!storedSpotName) {
    resetToTiananmen()
  } else if (forceMapRefresh || !osmLayer) {
    loadSpotOsm(storedSpotName)
  }
  tryRegisterListener()
  // #endif

  const pendingSelection = uni.getStorageSync('pendingSpotSelection')
  const pendingTripRoute = normalizePendingTripRoute(uni.getStorageSync('pendingTripRoute'))
  if (pendingTripRoute) {
    uni.removeStorageSync('pendingTripRoute')
    uni.removeStorageSync('pendingSpotSelection')
    applyPendingTripRoute(pendingTripRoute)
  } else if (pendingSelection) {
    uni.removeStorageSync('pendingSpotSelection')
    handleSpotSelected(pendingSelection)
  }

  const navDestination = uni.getStorageSync('navDestination')
  const pendingNavigationDestination = normalizeNavigationDestination(navDestination)
  if (pendingNavigationDestination) {
    uni.removeStorageSync('navDestination')
    points.value = applyNavigationDestinationToPoints(points.value, pendingNavigationDestination)
    resetRouteResult()
    uni.showToast({ title: `终点：${pendingNavigationDestination.name}`, icon: 'none' })
  } else if (navDestination) {
    uni.removeStorageSync('navDestination')
  }

  nextTick(() => {
    measureBottomStack()
  })
})
</script>

<style scoped>
.page {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
  background: var(--nav-page-bg);
}

.map-area {
  position: relative;
  flex: 0 0 auto;
  min-height: 0;
  overflow: hidden;
  background: var(--nav-map-bg);
}

.map-area::after {
  content: '';
  position: absolute;
  inset: 0;
  background: var(--nav-map-overlay);
  pointer-events: none;
  z-index: 1;
}

.map-texture {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(26deg, rgba(236, 185, 88, 0.52) 2rpx, transparent 2rpx) 0 0 / 180rpx 96rpx,
    linear-gradient(90deg, rgba(224, 169, 74, 0.46) 2rpx, transparent 2rpx) 0 0 / 120rpx 132rpx,
    linear-gradient(0deg, rgba(88, 154, 106, 0.22) 2rpx, transparent 2rpx) 0 0 / 148rpx 148rpx,
    var(--nav-map-texture-base);
}

.leaflet-map {
  position: absolute;
  inset: 0;
  z-index: 0;
  background: var(--nav-leaflet-bg);
}

.leaflet-map :deep(.leaflet-tile-pane) {
  filter: var(--app-map-filter);
}

.floating-radar-btn {
  position: absolute;
  right: 28rpx;
  width: 78rpx;
  height: 78rpx;
  border-radius: 24rpx;
  background: var(--nav-radar-bg);
  border: 1rpx solid var(--nav-radar-border);
  backdrop-filter: blur(18rpx);
  box-shadow: var(--nav-radar-shadow);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 120;
}

.radar-icon {
  position: relative;
  width: 30rpx;
  height: 30rpx;
  display: block;
  font-size: 0;
  color: transparent;
  border: 2rpx solid var(--nav-radar-accent);
  border-radius: 50%;
  box-sizing: border-box;
  box-shadow: inset 0 0 0 6rpx var(--nav-radar-bg), inset 0 0 0 8rpx var(--nav-radar-accent);
  background: radial-gradient(circle, var(--nav-radar-accent) 0 3rpx, transparent 3rpx);
}

.radar-icon::before,
.radar-icon::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  background: var(--nav-radar-accent);
  transform: translate(-50%, -50%);
}

.radar-icon::before {
  width: 30rpx;
  height: 2rpx;
}

.radar-icon::after {
  width: 2rpx;
  height: 30rpx;
}

.content-area {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 100;
  min-height: 0;
  max-height: calc(100vh - 180rpx);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
  padding: 0 28rpx 28rpx;
  box-sizing: border-box;
  border-radius: 40rpx 40rpx 0 0;
  background: var(--nav-content-bg);
  box-shadow: var(--nav-content-shadow);
  transition: height 0.15s ease-out;
}

.drag-handle {
  width: 100%;
  height: 54rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 10rpx 0 6rpx;
}

.drag-bar {
  width: 88rpx;
  height: 10rpx;
  border-radius: 999rpx;
  background: var(--nav-drag-bar);
}

.content-scroll-wrap {
  flex: 1 1 auto;
  min-height: 0;
  overflow: hidden;
}

.content-scroll {
  height: 100%;
}

.content-scroll-inner {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  min-height: 100%;
}

.save-trip-card {
  min-height: 104rpx;
  padding: 20rpx 22rpx;
  border-radius: 24rpx;
  background: var(--nav-trip-card-bg);
  box-shadow: var(--nav-trip-card-shadow);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.save-trip-copy {
  flex: 1;
  min-width: 0;
}

.save-trip-title {
  display: block;
  font-size: 28rpx;
  font-weight: 700;
  color: var(--nav-title);
}

.save-trip-desc {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  color: var(--nav-muted);
  line-height: 1.35;
}

.save-trip-action {
  width: 104rpx;
  height: 58rpx;
  border-radius: 16rpx;
  background: var(--nav-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24rpx;
  font-weight: 700;
  color: #ffffff;
  flex-shrink: 0;
}

:deep(.route-stop-label) {
  background: var(--nav-label-bg);
  border: 1px solid var(--nav-label-border);
  border-radius: 999px;
  box-shadow: var(--nav-label-shadow);
  color: var(--nav-label-text);
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
}

:deep(.route-stop-label::before) {
  border-top-color: var(--nav-label-bg);
}
</style>
