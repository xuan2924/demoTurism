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
      <view class="radar-btn"><text class="radar-icon">⌖</text></view>
    </view>

    <view class="content-area">
      <view class="panel-group">
        <view class="route-card">
          <view class="route-box">
            <view class="route-line"></view>
            <view class="route-point start"></view>
            <view class="route-point end"></view>
            <view class="route-row" v-for="(point, i) in points" :key="i">
              <text class="route-name">{{ point.name }}</text>
              <text class="route-close" v-if="point.closable" @click="removePoint(i)">×</text>
            </view>
            <text class="route-swap">⇅</text>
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
          <view class="strategy-item active"><text class="strategy-text active-text">最短距离</text></view>
          <view class="strategy-item"><text class="strategy-text">最短时间</text></view>
          <view class="strategy-item"><text class="strategy-text">交通工具</text></view>
        </view>

        <view class="path-section">
          <view class="result-box">
            <text class="result-distance">60km</text>
            <text class="result-time">3h 39min</text>
          </view>
          <scroll-view scroll-y class="path-list">
            <view class="path-row" v-for="item in pathList" :key="item.idx" :class="{ first: item.idx === 1 }">
              <view class="idx">{{ item.idx }}</view>
              <view class="path-main">
                <text class="path-name">{{ item.name }}</text>
                <text class="path-sub">{{ item.meta }}</text>
              </view>
            </view>
          </scroll-view>
        </view>
      </view>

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
import { ref, shallowRef, watch, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { onShow } from '@dcloudio/uni-app'

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { renderOsm, type OverpassJson } from '../../utils/osm-render'
// #endif

interface RoutePoint {
  name: string
  closable: boolean
}

interface PathItem {
  idx: number
  name: string
  meta: string
}

const MAX_WAYPOINTS = 5
const selectedSpotName = shallowRef('')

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
        resetToTiananmen()
        return
      }
      clearOsmLayer()
      try {
        osmLayer = renderOsm(leafletMap, body.data)
        const bounds = osmLayer.getBounds()
        if (bounds.isValid()) {
          leafletMap.fitBounds(bounds, { padding: [24, 24], maxZoom: 18 })
        } else {
          resetToTiananmen()
        }
      } catch (e) {
        resetToTiananmen()
      }
    },
    fail: () => {
      resetToTiananmen()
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
})

onBeforeUnmount(() => {
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
    osmLayer = null
  }
})
// #endif

const points = ref<RoutePoint[]>([
  { name: '我的位置', closable: false },
  { name: '北京航空航天大学', closable: true },
  { name: '北京大学', closable: true },
  { name: '北京邮电大学', closable: false },
])

const pathList: PathItem[] = [
  { idx: 1, name: '我的位置——北京航空航天大学', meta: '20km  1h13min' },
  { idx: 2, name: '北京航空航天大学——北京大学', meta: '20km  1h13min' },
  { idx: 3, name: '北京大学——北京邮电大学', meta: '20km  1h13min' },
]

onShow(() => {
  selectedSpotName.value = uni.getStorageSync('selectedSpot') || ''
})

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
  points.value.splice(points.value.length - 1, 0, { name: '新途经点', closable: true })
}

function removePoint(index: number) {
  if (!points.value[index]?.closable) return
  points.value.splice(index, 1)
}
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
  height: 640rpx;
  flex: 0 0 640rpx;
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
  color: #0088ff;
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
  flex: 1;
  min-height: 0;
  padding: 20rpx 45rpx calc(170rpx + env(safe-area-inset-bottom));
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  box-sizing: border-box;
  overflow: hidden;
}

.panel-group {
  width: 100%;
  border-radius: 37rpx;
  background: #f5f5f5;
  box-shadow: 0 0 18rpx rgba(0, 0, 0, 0.25);
  padding: 18rpx 20rpx 24rpx;
  box-sizing: border-box;
  flex: 0 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
}

.route-card {
  display: flex;
  justify-content: space-between;
  align-items: stretch;
  margin-bottom: 18rpx;
}

.route-box {
  width: 486rpx;
  border-radius: 30rpx;
  background: #e5e3e3;
  position: relative;
  padding: 18rpx 110rpx 18rpx 34rpx;
  box-sizing: border-box;
}

