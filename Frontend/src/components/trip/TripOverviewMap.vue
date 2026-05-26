<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, onMounted, shallowRef, watch } from 'vue'

import { requestSpotOsm } from '../../utils/osm-api'
import { buildSpotLocationProfile } from '../../utils/spot-location-profile'

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
// #endif

interface TripOverviewSegment {
  spotName: string
  displayOrder: number
}

interface OverviewPoint extends TripOverviewSegment {
  center: [number, number]
}

const props = defineProps<{
  segments: TripOverviewSegment[]
}>()

const MAP_MARKER_COLORS = ['#2F80ED', '#27AE60', '#F2994A', '#9B51E0', '#EB5757', '#14B8A6', '#F2C94C']
const mapElementId = `trip-overview-map-${Math.random().toString(36).slice(2, 10)}`

const loading = shallowRef(false)
const readyPoints = shallowRef<OverviewPoint[]>([])
const loadError = shallowRef('')
const orderedSegments = computed(() =>
  [...props.segments]
    .filter((segment) => typeof segment.spotName === 'string' && segment.spotName.trim())
    .sort((left, right) => left.displayOrder - right.displayOrder),
)
const hasRenderablePoints = computed(() => readyPoints.value.length > 0)
const overlayText = computed(() => {
  if (loading.value) return '地图加载中'
  if (loadError.value) return loadError.value
  if (!orderedSegments.value.length) return '暂无大景点路线'
  if (!readyPoints.value.length) return '未找到大景点中心点'
  return ''
})

let loadToken = 0

// #ifdef H5 || APP-PLUS
let leafletMap: L.Map | null = null
let overviewLayer: L.FeatureGroup | null = null
// #endif

function refreshMapSize() {
  // #ifdef H5 || APP-PLUS
  if (!leafletMap) return
  setTimeout(() => {
    leafletMap?.invalidateSize(false)
  }, 0)
  setTimeout(() => {
    leafletMap?.invalidateSize(false)
  }, 120)
  // #endif
}

function zoomInMap() {
  // #ifdef H5 || APP-PLUS
  leafletMap?.zoomIn()
  // #endif
}

function zoomOutMap() {
  // #ifdef H5 || APP-PLUS
  leafletMap?.zoomOut()
  // #endif
}

function createMarkerIcon(index: number) {
  const color = MAP_MARKER_COLORS[index % MAP_MARKER_COLORS.length]
  return L.divIcon({
    className: 'trip-overview-marker',
    html: `
      <div style="background:${color};" class="trip-overview-marker-dot">
        <span class="trip-overview-marker-text">${index + 1}</span>
      </div>
    `,
    iconSize: [28, 28],
    iconAnchor: [14, 14],
  })
}

function clearOverviewLayer() {
  // #ifdef H5 || APP-PLUS
  if (overviewLayer && leafletMap) {
    leafletMap.removeLayer(overviewLayer)
  }
  overviewLayer = null
  // #endif
}

function renderOverview() {
  // #ifdef H5 || APP-PLUS
  if (!leafletMap) return

  refreshMapSize()
  clearOverviewLayer()
  if (!readyPoints.value.length) return

  overviewLayer = L.featureGroup()
  const polylinePoints = readyPoints.value.map((point) => point.center)

  if (polylinePoints.length > 1) {
    const polyline = L.polyline(polylinePoints, {
      color: '#2F80ED',
      weight: 3,
      opacity: 0.72,
      dashArray: '10 8',
    })
    overviewLayer.addLayer(polyline)
  }

  readyPoints.value.forEach((point, index) => {
    const marker = L.marker(point.center, { icon: createMarkerIcon(index) })
    marker.bindTooltip(point.spotName, {
      permanent: false,
      direction: 'top',
      offset: [0, -12],
      className: 'trip-overview-tooltip',
    })
    overviewLayer!.addLayer(marker)
  })

  leafletMap.addLayer(overviewLayer)

  if (polylinePoints.length === 1) {
    leafletMap.setView(polylinePoints[0], 15)
    return
  }

  const bounds = overviewLayer.getBounds()
  if (bounds.isValid()) {
    leafletMap.fitBounds(bounds, {
      paddingTopLeft: [20, 20],
      paddingBottomRight: [20, 20],
      maxZoom: 15,
    })
  }
  // #endif
}

async function loadOverviewPoints() {
  const token = ++loadToken
  const segments = orderedSegments.value
  if (!segments.length) {
    readyPoints.value = []
    loadError.value = ''
    renderOverview()
    return
  }

  loading.value = true
  loadError.value = ''

  const points = (await Promise.all(
    segments.map(async (segment) => {
      try {
        const osm = await requestSpotOsm(segment.spotName)
        const profile = buildSpotLocationProfile(osm)
        if (!profile) {
          return null
        }
        return {
          ...segment,
          center: profile.center,
        } satisfies OverviewPoint
      } catch (error) {
        console.warn(`加载大景点中心点失败: ${segment.spotName}`, error)
        return null
      }
    }),
  )).filter((point): point is OverviewPoint => point !== null)

  if (token !== loadToken) {
    return
  }

  readyPoints.value = points
  loadError.value = points.length ? '' : '未找到大景点中心点'
  loading.value = false
  await nextTick()
  renderOverview()
}

