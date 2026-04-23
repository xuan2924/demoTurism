<template>
  <view class="page">
    <view class="map-area">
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

    <view class="content-area">
      <view class="panel-group">
        <view class="route-card">
          <view class="route-box">
            <view class="route-line"></view>
            <view class="route-point start"></view>
            <view class="route-point end"></view>
            <view class="route-row" v-for="(point, i) in points" :key="i" @click="handlePointClick(point, i)">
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
        <text class="result-distance">1280m</text>
        <text class="result-time">25min</text>
      </view>

      <scroll-view scroll-y class="path-list">
        <view class="path-row">
          <view class="idx">1</view>
          <view class="path-main">
            <text class="path-name">东宫门 → 长廊</text>
            <text class="path-sub">320m · 6min · 步行</text>
          </view>
        </view>
        <view class="path-row">
          <view class="idx">2</view>
          <view class="path-main">
            <text class="path-name">长廊 → 排云殿</text>
            <text class="path-sub">480m · 8min · 步行</text>
          </view>
        </view>
        <view class="path-row">
          <view class="idx">3</view>
          <view class="path-main">
            <text class="path-name">排云殿 → 佛香阁</text>
            <text class="path-sub">280m · 5min · 步行</text>
          </view>
        </view>
        <view class="path-row">
          <view class="idx">4</view>
          <view class="path-main">
            <text class="path-name">佛香阁 → 智慧海</text>
            <text class="path-sub">200m · 4min · 步行</text>
          </view>
        </view>
      </scroll-view>

      <view class="input-bar input-bar-bottom">
        <text class="ask-text">你可以在这里询问AI路线</text>
        <view class="ask-actions">
          <view class="round-btn"><image class="round-svg" src="/static/icons/mic.svg" mode="aspectFit" /></view>
          <view class="round-btn"><image class="round-svg" src="/static/icons/send.svg" mode="aspectFit" /></view>
        </view>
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
</template>

<script setup lang="ts">
import { ref, shallowRef, watch, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { onShow } from '@dcloudio/uni-app'

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { renderOsm, type OverpassJson } from '../../utils/osm-render'
import { requestRoute, validateRouteRequest, type RouteRequest, type RouteSegment, type RouteResponse } from '../../utils/route-api'
// #endif

interface RoutePoint {
  id?: number
  name: string
  closable: boolean
  role: 'origin' | 'destination' | 'waypoint'
  index?: number
}

interface PathItem {
  idx: number
  name: string
  meta: string
}


const MAX_WAYPOINTS = 5
const selectedSpotName = shallowRef('')
const strategyType = ref<'distance' | 'time' | 'transport'>('distance')

// 动态数据管理
const points = ref<RoutePoint[]>([
  { name: '选择起点', closable: false, role: 'origin' },
  { name: '选择终点', closable: true, role: 'destination' }
])

// ID到名称的映射，用于路径展示
const idToName = ref<Map<number, string>>(new Map())

// 路径结果数据
const routeResult = ref<RouteResponse | null>(null)

// 路径列表数据（计算属性）
const pathList = computed(() => {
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
      meta
    }
  })
})

// #ifdef H5 || APP-PLUS
const BACKEND_API_BASE = (import.meta.env.VITE_BACKEND_API_BASE as string | undefined) || 'http://localhost:8080'
const TIANANMEN: [number, number] = [39.9055, 116.3976]
const DEFAULT_ZOOM = 15

let leafletMap: L.Map | null = null
let osmLayer: L.FeatureGroup | null = null

function clearOsmLayer() {
  if (osmLayer && leafletMap) {
    leafletMap.removeLayer(osmLayer)
  }
  osmLayer = null
}

function resetToTiananmen() {
  if (!leafletMap) return
  clearOsmLayer()
  leafletMap.setView(TIANANMEN, DEFAULT_ZOOM)
}

