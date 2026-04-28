<template>
  <view class="page">
    <view class="map-area" :style="mapAreaStyle">
      <!-- #ifdef H5 || APP-PLUS -->
      <view id="leaflet-map" class="leaflet-map"></view>
      <!-- #endif -->
      <!-- #ifndef H5 || APP-PLUS -->
      <view class="map-texture"></view>
      <!-- #endif -->

      <view class="scene-switch">
        <view class="scene-item active"><text class="scene-text active-text">室外</text></view>
        <view class="scene-item" @click="goPage('/pages/navigation/indoor')"><text class="scene-text">室内</text></view>
      </view>
      <view class="avatar" @click="goPage('/pages/profile/index')"></view>
      <view class="radar-btn" @click="getCurrentLocation"><text class="radar-icon">⌖</text></view>
    </view>

    <view class="floating-radar-btn" :style="{ bottom: floatingRadarBottom + 'px' }" @click="getCurrentLocation"><text class="radar-icon">⌖</text></view>

    <view class="content-area" :style="contentAreaStyle">
      <!-- 拖动指示器 -->
      <view class="drag-handle" @touchstart="onDragStart" @touchmove="onDragMove" @touchend="onDragEnd">
        <view class="drag-bar"></view>
      </view>
      <view class="content-scroll-wrap">
        <scroll-view scroll-y class="content-scroll">
          <view class="content-scroll-inner">
      <view class="panel-group">
        <view class="route-card">
          <view class="route-box">
            <view class="route-line"></view>
            <view class="route-point start"></view>
            <view class="route-point end"></view>
            <view class="route-row" v-for="(point, i) in points" :key="point.role + '-' + (point.index ?? i)" @click="handlePointClick(point)">
              <text class="route-name">{{ point.name }}</text>
              <text class="route-close" v-if="point.closable" @click.stop="removePoint(i)">×</text>
            </view>
            <text class="route-swap" @click="swapRoute">⇅</text>
          </view>
          <view class="route-side">
            <view class="spot-btn" @click="selectSpot">
              <text class="spot-btn-text">景点选择</text>
            </view>
            <view class="route-add" @click="addPoint">
              <view class="add-icon"><image class="add-icon-svg" src="/static/icons/plus.svg" mode="aspectFit" /></view>
              <text class="add-text">途经点</text>
            </view>
          </view>
        </view>



        <view class="strategy-tabs">
          <view
            class="strategy-item"
            :class="{ active: strategyType === 'distance' }"
            @click="switchStrategy('distance')"
          >
            <text class="strategy-text" :class="{ 'active-text': strategyType === 'distance' }">最短距离</text>
          </view>
          <view
            class="strategy-item"
            :class="{ active: strategyType === 'time' }"
            @click="switchStrategy('time')"
          >
            <text class="strategy-text" :class="{ 'active-text': strategyType === 'time' }">最短时间</text>
          </view>
          <view
            class="strategy-item"
            :class="{ active: strategyType === 'transport' }"
            @click="switchStrategy('transport')"
          >
            <text class="strategy-text" :class="{ 'active-text': strategyType === 'transport' }">交通工具</text>
          </view>
        </view>
      </view>


      <view class="result-box">
        <text class="result-distance">{{ formatDistance(routeResult?.totalDistance) }}</text>
        <text class="result-time">{{ formatTime(routeResult?.totalDuration) }}</text>
      </view>

      <view class="path-list-wrap">
        <view class="path-list">
          <view v-if="pathList.length === 0" class="path-empty">
            <text class="path-empty-text">请选择起点和终点后计算路线</text>
          </view>
          <view v-for="item in pathList" :key="item.idx" class="path-row">
            <view class="idx" :style="{ background: item.color }">{{ item.idx }}</view>
            <view class="path-main">
              <text class="path-name">{{ item.name }}</text>
              <text class="path-sub" :style="{ color: item.color }">{{ item.meta }}</text>
            </view>
          </view>
        </view>
      </view>
          </view>
        </scroll-view>
      </view>
    </view>

    <view class="bottom-stack">
      <view class="input-bar floating-input-bar">
        <text class="ask-text">你可以在这里询问AI路线</text>
        <view class="ask-actions">
          <view class="round-btn"><image class="round-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
          <view class="round-btn"><image class="round-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
        </view>
      </view>

      <view class="tabbar">
        <view class="tabbar-bg"></view>
        <view class="tab-item" @click="goTab('/pages/index/index')">
          <image class="tab-icon" src="/static/icons/home.svg" mode="aspectFit" />
          <text class="tab-text">首页</text>
        </view>
        <view class="tab-item active" @click="goTab('/pages/navigation/outdoor')">
          <image class="tab-icon" src="/static/icons/nav-active.svg" mode="aspectFit" />
          <text class="tab-text active-text">导航</text>
        </view>
        <view class="tab-item" @click="goTab('/pages/trip/index')">
          <image class="tab-icon" src="/static/icons/trip.svg" mode="aspectFit" />
          <text class="tab-text">我的行程</text>
        </view>
        <view class="tab-item" @click="goTab('/pages/diary/index')">
          <image class="tab-icon" src="/static/icons/location.svg" mode="aspectFit" />
          <text class="tab-text">发现</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, shallowRef, watch, computed, onMounted, onBeforeUnmount, nextTick, getCurrentInstance } from 'vue'
