<template>
  <view class="page">
    <view class="map-area">
      <!-- #ifdef H5 || APP-PLUS -->
      <view id="indoor-leaflet-map" class="leaflet-map"></view>
      <!-- #endif -->
      <!-- #ifndef H5 || APP-PLUS -->
      <view class="map-texture"></view>
      <!-- #endif -->

      <NavigationSceneSwitch
        active="indoor"
        @change-scene="handleSceneChange"
        @profile-click="goPage('/pages/profile/index')"
      />

      <view v-if="floors.length" class="floor-nav">
        <view
          v-for="floor in floors"
          :key="floor"
          class="floor-item"
          :class="{ active: floor === currentFloor }"
          @click="selectFloor(floor)"
        >
          <text class="floor-text">{{ floor }}</text>
        </view>
      </view>

      <view class="building-chip">
        <text class="building-label">室内楼宇</text>
        <text class="building-name">{{ buildingName }}</text>
      </view>

      <view class="map-info-panel">
        <view class="map-info-main">
          <text class="map-info-floor">{{ currentFloor || '--' }}</text>
          <text class="map-info-copy">{{ activeFloorStats.nodeCount }} 个点位 · {{ activeFloorStats.edgeCount }} 条通道</text>
        </view>
        <view class="map-legend">
          <view class="legend-item">
            <view class="legend-dot legend-dot-room"></view>
            <text class="legend-text">点位</text>
          </view>
          <view class="legend-item">
            <view class="legend-dot legend-dot-elevator"></view>
            <text class="legend-text">电梯/换层</text>
          </view>
          <view class="legend-item">
            <view class="legend-line"></view>
            <text class="legend-text">路线</text>
          </view>
        </view>
      </view>
    </view>

    <view class="content-area">
      <view class="planner-card">
        <view class="planner-head">
          <view class="planner-title-wrap">
            <text class="planner-title">室内导航</text>
            <text class="planner-sub">
              {{ selectedSpotName || '默认室内建筑' }}
            </text>
          </view>
          <view class="planner-refresh" @click="reloadIndoorData">
            <text class="planner-refresh-text">刷新</text>
          </view>
        </view>

        <view class="route-shell">
          <view class="route-track"></view>
          <view
            v-for="(point, index) in points"
            :key="point.role + '-' + (point.index ?? index)"
            class="route-row"
            @click="selectPoint(point)"
          >
            <view class="route-badge" :class="`route-badge-${point.role}`">
              <text class="route-badge-text">{{ point.role === 'origin' ? '起' : point.role === 'destination' ? '终' : '途' }}</text>
            </view>
            <view class="route-content">
              <text class="route-name">{{ point.name }}</text>
              <text v-if="point.floor" class="route-floor">{{ point.floor }}</text>
            </view>
            <text
              v-if="point.closable"
              class="route-remove"
              @click.stop="removePoint(index)"
            >
              ×
            </text>
          </view>

          <view class="route-actions">
            <view class="route-action route-action-ghost" @click="addPoint">
              <image class="route-action-icon" src="/static/icons/plus.svg" mode="aspectFit" />
              <text class="route-action-text">途经点</text>
            </view>
            <view class="route-action route-action-solid" @click="swapRoute">
              <text class="route-swap-icon">⇅</text>
              <text class="route-action-text route-action-text-solid">反转路线</text>
            </view>
          </view>
        </view>

        <view class="strategy-grid">
          <view
            v-for="item in strategyItems"
            :key="item.key"
            class="strategy-card"
            :class="{ active: strategyType === item.key }"
            @click="switchStrategy(item.key)"
          >
            <text class="strategy-label">{{ item.label }}</text>
            <text class="strategy-note">{{ item.note }}</text>
          </view>
        </view>
      </view>

      <OutdoorRouteSummary
        :distance="formatDistance(routeResult?.totalDistance)"
        :duration="formatDuration(routeResult?.totalDuration)"
      />

      <OutdoorPathList :items="pathList" />
    </view>

    <NavigationBottomDock
      active-key="navigation"
      :tabs="navigationTabs"
      @tab-click="goTab"
    />
  </view>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, ref, shallowRef, watch } from 'vue'