.route-line {
  position: absolute;
  left: 22rpx;
  top: 46rpx;
  bottom: 46rpx;
  border-left: 2rpx solid #c1c1c1;
}

.route-point {
  position: absolute;
  left: 15rpx;
  width: 12rpx;
  height: 12rpx;
  border-radius: 50%;
}

.route-point.start { top: 40rpx; background: #54cb77; }
.route-point.end { bottom: 40rpx; background: #ff5b63; }

.route-row {
  height: 56rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.route-name {
  flex: 1;
  min-width: 0;
  font-size: 27rpx;
  line-height: 34rpx;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.route-close {
  margin-left: 12rpx;
  font-size: 30rpx;
  line-height: 1;
  color: #666;
}

.route-swap {
  position: absolute;
  right: 28rpx;
  top: 50%;
  transform: translateY(-50%);
  font-size: 38rpx;
  color: #666;
  line-height: 1;
}

.route-side {
  width: 110rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 36rpx;
  box-sizing: border-box;
}

.spot-btn {
  width: 100%;
  height: 44rpx;
  border-radius: 22rpx;
  background: #0088ff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4rpx 10rpx rgba(0, 136, 255, 0.25);
}

.spot-btn-text {
  font-size: 22rpx;
  line-height: 1;
  color: #fff;
  font-weight: 600;
}

.route-add {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.add-icon {
  width: 48rpx;
  height: 48rpx;
  border-radius: 50%;
  border: 3rpx solid #333;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  justify-content: center;
}

.add-icon-svg {
  width: 28rpx;
  height: 28rpx;
}

.add-text {
  font-size: 25rpx;
  line-height: 1;
  color: #222;
}

.strategy-tabs {
  display: flex;
  justify-content: space-between;
  gap: 8rpx;
  margin-bottom: 18rpx;
}

.strategy-item {
  flex: 1;
  height: 56rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4rpx;
}

.strategy-item.active::after {
  content: '';
  width: 56rpx;
  height: 3rpx;
  border-radius: 2rpx;
  background: #0088ff;
}

.strategy-text {
  font-size: 30rpx;
  font-weight: 600;
  color: #8a8a8a;
  line-height: 1;
}

.strategy-item.active .strategy-text {
  color: #0088ff;
}

.path-section {
  position: relative;
  flex: 1 1 auto;
  min-height: 0;
  padding-right: 170rpx;
  box-sizing: border-box;
}

.path-list {
  height: 100%;
}

.path-row {
  min-height: 76rpx;
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
  margin-top: 40rpx;
}

.path-row:first-child {
  margin-top: 0;
}

.idx {
  width: 34rpx;
  height: 34rpx;
  border-radius: 9rpx;
  border: 2rpx solid #dfdfdf;
  font-size: 26rpx;
  font-weight: 600;
  color: #111;
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 0 0 34rpx;
  margin-top: 4rpx;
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
  font-size: 29rpx;
  line-height: 36rpx;
  color: #000;
}

.path-sub {
  margin-top: 10rpx;
  font-size: 28rpx;
  line-height: 34rpx;
  color: #727272;
}

.result-box {
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 150rpx;
  height: 120rpx;
  border-radius: 15rpx;
  background: #cce6fa;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
}

.result-distance,
.result-time {
  font-size: 30rpx;
  color: #0088ff;
  font-weight: 600;
  line-height: 1;
}

.input-bar {
  width: 100%;
  height: 90rpx;
  border-radius: 28rpx;
  background: #fff;
  box-shadow: 0 0 32rpx rgba(0, 0, 0, 0.22);
  padding: 0 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex: 0 0 90rpx;
  box-sizing: border-box;
}

.input-bar-bottom {
  margin-top: auto;
}

.ask-text {
  font-size: 30rpx;
  color: #727272;
  line-height: 1;
}

.ask-actions {
  display: flex;
  align-items: center;
  gap: 20rpx;
}

.round-btn {
  width: 56rpx;
  height: 56rpx;
  border-radius: 50%;
  border: 2rpx solid #c0c0c0;
  background: #ffffff;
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
  color: #0088ff;
}

</style>