import { onShow } from '@dcloudio/uni-app'

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { renderOsm, type OverpassJson } from '../../utils/osm-render'
import { requestRoute, validateRouteRequest, type RouteRequest, type RouteResponse } from '../../utils/route-api'
import { buildOsmIndexes, buildOrderMarkers } from '../../utils/route-render'
import { requestSpotOsm } from '../../utils/osm-api'
// #endif

interface RoutePoint {
  id?: number
  name: string
  closable: boolean
  role: 'origin' | 'destination' | 'waypoint'
  index?: number
}

interface PathListItem {
  idx: number
  name: string
  meta: string
  color: string
}

const systemInfo = uni.getSystemInfoSync()
const MAX_WAYPOINTS = 5
const selectedSpotName = shallowRef('')
const strategyType = shallowRef<'distance' | 'time' | 'transport'>('distance')
const SEGMENT_COLORS = ['#3b82f6', '#f97316', '#10b981', '#8b5cf6', '#ef4444', '#14b8a6']

// 底部面板拖动状态
const DEFAULT_PANEL_HEIGHT_RATIO = 0.52
const MIN_CONTENT_HEIGHT = 260
const MAX_CONTENT_HEIGHT = 680
const CONTENT_AREA_TOP_GAP = uni.upx2px(120)
const CONTENT_AREA_GAP = uni.upx2px(96)
const CONTENT_AREA_PADDING_BOTTOM = uni.upx2px(24) // 增加底部间隔
const contentAreaHeight = ref(0)
const pageInstance = getCurrentInstance()
const bottomReservedHeight = shallowRef(getFallbackBottomReservedHeight())
let isDragging = false
let startY = 0
let startHeight = 0

function getFallbackBottomReservedHeight() {
  const inputBarHeight = uni.upx2px(88)
  const tabbarHeight = uni.upx2px(100)
  const tabbarGap = uni.upx2px(12)
  const stackBottomOffset = uni.upx2px(40) + (systemInfo.safeAreaInsets?.bottom ?? 0)
  return Math.round(stackBottomOffset + inputBarHeight + tabbarGap + tabbarHeight)
}

function getDefaultContentAreaHeight() {
  const { min, max } = getContentAreaHeightBounds(getFallbackBottomReservedHeight())
  return Math.min(max, Math.max(min, Math.round(max * DEFAULT_PANEL_HEIGHT_RATIO)))
}

function getContentAreaHeightBounds(reservedHeight = bottomReservedHeight.value) {
  const max = Math.min(
    MAX_CONTENT_HEIGHT,
    Math.max(MIN_CONTENT_HEIGHT, systemInfo.windowHeight - reservedHeight - CONTENT_AREA_TOP_GAP)
  )
  const min = Math.min(MIN_CONTENT_HEIGHT, max)
  return { min, max }
}