import { onBackPress, onShow } from '@dcloudio/uni-app'
import NavigationBottomDock from '../../components/navigation/NavigationBottomDock.vue'
import NavigationSceneSwitch from '../../components/navigation/NavigationSceneSwitch.vue'
import OutdoorPathList from '../../components/navigation/OutdoorPathList.vue'
import OutdoorRouteSummary from '../../components/navigation/OutdoorRouteSummary.vue'
import type { NavigationScene, NavigationTabItem, PathListItem, RoutePoint } from '../../components/navigation/navigation.types'
import {
  requestIndoorBuildings,
  requestIndoorMap,
  requestIndoorRoute,
  validateIndoorRouteRequest,
  type IndoorBuilding,
  type IndoorMap,
  type IndoorRouteResponse,
  type IndoorStrategyType,
} from '../../utils/indoor-api'
import { buildIndoorIndexes, formatIndoorStepName, renderIndoorFloor } from '../../utils/indoor-render.ts'

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
// #endif

interface IndoorRoutePoint extends RoutePoint {
  floor?: string
  type?: string
}

const DEFAULT_BUILDING_ID = 'default'
const MAX_WAYPOINTS = 5
const DEFAULT_CENTER: [number, number] = [39.924045, 116.518429]
const FLOOR_COLORS = ['#2f6fed', '#f97316', '#10b981', '#8b5cf6', '#ef4444']

const selectedSpotName = shallowRef('')
const buildingId = shallowRef(DEFAULT_BUILDING_ID)
const buildingName = shallowRef('默认室内建筑')
const strategyType = shallowRef<IndoorStrategyType>('distance')
const currentFloor = shallowRef('')
const availableBuildings = ref<IndoorBuilding[]>([])
const indoorMap = ref<IndoorMap | null>(null)
const routeResult = ref<IndoorRouteResponse | null>(null)
const isLoading = shallowRef(false)

const points = ref<IndoorRoutePoint[]>([
  { name: '选择起点', closable: false, role: 'origin' },
  { name: '选择终点', closable: false, role: 'destination' },
])

const navigationTabs: NavigationTabItem[] = [
  { key: 'home', label: '首页', icon: '/static/icons/home.svg', url: '/pages/index/index' },
  { key: 'navigation', label: '导航', icon: '/static/icons/nav-active.svg', activeIcon: '/static/icons/nav-active.svg', url: '/pages/navigation/outdoor' },
  { key: 'trip', label: '我的行程', icon: '/static/icons/trip.svg', url: '/pages/trip/index' },
  { key: 'discovery', label: '发现', icon: '/static/icons/location.svg', url: '/pages/diary/index' },
]

const strategyItems: Array<{ key: IndoorStrategyType; label: string; note: string }> = [
  { key: 'distance', label: '最短距离', note: '按距离规划' },
  { key: 'time', label: '最短时间', note: '按耗时规划' },
  { key: 'transport', label: '交通工具', note: '按步行时间' },
]

const floors = computed(() => indoorMap.value?.floors || [])

const activeFloorStats = computed(() => {
  if (!indoorMap.value || !currentFloor.value) {
    return { nodeCount: 0, edgeCount: 0 }
  }
  const indexes = buildIndoorIndexes(indoorMap.value)
  return {
    nodeCount: indoorMap.value.nodes.filter((node) => node.floor === currentFloor.value).length,
    edgeCount: indoorMap.value.edges.filter((edge) => {
      const start = indexes.nodeMap.get(edge.startNode)
      const end = indexes.nodeMap.get(edge.endNode)
      return Boolean(start && end && (start.floor === currentFloor.value || end.floor === currentFloor.value))
    }).length,
  }
})

const pathList = computed<PathListItem[]>(() => {
  if (!routeResult.value || !indoorMap.value) return []

  const indexes = buildIndoorIndexes(indoorMap.value)
  const items: PathListItem[] = []

  routeResult.value.segments.forEach((segment, segmentIndex) => {
    segment.steps.forEach((step, stepIndex) => {
      items.push({
        idx: items.length + 1,
        name: formatIndoorStepName(step, indexes),
        meta: `${step.fromFloor} -> ${step.toFloor} · ${step.distance}m · ${formatDuration(step.duration)}`,
        color: step.type === 'elevator' ? '#8b5cf6' : FLOOR_COLORS[segmentIndex % FLOOR_COLORS.length],
        details: step.type === 'elevator'
          ? [{
              key: `${segmentIndex}-${stepIndex}`,
              name: '跨楼层切换',
              meta: '电梯换层',
            }]
          : undefined,
      })
    })
  })

  return items
})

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