function initMap() {
  // #ifdef H5 || APP-PLUS
  if (leafletMap) return
  const container = document.getElementById(mapElementId) as (HTMLElement & { _leaflet_id?: number }) | null
  if (!container) return

  if (container._leaflet_id) {
    container.innerHTML = ''
    delete container._leaflet_id
  }

  leafletMap = L.map(container, {
    zoomControl: false,
    attributionControl: false,
    dragging: true,
    scrollWheelZoom: true,
    doubleClickZoom: true,
    touchZoom: true,
    boxZoom: false,
    keyboard: false,
    tap: false,
  })

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18,
    attribution: '&copy; OpenStreetMap contributors',
  }).addTo(leafletMap)

  leafletMap.setView([39.9042, 116.4074], 11)
  refreshMapSize()
  renderOverview()
  // #endif
}

watch(orderedSegments, () => {
  void loadOverviewPoints()
}, { immediate: true })

onMounted(() => {
  nextTick(() => {
    initMap()
    refreshMapSize()
  })
})

onBeforeUnmount(() => {
  // #ifdef H5 || APP-PLUS
  clearOverviewLayer()
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
  }

  const container = document.getElementById(mapElementId) as (HTMLElement & { _leaflet_id?: number }) | null
  if (container?._leaflet_id) {
    container.innerHTML = ''
    delete container._leaflet_id
  }
  // #endif
})
</script>

<template>
  <view class="overview-card">
    <view class="overview-copy">
      <text class="overview-eyebrow">OVERVIEW MAP</text>
      <text class="overview-title">大景点概览路线</text>
      <text class="overview-subtitle">按大景点顺序直连中心点</text>
    </view>

    <view class="map-frame">
      <!-- #ifdef H5 || APP-PLUS -->
      <view :id="mapElementId" class="leaflet-map"></view>
      <!-- #endif -->
      <view v-if="hasRenderablePoints" class="map-zoom-controls">
        <view class="map-zoom-btn" @click.stop="zoomInMap">
          <text class="map-zoom-symbol">+</text>
        </view>
        <view class="map-zoom-btn" @click.stop="zoomOutMap">
          <text class="map-zoom-symbol">-</text>
        </view>
      </view>
      <view v-if="overlayText" class="map-hint">
        <text class="map-hint-text">{{ overlayText }}</text>
      </view>
      <!-- #ifndef H5 || APP-PLUS -->
      <view v-if="!overlayText" class="map-hint">
        <text class="map-hint-text">当前环境暂不支持地图预览</text>
      </view>
      <!-- #endif -->
    </view>
  </view>
</template>

<style scoped>
.overview-card {
  margin: 18rpx 30rpx 0;
  padding: 24rpx 24rpx 22rpx;
  border-radius: 30rpx;
  background: linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft));
  box-shadow:
    0 14rpx 28rpx var(--app-shadow-color),
    inset 0 1rpx 0 rgba(255, 255, 255, 0.14);
}

.overview-copy {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.overview-eyebrow {
  font-size: 20rpx;
  letter-spacing: 5rpx;
  color: var(--app-text-soft);
}

.overview-title {
  font-size: 30rpx;
  font-weight: 700;
  color: var(--app-text);
}

.overview-subtitle {
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.map-frame {
  position: relative;
  overflow: hidden;
  margin-top: 18rpx;
  height: 260rpx;
  border-radius: 24rpx;
  background:
    linear-gradient(180deg, rgba(219, 236, 252, 0.16), rgba(240, 246, 252, 0.06)),
    var(--app-surface-panel);
  border: 1rpx solid var(--app-border);
}

.leaflet-map {
  width: 100%;
  height: 100%;
}

.map-hint {
  position: absolute;
  left: 18rpx;
  top: 18rpx;
  z-index: 2;
  max-width: calc(100% - 36rpx);
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  background: var(--app-surface-overlay);
  box-shadow: 0 8rpx 18rpx var(--app-shadow-color);
  pointer-events: none;
}

.map-hint-text {
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.map-zoom-controls {
  position: absolute;
  right: 18rpx;
  bottom: 18rpx;
  z-index: 2;
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.map-zoom-btn {
  width: 56rpx;
  height: 56rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--app-surface-elevated);
  box-shadow: 0 10rpx 18rpx var(--app-shadow-color);
}

.map-zoom-symbol {
  font-size: 34rpx;
  line-height: 1;
  font-weight: 600;
  color: var(--app-text);
}

:deep(.trip-overview-marker) {
  background: transparent;
  border: none;
}

:deep(.trip-overview-marker-dot) {
  width: 28px;
  height: 28px;
  border-radius: 999px;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid rgba(255, 255, 255, 0.96);
  box-shadow: 0 4px 10px rgba(37, 52, 71, 0.18);
  box-sizing: border-box;
}

:deep(.trip-overview-marker-text) {
  font-size: 12px;
  line-height: 1;
  color: #ffffff;
  font-weight: 700;
}

:deep(.trip-overview-tooltip) {
  background: var(--app-surface-elevated);
  border: 1px solid var(--app-border);
  border-radius: 999px;
  box-shadow: 0 4px 14px var(--app-shadow-color);
  color: var(--app-text);
  font-size: 12px;
  font-weight: 600;
  padding: 4px 10px;
}

:deep(.trip-overview-tooltip::before) {
  border-top-color: var(--app-surface-elevated);
}
</style>