function clampContentAreaHeight(height: number, reservedHeight = bottomReservedHeight.value) {
  const { min, max } = getContentAreaHeightBounds(reservedHeight)
  return Math.min(max, Math.max(min, height))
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
// 动态数据管理
const points = ref<RoutePoint[]>([
  { name: '选择起点', closable: false, role: 'origin' },
  { name: '选择终点', closable: false, role: 'destination' }
])

// ID到名称的映射，用于路径展示
const idToName = ref<Map<number, string>>(new Map())

// 路径结果数据
const routeResult = ref<RouteResponse | null>(null)

// 路径列表数据（计算属性）
function getSegmentColor(index: number) {
  return SEGMENT_COLORS[index % SEGMENT_COLORS.length]
}

const pathList = computed<PathListItem[]>(() => {
  if (!routeResult.value) return []
  
  const segments = routeResult.value.segments
  const order = routeResult.value.order
  
  return segments.map((segment, i) => {
    const fromName = idToName.value.get(order[i]) || `地点${order[i]}`
    const toName = idToName.value.get(order[i + 1]) || `地点${order[i + 1]}`
    
    let meta = `${segment.distance}m · ${Math.round(segment.duration / 60)}min`
    if (segment.duration < 60) {
      meta = `${segment.distance}m · <1min`
    }
    
    if (strategyType.value === 'transport') {
      const vehicleMap = { walk: '步行', bike: '自行车', shuttle: '电瓶车' }
      meta += ` · ${vehicleMap[segment.vehicle]}`
    }
    
    return {
      idx: i + 1,
      name: `${fromName} → ${toName}`,
      meta,
      color: getSegmentColor(i)
    }
  })
})

// #ifdef H5 || APP-PLUS
const TIANANMEN: [number, number] = [39.9055, 116.3976]
const DEFAULT_ZOOM = 15

let leafletMap: L.Map | null = null
let osmLayer: L.FeatureGroup | null = null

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
      const bottomPad = contentAreaHeight.value || 0;
      leafletMap.fitBounds(bounds, {
        paddingTopLeft: [24, 120],
        paddingBottomRight: [24, bottomPad + 24],
        maxZoom: 18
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
          const bottomPad = contentAreaHeight.value || 0;
          leafletMap.fitBounds(bounds, {
            paddingTopLeft: [24, 120],
            paddingBottomRight: [24, bottomPad + 24],
            maxZoom: 18
          })
        }
      } catch (cacheError) {
        console.error('缓存OSM渲染失败:', cacheError)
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
  leafletMap = L.map('leaflet-map', {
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

watch(selectedSpotName, (name) => {
  if (!leafletMap) return
  if (name) loadSpotOsm(name)
  else resetToTiananmen()
})

// 标记事件监听器是否已注册
let isListenerRegistered = false

// 尝试注册事件监听器（避免重复注册）
function tryRegisterListener() {
  if (!isListenerRegistered) {
    uni.$on('spotSelected', handleSpotSelected)
    isListenerRegistered = true
  }
}

onMounted(() => {
  nextTick(() => {
    initLeafletMap()
    measureBottomStack()
  })
  // 注册事件监听
  tryRegisterListener()
})

onBeforeUnmount(() => {
  // 注销事件监听，防止内存泄漏
  if (isListenerRegistered) {
    uni.$off('spotSelected', handleSpotSelected)
    isListenerRegistered = false
  }
  if (leafletMap) {
    leafletMap.off('zoomend', rerenderMapOverlays)
    if (locationMarker) {
      leafletMap.removeLayer(locationMarker)
    }
    leafletMap.remove()
    leafletMap = null
  }
  osmLayer = null
  routeLayer = null
  locationMarker = null
  locationIcon = null
})
// #endif

onShow(() => {
  const storedSpotName = uni.getStorageSync('selectedSpot') || ''
  if (selectedSpotName.value && storedSpotName !== selectedSpotName.value) {
    resetNavigationSelection()
  }
  selectedSpotName.value = storedSpotName
  // #ifdef H5 || APP-PLUS
  if (!storedSpotName) {
    resetToTiananmen()
  }
  // #endif

  // 检查是否有待处理的景点选择数据（通过 storage 传递）
  const pendingSelection = uni.getStorageSync('pendingSpotSelection')
  if (pendingSelection) {
    // 清除待处理数据
    uni.removeStorageSync('pendingSpotSelection')
    // 处理选择数据
    handleSpotSelected(pendingSelection)
  }

  // 检查是否有从附近详情页传来的导航目的地
  const navDestination = uni.getStorageSync('navDestination')
  if (navDestination && navDestination.name) {
    // 清除数据
    uni.removeStorageSync('navDestination')
    // 显示提示
    uni.showToast({ title: '目的地：' + navDestination.name, icon: 'none' })
  }

  // 确保事件监听器已注册
  tryRegisterListener()
})

// 防抖计时器
let debounceTimer: ReturnType<typeof setTimeout> | null = null

function resetNavigationSelection() {
  points.value = [
    { name: '选择起点', closable: false, role: 'origin' },
    { name: '选择终点', closable: false, role: 'destination' },
  ]
  idToName.value = new Map()
  resetRouteResult()
}

// 处理从内部景点选择页面返回的数据
function handleSpotSelected(data: { id: number, name: string, role: string, index: number }) {
  const { id, name, role, index } = data

  if (!id || !name || !role) {
    uni.showToast({ title: '数据错误，请重试', icon: 'none' })
    return
  }

  let targetIndex = -1
  if (role === 'origin') {
    targetIndex = points.value.findIndex(p => p.role === 'origin')
  } else if (role === 'destination') {
    targetIndex = points.value.findIndex(p => p.role === 'destination')
  } else if (role === 'waypoint') {
    targetIndex = points.value.findIndex(p => p.role === 'waypoint' && p.index === index)
  }

  if (targetIndex === -1) {
    return
  }

  const oldPoint = points.value[targetIndex]
  points.value[targetIndex] = {
    ...oldPoint,
    id,
    name
  }

  idToName.value.set(id, name)
  debouncedCalculateRoute()
}

// 防抖计算路径
function debouncedCalculateRoute() {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
  }
  debounceTimer = setTimeout(() => {
    calculateRoute()
  }, 300)
}

function goTab(url: string) {
  uni.switchTab({ url })
}

function goPage(url: string) {
  uni.navigateTo({ url })
}

// 拖动面板处理函数
function onDragStart(e: any) {
  isDragging = true
  startY = e.touches[0].clientY
  startHeight = effectiveContentAreaHeight.value
}

function onDragMove(e: any) {
  if (!isDragging) return
  const currentY = e.touches[0].clientY
  const deltaY = startY - currentY  // 反向：向上拖动时 deltaY 为正
  const { min, max } = getContentAreaHeightBounds()
  const newHeight = Math.min(max, Math.max(min, startHeight + deltaY))
  contentAreaHeight.value = newHeight
}

function onDragEnd() {
  isDragging = false
}

function selectSpot() {
  uni.navigateTo({ url: '/pages/spot/select' })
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
    uni.showToast({ title: '请先选择景点', icon: 'none' })
    return
  }

  const currentWaypointCount = points.value.filter(p => p.role === 'waypoint').length
  if (currentWaypointCount >= MAX_WAYPOINTS) {
    uni.showToast({ title: '最多添加5个途经点', icon: 'none' })
    return
  }

  const insertIndex = points.value.length - 1
  const waypointIndex = currentWaypointCount
  points.value.splice(insertIndex, 0, {
    name: '选择途经点',
    closable: true,
    role: 'waypoint',
    index: waypointIndex
  })
  syncWaypointIndexes()

  selectWaypoint(waypointIndex)
}

function removePoint(index: number) {
  if (points.value[index]?.role !== 'waypoint') return
  points.value.splice(index, 1)
  syncWaypointIndexes()
  debouncedCalculateRoute()
}

// 格式化距离显示
function formatDistance(distance?: number): string {
  if (!distance) return '--'
  return `${distance}m`
}

// 格式化时间显示
function formatTime(duration?: number): string {
  if (!duration) return '--'
  if (duration < 60) return '<1min'
  return `${Math.round(duration / 60)}min`
}

// 选择起点
function selectOrigin() {
  console.log('选择起点函数被调用')
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景点', icon: 'none' })
    return
  }
  console.log('导航到起点选择页面')
  uni.navigateTo({
    url: '/pages/navigation/internal-select?role=origin'
  })
}

// 选择终点
function selectDestination() {
  console.log('选择终点函数被调用')
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景点', icon: 'none' })
    return
  }
  console.log('导航到终点选择页面')
  uni.navigateTo({
    url: '/pages/navigation/internal-select?role=destination'
  })
}