function loadSpotOsm(name: string) {
  if (!leafletMap) return
  uni.request({
    url: `${BACKEND_API_BASE}/api/spots/osm`,
    method: 'GET',
    data: { name },
    success: (res) => {
      if (!leafletMap) return
      const body = res.data as { code?: number; data?: OverpassJson } | undefined
      if (!body || body.code !== 200 || !body.data || !Array.isArray(body.data.elements)) {
        // 后端返回错误，不重置地图，保持当前状态
        uni.showToast({ title: '景点地图加载失败', icon: 'none' })
        return
      }
      clearOsmLayer()
      try {
        osmLayer = renderOsm(leafletMap, body.data)

        // 缓存OSM数据供内部景点选择页面使用
        uni.setStorageSync('currentOsmData', body.data)

        const bounds = osmLayer.getBounds()
        if (bounds.isValid()) {
          leafletMap.fitBounds(bounds, { padding: [24, 24], maxZoom: 18 })
        }
      } catch (e) {
        // 渲染失败，保持地图当前状态
        console.error('OSM渲染失败:', e)
      }
    },
    fail: () => {
      // 后端不可用，不重置地图，保持当前状态
      // 检查是否有缓存的OSM数据
      const cachedData = uni.getStorageSync('currentOsmData')
      if (cachedData && cachedData.elements) {
        // 有缓存数据，使用缓存
        try {
          clearOsmLayer()
          osmLayer = renderOsm(leafletMap, cachedData)
          const bounds = osmLayer.getBounds()
          if (bounds.isValid()) {
            leafletMap.fitBounds(bounds, { padding: [24, 24], maxZoom: 18 })
          }
        } catch (e) {
          console.error('缓存OSM渲染失败:', e)
        }
      }
      uni.showToast({ title: '后端未运行，使用缓存数据', icon: 'none', duration: 2000 })
    },
  })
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

onMounted(() => {
  nextTick(() => initLeafletMap())
  // 注册事件监听（仅在组件挂载时注册一次）
  uni.$on('spotSelected', handleSpotSelected)
})

onBeforeUnmount(() => {
  // 注销事件监听，防止内存泄漏
  uni.$off('spotSelected', handleSpotSelected)
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
  }
  osmLayer = null
  routeLayer = null
  locationMarker = null
})
// #endif

// 写死的路径数据（保留作为备用）
const staticPathList: PathItem[] = [
  { idx: 1, name: '我的位置——北京航空航天大学', meta: '20km  1h13min' },
  { idx: 2, name: '北京航空航天大学——北京大学', meta: '20km  1h13min' },
  { idx: 3, name: '北京大学——北京邮电大学', meta: '20km  1h13min' },
]

onShow(() => {
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
})

// 防抖计时器
let debounceTimer: NodeJS.Timeout | null = null

// 处理从内部景点选择页面返回的数据
function handleSpotSelected(data: { id: number, name: string, role: string, index: number }) {
  try {
    const { id, name, role, index } = data
    
    // 验证数据完整性
    if (!id || !name || !role) {
      console.error('景点选择数据不完整:', data)
      uni.showToast({ title: '数据错误，请重试', icon: 'none' })
      return
    }
    
    // 更新对应点的信息
    if (role === 'origin') {
      const originPoint = points.value.find(p => p.role === 'origin')
      if (originPoint) {
        originPoint.name = name
        originPoint.id = id
      }
    } else if (role === 'destination') {
      const destPoint = points.value.find(p => p.role === 'destination')
      if (destPoint) {
        destPoint.name = name
        destPoint.id = id
      }
    } else if (role === 'waypoint') {
      const waypointPoint = points.value.find(p => p.role === 'waypoint' && p.index === index)
      if (waypointPoint) {
        waypointPoint.name = name
        waypointPoint.id = id
      } else {
        console.warn('未找到对应的途经点:', index)
      }
    } else {
      console.error('未知的角色类型:', role)
      return
    }
    
    // 更新ID到名称的映射
    idToName.value.set(id, name)
    
    // 防抖触发路径计算
    debouncedCalculateRoute()
    
  } catch (error) {
    console.error('处理景点选择数据失败:', error)
    uni.showToast({ title: '处理数据失败', icon: 'none' })
  }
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

function selectSpot() {
  uni.navigateTo({ url: '/pages/spot/select' })
}

function addPoint() {
  const waypointCount = points.value.length - 2
  if (waypointCount >= MAX_WAYPOINTS) return
  
  const waypointIndex = waypointCount
  points.value.splice(points.value.length - 1, 0, { 
    name: '选择途经点', 
    closable: true, 
    role: 'waypoint',
    index: waypointIndex
  })
}

function removePoint(index: number) {
  if (!points.value[index]?.closable) return
  points.value.splice(index, 1)
  
  // 重新编号剩余途经点的index
  const waypoints = points.value.filter(p => p.role === 'waypoint')
  waypoints.forEach((waypoint, i) => {
    waypoint.index = i
  })
  
  // 防抖触发路径计算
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
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景点', icon: 'none' })
    return
  }
  uni.navigateTo({
    url: '/pages/navigation/internal-select?role=origin'
  })
}