function formatDistance(distance?: number) {
  if (typeof distance !== 'number') return '--'
  return `${distance}m`
}

function formatDuration(duration?: number) {
  if (typeof duration !== 'number') return '--'
  if (duration <= 0) return '0min'
  if (duration < 60) return '<1min'
  return `${Math.round(duration / 60)}min`
}

function escapeHtml(value: string) {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

function goPage(url: string) {
  uni.navigateTo({ url })
}

function goTab(url: string) {
  uni.switchTab({ url })
}

function handleSceneChange(scene: NavigationScene) {
  if (scene === 'outdoor') {
    const pages = getCurrentPages()
    if (pages.length > 1) {
      uni.navigateBack({ delta: 1 })
    } else {
      uni.switchTab({ url: '/pages/navigation/outdoor' })
    }
  }
}

function selectFloor(floor: string) {
  currentFloor.value = floor
}

function resetRouteResult() {
  routeResult.value = null
}

function buildRouteRequest() {
  const origin = points.value.find((point) => point.role === 'origin')
  const destination = points.value.find((point) => point.role === 'destination')
  const waypoints = points.value
    .filter((point) => point.role === 'waypoint' && typeof point.id === 'number')
    .map((point) => point.id as number)

  return {
    buildingId: buildingId.value,
    origin: origin?.id,
    destination: destination?.id,
    waypoints,
    strategy: strategyType.value,
  }
}

async function calculateRoute() {
  const request = buildRouteRequest()
  const validation = validateIndoorRouteRequest({
    buildingId: request.buildingId,
    origin: request.origin as number,
    destination: request.destination as number,
    waypoints: request.waypoints,
    strategy: request.strategy,
  })

  if (typeof request.origin !== 'number' || typeof request.destination !== 'number') {
    resetRouteResult()
    return
  }

  if (!validation.valid) {
    resetRouteResult()
    uni.showToast({ title: validation.error || '参数错误', icon: 'none' })
    return
  }

  try {
    isLoading.value = true
    routeResult.value = await requestIndoorRoute({
      buildingId: request.buildingId,
      origin: request.origin,
      destination: request.destination,
      waypoints: request.waypoints,
      strategy: request.strategy,
    })
    const startFloor = points.value.find((point) => point.role === 'origin')?.floor
    if (startFloor) {
      currentFloor.value = startFloor
    }
  } catch (error) {
    console.error('室内路线计算失败:', error)
    resetRouteResult()
    uni.showToast({
      title: error instanceof Error ? error.message : '室内路线计算失败',
      icon: 'none',
    })
  } finally {
    isLoading.value = false
  }
}

function switchStrategy(nextStrategy: IndoorStrategyType) {
  if (strategyType.value === nextStrategy) return
  strategyType.value = nextStrategy
  calculateRoute()
}

function addPoint() {
  const currentWaypointCount = points.value.filter((point) => point.role === 'waypoint').length
  if (currentWaypointCount >= MAX_WAYPOINTS) {
    uni.showToast({ title: '最多添加 5 个途经点', icon: 'none' })
    return
  }

  points.value.splice(points.value.length - 1, 0, {
    name: '选择途经点',
    closable: true,
    role: 'waypoint',
    index: currentWaypointCount,
  })
  syncWaypointIndexes()
}

function removePoint(index: number) {
  if (points.value[index]?.role !== 'waypoint') return
  points.value.splice(index, 1)
  syncWaypointIndexes()
  calculateRoute()
}

function selectPoint(point: IndoorRoutePoint) {
  if (!indoorMap.value) {
    uni.showToast({ title: '室内地图尚未加载完成', icon: 'none' })
    return
  }

  const query = [
    `role=${point.role}`,
    `buildingId=${encodeURIComponent(buildingId.value)}`,
  ]
  if (typeof point.index === 'number') {
    query.push(`index=${point.index}`)
  }
  if (currentFloor.value) {
    query.push(`floor=${encodeURIComponent(currentFloor.value)}`)
  }

  uni.navigateTo({ url: `/pages/navigation/indoor-select?${query.join('&')}` })
}

function swapRoute() {
  const origin = points.value.find((point) => point.role === 'origin')
  const destination = points.value.find((point) => point.role === 'destination')
  const waypoints = points.value.filter((point) => point.role === 'waypoint').reverse()

  if (!origin || !destination) return

  points.value = [
    { ...destination, role: 'origin', closable: false },
    ...waypoints.map((point) => ({ ...point, role: 'waypoint' as const, closable: true })),
    { ...origin, role: 'destination', closable: false },
  ]
  syncWaypointIndexes()
  calculateRoute()
}

function applySelectedNode(selection: Record<string, unknown>) {
  const role = selection.role
  const id = selection.id
  const name = selection.name
  const floor = selection.floor
  const type = selection.type
  const index = selection.index

  if (
    (role !== 'origin' && role !== 'destination' && role !== 'waypoint') ||
    typeof id !== 'number' ||
    typeof name !== 'string'
  ) {
    return
  }

  if (role === 'origin' || role === 'destination') {
    const target = points.value.find((point) => point.role === role)
    if (target) {
      target.id = id
      target.name = name
      target.floor = typeof floor === 'string' ? floor : undefined
      target.type = typeof type === 'string' ? type : undefined
    }
  } else {
    const waypoint = points.value.find((point) => point.role === 'waypoint' && point.index === index)
    if (waypoint) {
      waypoint.id = id
      waypoint.name = name
      waypoint.floor = typeof floor === 'string' ? floor : undefined
      waypoint.type = typeof type === 'string' ? type : undefined
    }
  }

  const selectedFloor = typeof floor === 'string' ? floor : ''
  if (selectedFloor) {
    currentFloor.value = selectedFloor
  }
  calculateRoute()
}

async function reloadIndoorData() {
  try {
    isLoading.value = true
    availableBuildings.value = await requestIndoorBuildings()
    const matchedBuilding = availableBuildings.value.find((item) => item.id === buildingId.value) || availableBuildings.value[0]
    if (matchedBuilding) {
      buildingId.value = matchedBuilding.id
      buildingName.value = matchedBuilding.name
    }
    indoorMap.value = await requestIndoorMap(buildingId.value)
    if (!currentFloor.value || !floors.value.includes(currentFloor.value)) {
      currentFloor.value = indoorMap.value.floors[0] || ''
    }
  } catch (error) {
    console.error('加载室内地图失败:', error)
    uni.showToast({
      title: error instanceof Error ? error.message : '加载室内地图失败',
      icon: 'none',
    })
  } finally {
    isLoading.value = false
  }
}

// #ifdef H5 || APP-PLUS
let leafletMap: L.Map | null = null
let indoorLayer: L.FeatureGroup | null = null
let selectedLayer: L.FeatureGroup | null = null

function clearIndoorLayers() {
  if (leafletMap && indoorLayer) {
    leafletMap.removeLayer(indoorLayer)
  }
  if (leafletMap && selectedLayer) {
    leafletMap.removeLayer(selectedLayer)
  }
  indoorLayer = null
  selectedLayer = null
}

function renderSelectedNodes() {
  if (!leafletMap || !indoorMap.value || !currentFloor.value) return

  const indexes = buildIndoorIndexes(indoorMap.value)
  const group = L.featureGroup()

  points.value
    .filter((point) => typeof point.id === 'number')
    .forEach((point) => {
      const node = indexes.nodeMap.get(point.id as number)
      if (!node || node.floor !== currentFloor.value) return

      const color = point.role === 'origin'
        ? '#16a34a'
        : point.role === 'destination'
          ? '#ef4444'
          : '#f59e0b'

      L.circleMarker([node.lat, node.lon], {
        radius: 10,
        color,
        fillColor: '#ffffff',
        fillOpacity: 1,
        weight: 3,
      }).bindTooltip(`${point.role === 'origin' ? '起点' : point.role === 'destination' ? '终点' : '途经点'}: ${node.name}`).addTo(group)
      L.marker([node.lat, node.lon], {
        interactive: false,
        icon: L.divIcon({
          className: 'indoor-selected-label-anchor',
          html: `<span class="indoor-selected-label">${point.role === 'origin' ? '起点' : point.role === 'destination' ? '终点' : '途经'} · ${escapeHtml(node.name)}</span>`,
          iconSize: [1, 1],
          iconAnchor: [-10, 42],
        }),
      }).addTo(group)
    })

  selectedLayer = group
  group.addTo(leafletMap)
}

function renderIndoorMapView() {
  if (!leafletMap || !indoorMap.value || !currentFloor.value) return

  clearIndoorLayers()
  indoorLayer = renderIndoorFloor(L, leafletMap, indoorMap.value, currentFloor.value, routeResult.value)
  renderSelectedNodes()

  const activeNodes = indoorMap.value.nodes.filter((node) => node.floor === currentFloor.value)
  if (activeNodes.length) {
    const bounds = L.latLngBounds(activeNodes.map((node) => [node.lat, node.lon] as [number, number]))
    if (bounds.isValid()) {
      leafletMap.fitBounds(bounds, { padding: [24, 24], maxZoom: 20 })
    }
  }
}

function initLeafletMap() {
  if (leafletMap) return

  leafletMap = L.map('indoor-leaflet-map', {
    zoomControl: false,
    attributionControl: false,
    preferCanvas: true,
    zoomSnap: 0.25,
  })
  L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
    maxZoom: 20,
    opacity: 0.72,
  }).addTo(leafletMap)
  leafletMap.setView(DEFAULT_CENTER, 19)
}
// #endif