// 选择途经点
function selectWaypoint(index: number) {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景点', icon: 'none' })
    return
  }
  uni.navigateTo({
    url: `/pages/navigation/internal-select?role=waypoint&index=${index}`
  })
}

// 处理点击事件
function handlePointClick(point: RoutePoint) {
  if (point.role === 'origin') {
    selectOrigin()
  } else if (point.role === 'destination') {
    selectDestination()
  } else if (point.role === 'waypoint') {
    selectWaypoint(point.index ?? 0)
  }
}

// 切换策略
function switchStrategy(strategy: 'distance' | 'time' | 'transport') {
  if (strategyType.value === strategy) return
  strategyType.value = strategy
  debouncedCalculateRoute()
}

// 反转路线
function swapRoute() {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
    debounceTimer = null
  }

  const reversedPoints = [...points.value].reverse().map(point => ({ ...point }))

  reversedPoints.forEach((point, index) => {
    if (index === 0) {
      point.role = 'origin'
      point.closable = false
    } else if (index === reversedPoints.length - 1) {
      point.role = 'destination'
      point.closable = false
    } else {
      point.role = 'waypoint'
      point.closable = true
      point.index = index - 1
    }
  })

  points.value = reversedPoints
  syncWaypointIndexes()

  if (!routeResult.value) return

  routeResult.value = {
    totalDistance: routeResult.value.totalDistance,
    totalDuration: routeResult.value.totalDuration,
    order: [...routeResult.value.order].reverse(),
    segments: [...routeResult.value.segments]
      .reverse()
      .map(segment => ({
        ...segment,
        nodeIds: [...segment.nodeIds].reverse(),
      })),
  }

  // #ifdef H5 || APP-PLUS
  renderRouteOnMap(routeResult.value)
  // #endif
}