// 选择终点
function selectDestination() {
  if (!selectedSpotName.value) {
    uni.showToast({ title: '请先选择景点', icon: 'none' })
    return
  }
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
function handlePointClick(point: RoutePoint, index: number) {
  if (point.role === 'origin') {
    selectOrigin()
  } else if (point.role === 'destination') {
    selectDestination()
  } else if (point.role === 'waypoint') {
    selectWaypoint(point.index || index)
  }
}

// 切换策略
function switchStrategy(strategy: 'distance' | 'time' | 'transport') {
  strategyType.value = strategy
  // 触发路径重新计算
  calculateRoute()
}

// 反转路线
function swapRoute() {
  // 反转points数组
  const reversedPoints = [...points.value].reverse()
  
  // 交换起点和终点的role
  reversedPoints.forEach((point, index) => {
    if (index === 0) {
      // 原来的终点变成起点
      point.role = 'origin'
      point.closable = false
    } else if (index === reversedPoints.length - 1) {
      // 原来的起点变成终点
      point.role = 'destination'
      point.closable = true
    } else {
      // 途经点保持不变
      point.role = 'waypoint'
      point.closable = true
      point.index = index - 1
    }
  })
  
  // 更新points数组
  points.value = reversedPoints
  
  // 清空当前路径结果（因为路线已反转，需要重新计算）
  routeResult.value = null
  clearRouteLayer()
  
  // 如果有有效的起点和终点，自动重新计算路径
  const originPoint = points.value.find(p => p.role === 'origin')
  const destPoint = points.value.find(p => p.role === 'destination')
  if (originPoint?.id && destPoint?.id) {
    debouncedCalculateRoute()
  }
}

// 计算路径
async function calculateRoute() {
  // #ifdef H5 || APP-PLUS
  try {
    // 检查是否已选择景点
    if (!selectedSpotName.value) {
      uni.showToast({ title: '请先选择景点', icon: 'none' })
      return
    }
    
    // 获取起点和终点
    const originPoint = points.value.find(p => p.role === 'origin')
    const destPoint = points.value.find(p => p.role === 'destination')
    
    if (!originPoint?.id || !destPoint?.id) {
      uni.showToast({ title: '请选择起点和终点', icon: 'none' })
      return
    }
    
    // 检查起点和终点是否相同
    if (originPoint.id === destPoint.id) {
      uni.showToast({ title: '起点和终点不能相同', icon: 'none' })
      return
    }
    
    // 获取途经点
    const waypoints = points.value
      .filter(p => p.role === 'waypoint' && p.id)
      .map(p => p.id!)
    
    // 检查途经点是否与起点或终点重复
    const duplicateWaypoints = waypoints.filter(id => 
      id === originPoint.id || id === destPoint.id
    )
    if (duplicateWaypoints.length > 0) {
      uni.showToast({ title: '途经点不能与起点或终点重复', icon: 'none' })
      return
    }
    
    // 构建请求参数
    const request: RouteRequest = {
      spot: selectedSpotName.value,
      origin: originPoint.id,
      destination: destPoint.id,
      waypoints: waypoints.length > 0 ? waypoints : undefined,
      strategy: strategyType.value
    }
    
    // 验证请求参数
    const validation = validateRouteRequest(request)
    if (!validation.valid) {
      uni.showToast({ title: validation.error, icon: 'none' })
      return
    }
    
    // 显示加载状态
    uni.showLoading({ title: '计算路径中...' })
    
    // 调用API
    const result = await requestRoute(request)
    
    // 验证返回结果
    if (!result || !result.order || !result.segments || result.order.length < 2) {
      throw new Error('路径数据无效')
    }
    
    // 更新路径结果
    routeResult.value = result
    
    // 渲染路径到地图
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
    
    // 清空路径结果
    routeResult.value = null
    clearRouteLayer()
  }
  // #endif
  
  // #ifndef H5 || APP-PLUS
  uni.showToast({ title: '小程序环境暂不支持路径规划', icon: 'none' })
  // #endif
}

// #ifdef H5 || APP-PLUS
let routeLayer: L.FeatureGroup | null = null
let locationMarker: L.Marker | null = null

// 清空路径图层
function clearRouteLayer() {
  if (routeLayer && leafletMap) {
    leafletMap.removeLayer(routeLayer)
    routeLayer = null
  }
  if (locationMarker && leafletMap) {
    leafletMap.removeLayer(locationMarker)
    locationMarker = null
  }
}

// 获取当前位置
function getCurrentLocation() {
  // #ifdef H5 || APP-PLUS
  uni.getLocation({
    type: 'wgs84',
    success: (res) => {
      const { latitude, longitude } = res
      
      if (leafletMap) {
        // 移动地图到当前位置
        leafletMap.setView([latitude, longitude], DEFAULT_ZOOM)
        
        // 移除旧的定位标记
        if (locationMarker) {
          leafletMap.removeLayer(locationMarker)
        }
        
        // 创建定位标记
        const locationIcon = L.divIcon({
          className: 'location-marker',
          html: `<div style="background: #4285f4; width: 16px; height: 16px; border-radius: 50%; border: 3px solid white; box-shadow: 0 2px 6px rgba(0,0,0,0.3);"></div>`,
          iconSize: [22, 22],
          iconAnchor: [11, 11]
        })
        
        locationMarker = L.marker([latitude, longitude], { icon: locationIcon })
        locationMarker.addTo(leafletMap)
        
        uni.showToast({ title: '定位成功', icon: 'success' })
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
function renderRouteOnMap(routeResponse: RouteResponse) {
  if (!leafletMap || !routeResponse) {
    console.error('地图或路径数据无效')
    return
  }
  
  try {
    // 清空旧路径
    clearRouteLayer()
    
    // 创建新的路径图层
    routeLayer = L.featureGroup()
    
    const { order, segments } = routeResponse
    
    // 获取缓存的OSM数据
    const osmData = uni.getStorageSync('currentOsmData') as OverpassJson
    if (!osmData || !Array.isArray(osmData.elements)) {
      console.error('未找到OSM数据，无法渲染路径')
      uni.showToast({ title: '缺少地图数据，请重新选择景点', icon: 'none' })
      return
    }
    
    // 创建node坐标映射
    const nodeMap = new Map<number, [number, number]>()
    osmData.elements.forEach(element => {
      if (element.type === 'node' && element.lat && element.lon) {
        nodeMap.set(element.id, [element.lat, element.lon])
      }
    })
    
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
        let color = '#3388ff' // 默认蓝色
        if (strategyType.value === 'transport') {
          const vehicleColors = {
            walk: '#3388ff',
            bike: '#ff9800',
            shuttle: '#4caf50'
          }
          color = vehicleColors[segment.vehicle] || '#3388ff'
        }
        
        const polyline = L.polyline(coordinates, {
          color: color,
          weight: 4,
          opacity: 0.8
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
    order.forEach((nodeId, i) => {
      const coord = nodeMap.get(nodeId)
      if (!coord) {
        console.warn(`节点 ${nodeId} 没有坐标数据`)
        return
      }
      
      validMarkers++
      
      let color = '#54cb77' // 默认绿色（起点）
      let iconClass = 'start-marker'
      
      if (i === order.length - 1) {
        color = '#ff5b63' // 红色（终点）
        iconClass = 'end-marker'
      } else if (i > 0 && i < order.length - 1) {
        color = '#0088ff' // 蓝色（途经点）
        iconClass = 'waypoint-marker'
      }
      
      // 创建自定义图标
      const icon = L.divIcon({
        className: `custom-marker ${iconClass}`,
        html: `<div style="background: ${color}; width: 12px; height: 12px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>`,
        iconSize: [16, 16],
        iconAnchor: [8, 8]
      })
      
      const marker = L.marker(coord, { icon })
      routeLayer.addLayer(marker)
    })
    
    if (validMarkers === 0) {
      console.error('没有有效的标记可以渲染')
      uni.showToast({ title: '路径节点数据无效', icon: 'none' })
      return
    }
    
    // 将路径图层添加到地图
    leafletMap.addLayer(routeLayer)
    
    // 适配地图视野到路径范围
    if (routeLayer.getBounds().isValid()) {
      leafletMap.fitBounds(routeLayer.getBounds(), { padding: [24, 24], maxZoom: 18 })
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
  height: 100vh;
  overflow: hidden;
  background: #e7edf1;
  position: relative;
  display: flex;
  flex-direction: column;
  box-sizing: border-box;
}

.map-area {
  flex: 6;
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
  position: absolute;
  right: 30rpx;
  bottom: 18rpx;
  width: 52rpx;
  height: 52rpx;
  border-radius: 9rpx;
  background: #fff;
  box-shadow: 0 0 4rpx rgba(0, 0, 0, 0.25), inset 0 0 4rpx rgba(0, 0, 0, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2;
}

.radar-icon {
  font-size: 30rpx;
  color: #333;
  line-height: 1;
}

.content-area {
  flex: 4;
  min-height: 0;
  padding: 16rpx 32rpx calc(180rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 12rpx;
  box-sizing: border-box;
  overflow: hidden;
}

.panel-group {
  width: 100%;
  border-radius: 24rpx;
  background: #ffffff;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.06);
  padding: 16rpx;
  box-sizing: border-box;
  flex: 0 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 12rpx;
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
  padding: 12rpx 80rpx 12rpx 32rpx;
  box-sizing: border-box;
  min-height: 100rpx;
}

.route-line {
  position: absolute;
  left: 16rpx;
  top: 28rpx;
  bottom: 28rpx;
  border-left: 1rpx dashed #d0d0d0;
}

.route-point {
  position: absolute;
  left: 11rpx;
  width: 10rpx;
  height: 10rpx;
  border-radius: 50%;
}

.route-point.start { top: 22rpx; background: #34c759; }
.route-point.end { bottom: 22rpx; background: #ff3b30; }

.route-row {
  height: 36rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.routeName {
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
  font-size: 22rpx;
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

.path-section {
  position: relative;
  flex: 1 1 auto;
  min-height: 0;
  padding-right: 170rpx;
  box-sizing: border-box;
}

.path-list {
  flex: 1;
  min-height: 0;
  padding: 8rpx 0;
  overflow-y: auto;
}

.path-row {
  min-height: 60rpx;
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  padding: 10rpx 0;
  border-bottom: 1rpx solid #f2f2f7;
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
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 48rpx;
  padding: 16rpx;
}

.result-distance,
.result-time {
  font-size: 28rpx;
  font-weight: 600;
  color: #007aff;
  line-height: 1;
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

.input-bar-bottom {
  margin-top: auto;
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

.tabbar {
  position: fixed;
  left: 45rpx;
  right: 45rpx;
  bottom: calc(40rpx + env(safe-area-inset-bottom));
  height: 100rpx;
  display: flex;
  justify-content: space-around;
  align-items: center;
  z-index: 10;
}

.tabbar-bg {
  position: absolute;
  inset: 0;
  border-radius: 999rpx;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(20rpx);
  box-shadow: 0 15rpx 50rpx rgba(0, 0, 0, 0.12);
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