watch(
  () => [indoorMap.value, currentFloor.value, routeResult.value],
  () => {
    // #ifdef H5 || APP-PLUS
    nextTick(() => {
      renderIndoorMapView()
    })
    // #endif
  },
)

onMounted(() => {
  // #ifdef H5 || APP-PLUS
  nextTick(() => {
    initLeafletMap()
  })
  // #endif
})

onBeforeUnmount(() => {
  // #ifdef H5 || APP-PLUS
  clearIndoorLayers()
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
  }
  // #endif
})

onShow(() => {
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
  reloadIndoorData()

  const pendingSelection = uni.getStorageSync('pendingIndoorNodeSelection')
  if (pendingSelection) {
    uni.removeStorageSync('pendingIndoorNodeSelection')
    applySelectedNode(pendingSelection)
  }
})

onBackPress(() => {
  if (getCurrentPages().length <= 1) {
    uni.switchTab({ url: '/pages/navigation/outdoor' })
    return true
  }
  return false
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
  background: linear-gradient(180deg, #dfe9f7 0%, #edf2fb 48%, #f5f8fd 100%);
}

.map-area {
  position: relative;
  flex: 0 0 48%;
  min-height: 420rpx;
  overflow: hidden;
  background:
    linear-gradient(180deg, rgba(244, 248, 252, 0.6), rgba(229, 237, 247, 0.4)),
    #e8eef5;
}

.leaflet-map {
  position: absolute;
  inset: 0;
  z-index: 0;
  background: #e8eef5;
}

.map-texture {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(26deg, rgba(236, 185, 88, 0.52) 2rpx, transparent 2rpx) 0 0 / 180rpx 96rpx,
    linear-gradient(90deg, rgba(224, 169, 74, 0.46) 2rpx, transparent 2rpx) 0 0 / 120rpx 132rpx,
    linear-gradient(0deg, rgba(88, 154, 106, 0.22) 2rpx, transparent 2rpx) 0 0 / 148rpx 148rpx,
    #dfe7dc;
}

.building-chip {
  position: absolute;
  left: 32rpx;
  bottom: 26rpx;
  z-index: 3;
  min-width: 180rpx;
  padding: 18rpx 22rpx;
  border-radius: 24rpx;
  background: rgba(255, 255, 255, 0.88);
  border: 1rpx solid rgba(232, 238, 245, 0.92);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 18rpx 32rpx rgba(39, 88, 171, 0.12);
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.building-label {
  font-size: 20rpx;
  color: #8090a0;
  line-height: 1;
}

.building-name {
  font-size: 28rpx;
  color: #19324f;
  line-height: 1.2;
  font-weight: 700;
}

.map-info-panel {
  position: absolute;
  right: 28rpx;
  bottom: 26rpx;
  z-index: 3;
  width: 360rpx;
  max-width: calc(100% - 340rpx);
  padding: 18rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.9);
  border: 1rpx solid rgba(232, 238, 245, 0.92);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 18rpx 32rpx rgba(39, 88, 171, 0.12);
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  box-sizing: border-box;
}

.map-info-main {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12rpx;
}

.map-info-floor {
  font-size: 34rpx;
  line-height: 1;
  color: #1d3557;
  font-weight: 800;
}

.map-info-copy {
  min-width: 0;
  font-size: 20rpx;
  line-height: 1.2;
  color: #64748b;
  text-align: right;
}

.map-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx 16rpx;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.legend-dot {
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  border: 4rpx solid #ffffff;
  box-shadow: 0 4rpx 10rpx rgba(30, 41, 59, 0.16);
}

.legend-dot-room {
  background: #2563eb;
}

.legend-dot-elevator {
  background: #7c3aed;
}

.legend-line {
  width: 34rpx;
  height: 8rpx;
  border-radius: 999rpx;
  background: #ef4444;
  box-shadow: 0 0 0 4rpx rgba(239, 68, 68, 0.14);
}

.legend-text {
  font-size: 20rpx;
  line-height: 1;
  color: #53657c;
}

.floor-nav {
  position: absolute;
  right: 28rpx;
  top: 50%;
  transform: translateY(-50%);
  z-index: 3;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
  padding: 10rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.88);
  border: 1rpx solid rgba(232, 238, 245, 0.92);
  backdrop-filter: blur(18rpx);
  box-shadow: 0 18rpx 32rpx rgba(39, 88, 171, 0.12);
}

.floor-item {
  width: 74rpx;
  height: 56rpx;
  border-radius: 16rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.floor-item.active {
  background: linear-gradient(135deg, #2f6fed, #4f8dff);
}

.floor-text {
  font-size: 24rpx;
  color: #5a7089;
  font-weight: 700;
}

.floor-item.active .floor-text {
  color: #ffffff;
}

.content-area {
  flex: 1;
  min-height: 0;
  padding: 20rpx 28rpx calc(250rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  box-sizing: border-box;
  overflow-y: auto;
}

.planner-card {
  display: flex;
  flex-direction: column;
  gap: 18rpx;
  padding: 24rpx;
  border-radius: 32rpx;
  background: linear-gradient(180deg, rgba(250, 252, 255, 0.98), rgba(244, 248, 255, 0.98));
  border: 1rpx solid rgba(216, 225, 243, 0.95);
  box-shadow: 0 18rpx 34rpx rgba(44, 94, 182, 0.08);
}

.planner-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.planner-title-wrap {
  min-width: 0;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.planner-title {
  font-size: 32rpx;
  color: #213a5b;
  font-weight: 800;
  line-height: 1.1;
}

.planner-sub {
  font-size: 22rpx;
  color: #7d8b83;
  line-height: 1.3;
}

.planner-refresh {
  flex-shrink: 0;
  min-width: 112rpx;
  height: 56rpx;
  padding: 0 20rpx;
  border-radius: 999rpx;
  background: linear-gradient(135deg, #2f6fed, #4f8dff);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 12rpx 24rpx rgba(47, 111, 237, 0.22);
  box-sizing: border-box;
}

.planner-refresh-text {
  font-size: 22rpx;
  color: #ffffff;
  font-weight: 700;
}

.route-shell {
  position: relative;
  padding: 16rpx;
  border-radius: 28rpx;
  background: linear-gradient(180deg, rgba(238, 243, 252, 0.9), rgba(247, 249, 255, 0.96));
  border: 1rpx solid rgba(222, 230, 246, 0.92);
}

.route-track {
  position: absolute;
  left: 42rpx;
  top: 48rpx;
  bottom: 110rpx;
  width: 2rpx;
  background: repeating-linear-gradient(
    to bottom,
    rgba(113, 147, 197, 0.48) 0,
    rgba(113, 147, 197, 0.48) 14rpx,
    transparent 14rpx,
    transparent 26rpx
  );
}

.route-row {
  position: relative;
  display: flex;
  align-items: center;
  gap: 18rpx;
  min-height: 92rpx;
  padding: 0 8rpx;
}

.route-badge {
  position: relative;
  z-index: 1;
  width: 38rpx;
  height: 38rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border: 4rpx solid rgba(255, 255, 255, 0.96);
  box-shadow: 0 8rpx 18rpx rgba(35, 58, 48, 0.12);
}

.route-badge-origin {
  background: #2f9e62;
}

.route-badge-destination {
  background: #e7634f;
}

.route-badge-waypoint {
  background: #f59e0b;
}

.route-badge-text {
  font-size: 18rpx;
  line-height: 1;
  color: #ffffff;
  font-weight: 700;
}

.route-content {
  flex: 1;
  min-width: 0;
  min-height: 84rpx;
  padding: 14rpx 20rpx;
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.88);
  border: 1rpx solid rgba(223, 231, 244, 0.95);
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 6rpx;
}

.route-name {
  font-size: 28rpx;
  line-height: 1.3;
  color: #20332a;
  font-weight: 600;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.route-floor {
  font-size: 20rpx;
  color: #8190a2;
  line-height: 1;
}

.route-remove {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #86948c;
  font-size: 30rpx;
  line-height: 1;
  flex-shrink: 0;
}

.route-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14rpx;
  margin-top: 10rpx;
}

.route-action {
  height: 76rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
}

.route-action-ghost {
  background: rgba(255, 255, 255, 0.9);
  border: 1rpx dashed rgba(72, 129, 224, 0.42);
}

.route-action-solid {
  background: linear-gradient(135deg, rgba(231, 240, 255, 0.98), rgba(224, 236, 255, 0.98));
  border: 1rpx solid rgba(194, 212, 247, 0.88);
}

.route-action-icon {
  width: 28rpx;
  height: 28rpx;
}

.route-swap-icon {
  font-size: 28rpx;
  line-height: 1;
  color: #3259a6;
  font-weight: 700;
}

.route-action-text {
  font-size: 24rpx;
  line-height: 1;
  color: #3259a6;
  font-weight: 600;
}

.route-action-text-solid {
  color: #2f5dc3;
}

.strategy-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12rpx;
}

.strategy-card {
  min-height: 110rpx;
  padding: 18rpx 16rpx;
  border-radius: 24rpx;
  background: rgba(245, 249, 255, 0.92);
  border: 1rpx solid rgba(221, 229, 245, 0.98);
  display: flex;
  flex-direction: column;
  justify-content: center;
  gap: 10rpx;
  box-sizing: border-box;
}

.strategy-card.active {
  background: linear-gradient(180deg, rgba(47, 111, 237, 0.96), rgba(81, 140, 255, 0.96));
  border-color: transparent;
  box-shadow: 0 14rpx 24rpx rgba(47, 111, 237, 0.2);
}

.strategy-label {
  font-size: 26rpx;
  line-height: 1.1;
  color: #2f4f8f;
  font-weight: 700;
}

.strategy-note {
  font-size: 20rpx;
  line-height: 1.2;
  color: #7c89a6;
}

.strategy-card.active .strategy-label,
.strategy-card.active .strategy-note {
  color: #f5fbf7;
}

:deep(.indoor-node-label-anchor),
:deep(.indoor-route-chip-anchor),
:deep(.indoor-selected-label-anchor) {
  background: transparent;
  border: none;
}

:deep(.indoor-node-label) {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  max-width: 128px;
  padding: 4px 8px 4px 5px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.95);
  border: 1px solid rgba(190, 203, 221, 0.88);
  box-shadow: 0 7px 16px rgba(30, 41, 59, 0.13);
  color: #1f2937;
  font-size: 11px;
  line-height: 1.1;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  pointer-events: none;
}

:deep(.indoor-node-label b) {
  display: inline-flex;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: #ffffff;
  font-size: 10px;
  font-weight: 700;
}

:deep(.indoor-label-room b) {
  background: #2563eb;
}

:deep(.indoor-label-elevator b) {
  background: #7c3aed;
}

:deep(.indoor-label-entry b) {
  background: #059669;
}

:deep(.indoor-label-service b) {
  background: #0284c7;
}

:deep(.indoor-label-stair b) {
  background: #ea580c;
}

:deep(.indoor-route-chip) {
  display: inline-flex;
  align-items: center;
  padding: 4px 9px;
  border-radius: 999px;
  background: #dc2626;
  color: #ffffff;
  font-size: 11px;
  line-height: 1;
  font-weight: 700;
  box-shadow: 0 8px 18px rgba(220, 38, 38, 0.26);
  pointer-events: none;
}

:deep(.indoor-selected-label) {
  display: inline-flex;
  align-items: center;
  max-width: 148px;
  padding: 5px 9px;
  border-radius: 999px;
  background: rgba(17, 24, 39, 0.92);
  color: #ffffff;
  font-size: 11px;
  line-height: 1;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  box-shadow: 0 10px 20px rgba(15, 23, 42, 0.24);
  pointer-events: none;
}

@media (max-width: 430px) {
  .map-info-panel {
    left: 32rpx;
    right: auto;
    bottom: 132rpx;
    width: auto;
    max-width: calc(100% - 64rpx);
  }
}
</style>