function resetRouteResult() {
  routeResult.value = null
  // #ifdef H5 || APP-PLUS
  clearRouteLayer()
  // #endif
}

function hasReadyEndpoints() {
  const originPoint = points.value.find(p => p.role === 'origin')
  const destPoint = points.value.find(p => p.role === 'destination')
  return Boolean(originPoint?.id && destPoint?.id)
}

function getSelectedRouteRequest(): RouteRequest | null {
  const originPoint = points.value.find(p => p.role === 'origin')
  const destPoint = points.value.find(p => p.role === 'destination')

  if (!selectedSpotName.value || !originPoint?.id || !destPoint?.id) {
    return null
  }

  const waypoints = points.value
    .filter(p => p.role === 'waypoint' && p.id)
    .map(p => p.id!)

  const duplicateWaypoints = waypoints.filter(id =>
    id === originPoint.id || id === destPoint.id
  )
  if (duplicateWaypoints.length > 0) {
    uni.showToast({ title: '途经点不能与起点或终点重复', icon: 'none' })
    return null
  }

  return {
    spot: selectedSpotName.value,
    origin: originPoint.id,
    destination: destPoint.id,
    waypoints: waypoints.length > 0 ? waypoints : undefined,
    strategy: strategyType.value
  }
}

// 计算路径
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
      result.segments.length !== result.order.length - 1
    ) {
      throw new Error('路径数据无效')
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
      duration: 3000
    })
    
    resetRouteResult()
  }
  // #endif
  
  // #ifndef H5 || APP-PLUS
  uni.showToast({ title: '小程序环境暂不支持路径规划', icon: 'none' })
  // #endif
}

// #ifdef H5 || APP-PLUS
let routeLayer: L.FeatureGroup | null = null
let locationMarker: L.Marker | null = null
let locationIcon: L.DivIcon | null = null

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
      html: `<div style="background: #4285f4; width: 16px; height: 16px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3);"></div>`,
      iconSize: [22, 22],
      iconAnchor: [11, 11]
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

// 清空路径图层
function clearRouteLayer() {
  if (routeLayer && leafletMap) {
    leafletMap.removeLayer(routeLayer)
    routeLayer = null
  }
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
    html: `<div style="background: ${color}; width: ${zoomMetrics.markerSize}px; height: ${zoomMetrics.markerSize}px; border-radius: 50%; border: ${zoomMetrics.borderWidth}px solid white; box-shadow: 0 1px ${zoomMetrics.shadowBlur}px rgba(0,0,0,0.22);"></div>`,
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

// 获取当前位置
function getCurrentLocation() {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景区', icon: 'none' })
    return
  }

  // #ifdef H5 || APP-PLUS
  uni.getLocation({
    type: 'wgs84',
    success: (res) => {
      const { latitude, longitude } = res

      if (leafletMap) {
        if (!isCurrentLocationInsideSelectedSpot(latitude, longitude)) {
          uni.showToast({ title: '您不在选定的景区范围内', icon: 'none' })
          return
        }

        upsertLocationMarker(latitude, longitude)
        const nextZoom = Math.max(leafletMap.getZoom(), DEFAULT_ZOOM)
        const adjustedCenter = getOverlayAdjustedCenter(latitude, longitude, nextZoom)
        leafletMap.setView(adjustedCenter, nextZoom)
      }
    },
    fail: (error) => {
      console.error('定位失败:', error)
      uni.showToast({ title: '定位失败，请检查定位权限', icon: 'none' })
    }
  })
  // #endif
  
  // #ifndef H5 || APP-PLUS
  uni.showToast({ title: '小程序环境暂不支持定位', icon: 'none' })
  // #endif
}

// 在地图上渲染路径
function renderRouteOnMap(routeResponse: RouteResponse, options: { fitBounds?: boolean } = {}) {
  console.log('[DEBUG outdoor] renderRouteOnMap called with:', routeResponse)
  if (!leafletMap || !routeResponse) {
    console.error('[DEBUG outdoor] 地图或路径数据无效')
    return
  }
  
  try {
    // 清空旧路径
    clearRouteLayer()
    
    // 创建新的路径图层
    routeLayer = L.featureGroup()
    
    const { order, segments } = routeResponse
    const zoomMetrics = getRouteZoomMetrics(leafletMap.getZoom())
    console.log('[DEBUG outdoor] 路径数据 order:', order, 'segments count:', segments?.length)
    
    // 获取缓存的OSM数据
    const osmData = uni.getStorageSync('currentOsmData') as OverpassJson
    if (!osmData || !Array.isArray(osmData.elements)) {
      console.error('[DEBUG outdoor] 未找到OSM数据，无法渲染路径')
      uni.showToast({ title: '缺少地图数据，请重新选择景点', icon: 'none' })
      return
    }
    
    const indexes = buildOsmIndexes(osmData)
    const { nodeMap } = indexes
    
    if (nodeMap.size === 0) {
      console.error('OSM数据中没有有效的节点坐标')
      uni.showToast({ title: '地图数据无效', icon: 'none' })
      return
    }
    
    let validSegments = 0
    
    // 绘制路径线
    segments.forEach((segment, i) => {
      const coordinates: [number, number][] = []
      
      segment.nodeIds.forEach(nodeId => {
        const coord = nodeMap.get(nodeId)
        if (coord) {
          coordinates.push(coord)
        }
      })
      
      if (coordinates.length >= 2) {
        validSegments++
        
        // 根据交通工具选择颜色
        const color = getSegmentColor(i)
        
        const polyline = L.polyline(coordinates, {
          color: color,
          weight: zoomMetrics.routeWeight,
          opacity: zoomMetrics.routeOpacity
        })
        
        routeLayer.addLayer(polyline)
      } else {
        console.warn(`路径段 ${i + 1} 坐标数据不足`)
      }
    })
    
    if (validSegments === 0) {
      console.error('没有有效的路径段可以渲染')
      uni.showToast({ title: '路径数据无效', icon: 'none' })
      return
    }
    
    let validMarkers = 0
    
    // 绘制起点、终点、途经点标记
    buildOrderMarkers(order, indexes).forEach(({ elementId, index, coordinate }) => {
      if (!coordinate) {
        console.warn(`节点 ${elementId} 没有坐标数据`)
        return
      }
      
      validMarkers++
      
      const color = getRouteStopColor(index, order.length)
      const iconClass = getRouteStopIconClass(index, order.length)
      const pointName = idToName.value.get(elementId) || `点位${index + 1}`
      
      
      // 创建自定义图标
      const icon = createRouteMarkerIcon(color, zoomMetrics, iconClass)
      
      const marker = L.marker(coordinate, { icon })
      marker.setZIndexOffset(1000)
      marker.bindTooltip(pointName, {
        permanent: true,
        direction: 'top',
        offset: [0, -Math.max(14, zoomMetrics.iconSize)],
        className: 'route-stop-label',
      })
      routeLayer.addLayer(marker)
    })
    
    if (validMarkers === 0) {
      console.error('没有有效的标记可以渲染')
      uni.showToast({ title: '路径节点数据无效', icon: 'none' })
      return
    }
    
    // 将路径图层添加到地图
    leafletMap.addLayer(routeLayer)
    routeLayer.eachLayer((layer) => {
      if (layer instanceof L.Path) {
        layer.bringToFront()
      }
    })
    
    // 适配地图视野到路径范围
    if (routeLayer.getBounds().isValid()) {
      const bottomPad = contentAreaHeight.value || 0;
      leafletMap.fitBounds(routeLayer.getBounds(), {
        paddingTopLeft: [24, 120],
        paddingBottomRight: [24, bottomPad + 24],
        maxZoom: 18
      })
    } else {
      console.warn('路径边界无效，无法自动调整视野')
    }
    
  } catch (error) {
    console.error('渲染路径失败:', error)
    uni.showToast({ title: '路径渲染失败', icon: 'none' })
    clearRouteLayer()
  }
}
// #endif
</script>

<style scoped>
.page {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100vh;
  overflow: hidden;
  background: #e7edf1;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.map-area {
  flex: 0 0 auto;
  min-height: 0;
  position: relative;
  overflow: hidden;
  background: #d5ddc9;
}

.map-texture {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(20deg, rgba(248, 185, 51, 0.75) 2rpx, transparent 2rpx) 0 0 / 180rpx 96rpx,
    linear-gradient(90deg, rgba(242, 174, 36, 0.7) 2rpx, transparent 2rpx) 0 0 / 120rpx 132rpx,
    linear-gradient(0deg, rgba(90, 172, 103, 0.28) 2rpx, transparent 2rpx) 0 0 / 148rpx 148rpx,
    #e1e8d9;
}

.leaflet-map {
  position: absolute;
  inset: 0;
  z-index: 0;
  background: #e7edf1;
}

.scene-switch {
  position: absolute;
  top: calc(var(--status-bar-height) + 80rpx);
  left: 50%;
  transform: translateX(-50%);
  width: 202rpx;
  height: 52rpx;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.65);
  box-shadow: 0 14rpx 36rpx rgba(0, 0, 0, 0.12);
  display: flex;
  align-items: center;
  padding: 0 8rpx;
  box-sizing: border-box;
  z-index: 2;
}

.scene-item {
  width: 93rpx;
  height: 47rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.scene-item.active {
  background: #e5f3ff;
}

.scene-text {
  font-size: 30rpx;
  font-weight: 600;
  color: #8a8a8a;
  line-height: 1;
}

.active-text {
  color: #007aff;
}

.avatar {
  position: absolute;
  top: calc(var(--status-bar-height) + 70rpx);
  right: 45rpx;
  width: 74rpx;
  height: 74rpx;
  border-radius: 50%;
  border: 2rpx solid #a7d6ff;
  background: radial-gradient(circle at 34% 35%, #d9f4ff 0%, #89d7ff 68%, #5ab7f5 100%);
  box-shadow: 0 8rpx 14rpx rgba(140, 215, 255, 0.3), inset 0 8rpx 18rpx rgba(97, 202, 255, 0.83);
  z-index: 2;
}

.radar-btn {
  display: none;
}

.floating-radar-btn {
  position: absolute;
  right: 30rpx;
  width: 64rpx;
  height: 64rpx;
  border-radius: 12rpx;
  background: #fff;
  box-shadow: 0 8rpx 18rpx rgba(0, 0, 0, 0.16);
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
  border: 2rpx solid #2f3542;
  border-radius: 50%;
  box-sizing: border-box;
  box-shadow: inset 0 0 0 6rpx #fff, inset 0 0 0 8rpx #2f3542;
  background: radial-gradient(circle, #2f3542 0 3rpx, transparent 3rpx);
}

.radar-icon::before,
.radar-icon::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  background: #2f3542;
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
  background: #e7edf1;
  border-radius: 32rpx 32rpx 0 0;
  box-shadow: 0 -4rpx 20rpx rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  gap: 12rpx;
  padding: 0 32rpx 32rpx;
  box-sizing: border-box;
  overflow: hidden;
  transition: height 0.15s ease-out;
  z-index: 100;
  max-height: calc(100vh - 180rpx);
  min-height: 0;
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
  gap: 12rpx;
  min-height: 100%;
}

.drag-handle {
  width: 100%;
  height: 48rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 8rpx 0;
}

.drag-bar {
  width: 80rpx;
  height: 8rpx;
  background: #d0d0d0;
  border-radius: 4rpx;
}

.panel-group {
  width: 100%;
  border-radius: 16rpx;
  background: #ffffff;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
  padding: 20rpx;
  box-sizing: border-box;
  flex: 0 0 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 16rpx;
}

.route-card {
  display: flex;
  justify-content: space-between;
  align-items: stretch;
  gap: 12rpx;
}

.route-box {
  flex: 1;
  border-radius: 16rpx;
  background: #f8f9fa;
  position: relative;
  padding: 16rpx 80rpx 16rpx 32rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 8rpx;
}

.route-line {
  position: absolute;
  left: 16rpx;
  top: 34rpx;
  bottom: 34rpx;
  border-left: 1rpx dashed #d0d0d0;
}

.route-point {
  position: absolute;
  left: 11rpx;
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
}

.route-point.start { top: 29rpx; background: #34c759; }
.route-point.end { bottom: 29rpx; background: #ff3b30; }

.route-row {
  height: 36rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.route-name {
  flex: 1;
  min-width: 0;
  font-size: 24rpx;
  font-weight: 500;
  color: #1a1a1a;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.route-close {
  margin-left: 8rpx;
  font-size: 28rpx;
  color: #8e8e93;
  line-height: 1;
}

.route-swap {
  position: absolute;
  right: 16rpx;
  top: 50%;
  transform: translateY(-50%);
  font-size: 32rpx;
  color: #007aff;
  line-height: 1;
  padding: 8rpx;
}

.route-side {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  padding: 0 4rpx;
}

.spot-btn {
  width: 100%;
  min-width: 88rpx;
  height: 40rpx;
  border-radius: 20rpx;
  background: #007aff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.spot-btn-text {
  font-size: 18rpx;
  font-weight: 600;
  color: #fff;
  line-height: 1;
}

.route-add {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4rpx;
}

.add-icon {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  border: 2rpx solid #007aff;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 122, 255, 0.08);
}

.add-icon-svg {
  width: 24rpx;
  height: 24rpx;
}

.add-text {
  font-size: 20rpx;
  font-weight: 500;
  color: #007aff;
  line-height: 1;
}

.strategy-tabs {
  display: flex;
  justify-content: space-between;
  background: #f2f2f7;
  border-radius: 12rpx;
  padding: 4rpx;
  gap: 4rpx;
}

.strategy-item {
  flex: 1;
  height: 48rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4rpx;
  min-width: 0;
  border-radius: 10rpx;
  transition: background 0.2s ease;
}

.strategy-item.active {
  background: #ffffff;
  box-shadow: 0 2rpx 6rpx rgba(0, 0, 0, 0.06);
}

.strategy-item.active::after {
  display: none;
}

.strategy-text {
  font-size: 24rpx;
  font-weight: 600;
  color: #8e8e93;
  line-height: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 100%;
}

.strategy-item.active .strategy-text {
  color: #007aff;
}

.path-list-wrap {
  flex: 0 0 auto;
  min-height: 280rpx;
  width: 100%;
  display: flex;
  flex-direction: column;
  padding: 16rpx 20rpx;
  margin-top: 8rpx;
  background: #ffffff;
  border-radius: 16rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
  box-sizing: border-box;
  overflow: hidden;
}

.path-list {
  flex: 0 0 auto;
  width: 100%;
  box-sizing: border-box;
}

.path-empty {
  height: 100%;
  min-height: 160rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.path-empty-text {
  font-size: 24rpx;
  color: #8e8e93;
}

.path-row {
  min-height: 72rpx;
  display: flex;
  align-items: flex-start;
  gap: 16rpx;
  padding: 16rpx 0;
  border-bottom: 1rpx solid #E7EDF1;
}

.path-row:last-child {
  border-bottom: none;
}

.path-row:first-child {
  padding-top: 0;
}

.idx {
  width: 32rpx;
  height: 32rpx;
  border-radius: 50%;
  background: #007aff;
  font-size: 22rpx;
  font-weight: 600;
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 32rpx;
}

.path-main {
  min-width: 0;
  flex: 1;
}

.path-name,
.path-sub {
  display: block;
  overflow: visible;
  text-overflow: clip;
  white-space: normal;
  word-break: break-all;
}

.path-name {
  font-size: 26rpx;
  font-weight: 500;
  line-height: 1.3;
  color: #1a1a1a;
}

.path-sub {
  margin-top: 2rpx;
  font-size: 22rpx;
  line-height: 1.3;
  color: #8e8e93;
}

.result-box {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 48rpx;
  padding: 24rpx;
  background: #ffffff;
  border-radius: 16rpx;
  box-shadow: 0 4rpx 16rpx rgba(0, 122, 255, 0.08);
  box-sizing: border-box;
  flex: 0 0 auto;
}

.result-distance,
.result-time {
  font-size: 28rpx;
  font-weight: 600;
  color: #007aff;
  line-height: 1;
}

:deep(.route-stop-label) {
  background: rgba(255, 255, 255, 0.96);
  border: 1px solid rgba(195, 203, 214, 0.9);
  border-radius: 999px;
  box-shadow: 0 4px 14px rgba(15, 23, 42, 0.08);
  color: #334155;
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
}

:deep(.route-stop-label::before) {
  border-top-color: rgba(255, 255, 255, 0.96);
}

.input-bar {
  width: 100%;
  min-height: 88rpx;
  border-radius: 20rpx;
  background: #ffffff;
  box-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.06);
  padding: 0 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-sizing: border-box;
  flex: 0 0 auto;
}

.ask-text {
  font-size: 26rpx;
  color: #8e8e93;
  line-height: 1;
}

.ask-actions {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.round-btn {
  width: 52rpx;
  height: 52rpx;
  border-radius: 50%;
  border: none;
  background: #f2f2f7;
  display: flex;
  align-items: center;
  justify-content: center;
}

.round-svg {
  width: 30rpx;
  height: 30rpx;
}

.bottom-stack {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  z-index: 110;
}

.floating-input-bar {
  position: relative;
  width: auto;
}

.tabbar {
  position: relative;
  height: 100rpx;
  margin-top: 12rpx;
  display: flex;
  justify-content: space-around;
  align-items: center;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(20rpx);
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.1);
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
  cursor: pointer;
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

.tab-text.active-text {
  color: #007aff;
}

</style>
