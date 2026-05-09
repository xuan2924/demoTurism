<script setup lang="ts">
import { computed, getCurrentInstance, nextTick, onBeforeUnmount, onMounted, watch } from 'vue'

import type { OverpassJson } from '../../utils/osm-render'

const props = defineProps<{
  spotName: string
  osm: OverpassJson | null
  loading: boolean
  errorMessage?: string
}>()

const instance = getCurrentInstance()
const mapElementId = `spot-static-map-${instance?.uid ?? 'default'}`

const statusText = computed(() => {
  if (props.loading) {
    return '地图加载中'
  }
  if (props.errorMessage) {
    return props.errorMessage
  }
  if (!props.osm?.elements?.length) {
    return '暂无地图数据'
  }
  return ''
})

// #ifdef H5 || APP-PLUS
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { renderOsm } from '../../utils/osm-render'

let leafletMap: L.Map | null = null
let osmLayer: L.FeatureGroup | null = null

interface OsmNodeLike {
  type: 'node'
  id: number
  lat: number
  lon: number
  tags?: Record<string, string>
}

interface OsmWayLike {
  type: 'way'
  id: number
  nodes: number[]
  tags?: Record<string, string>
}

interface OsmRelationLike {
  type: 'relation'
  id: number
  members: Array<{
    type: 'node' | 'way' | 'relation'
    ref: number
    role: string
  }>
  tags?: Record<string, string>
}

interface CoordinateFragment {
  coordinates: [number, number][]
  priority: number
}

interface ClusterCandidate {
  coordinates: [number, number][]
  fragmentCount: number
  totalPoints: number
  priorityAverage: number
  diagonalMeters: number
}

function clearOsmLayer() {
  if (leafletMap && osmLayer) {
    leafletMap.removeLayer(osmLayer)
  }
  osmLayer = null
}

function normalizeSpotName(name: string): string {
  return name.trim().replace(/\s+/g, '')
}

function getWayCoordinates(
  way: OsmWayLike,
  nodeMap: Map<number, [number, number]>,
): [number, number][] {
  const coordinates: [number, number][] = []
  for (const nodeId of way.nodes) {
    const coordinate = nodeMap.get(nodeId)
    if (coordinate) {
      coordinates.push(coordinate)
    }
  }
  return coordinates
}

function getFragmentCentroid(coordinates: [number, number][]): [number, number] | null {
  if (!coordinates.length) {
    return null
  }
  let latSum = 0
  let lonSum = 0
  for (const [lat, lon] of coordinates) {
    latSum += lat
    lonSum += lon
  }
  return [latSum / coordinates.length, lonSum / coordinates.length]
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

function getClusterDiagonalMeters(coordinates: [number, number][]): number {
  if (coordinates.length < 2) {
    return 0
  }
  let minLat = coordinates[0][0]
  let maxLat = coordinates[0][0]
  let minLon = coordinates[0][1]
  let maxLon = coordinates[0][1]

  for (const [lat, lon] of coordinates) {
    minLat = Math.min(minLat, lat)
    maxLat = Math.max(maxLat, lat)
    minLon = Math.min(minLon, lon)
    maxLon = Math.max(maxLon, lon)
  }

  return getDistanceMeters([minLat, minLon], [maxLat, maxLon])
}

function collectRelationFragments(
  relation: OsmRelationLike,
  fragments: CoordinateFragment[],
  nodeMap: Map<number, [number, number]>,
  wayMap: Map<number, OsmWayLike>,
  relationMap: Map<number, OsmRelationLike>,
  visitedRelations: Set<number>,
  depth: number = 0,
) {
  if (depth > 2 || visitedRelations.has(relation.id)) {
    return
  }
  visitedRelations.add(relation.id)

  for (const member of relation.members) {
    if (member.type === 'node') {
      const coordinate = nodeMap.get(member.ref)
      if (coordinate) {
        fragments.push({ coordinates: [coordinate], priority: 3 })
      }
      continue
    }

    if (member.type === 'way') {
      const way = wayMap.get(member.ref)
      if (!way) {
        continue
      }
      const coordinates = getWayCoordinates(way, nodeMap)
      if (coordinates.length) {
        fragments.push({ coordinates, priority: 2 })
      }
      continue
    }

    const childRelation = relationMap.get(member.ref)
    if (childRelation) {
      collectRelationFragments(
        childRelation,
        fragments,
        nodeMap,
        wayMap,
        relationMap,
        visitedRelations,
        depth + 1,
      )
    }
  }
}

function pickBestCoordinateCluster(fragments: CoordinateFragment[]): [number, number][] {
  const candidates = fragments
    .map((fragment) => ({
      ...fragment,
      centroid: getFragmentCentroid(fragment.coordinates),
    }))
    .filter(
      (
        fragment,
      ): fragment is CoordinateFragment & {
        centroid: [number, number]
      } => Boolean(fragment.centroid && fragment.coordinates.length),
    )

  if (!candidates.length) {
    return []
  }

  if (candidates.length === 1) {
    return candidates[0].coordinates
  }

  const clusterRadiusMeters = 1500
  const assigned = new Array(candidates.length).fill(false)
  const clusters: ClusterCandidate[] = []

  for (let index = 0; index < candidates.length; index += 1) {
    if (assigned[index]) {
      continue
    }

    assigned[index] = true
    const clusterIndices = [index]

    for (let cursor = 0; cursor < clusterIndices.length; cursor += 1) {
      const sourceIndex = clusterIndices[cursor]
      for (let targetIndex = 0; targetIndex < candidates.length; targetIndex += 1) {
        if (assigned[targetIndex]) {
          continue
        }
        const distance = getDistanceMeters(
          candidates[sourceIndex].centroid,
          candidates[targetIndex].centroid,
        )
        if (distance <= clusterRadiusMeters) {
          assigned[targetIndex] = true
          clusterIndices.push(targetIndex)
        }
      }
    }

    const clusterCoordinates = clusterIndices.flatMap(
      (clusterIndex) => candidates[clusterIndex].coordinates,
    )
    const totalPoints = clusterCoordinates.length
    const prioritySum = clusterIndices.reduce((sum, clusterIndex) => {
      const fragment = candidates[clusterIndex]
      return sum + fragment.priority
    }, 0)

    clusters.push({
      coordinates: clusterCoordinates,
      fragmentCount: clusterIndices.length,
      totalPoints,
      priorityAverage: prioritySum / clusterIndices.length,
      diagonalMeters: getClusterDiagonalMeters(clusterCoordinates),
    })
  }

  clusters.sort((left, right) => {
    if (right.priorityAverage !== left.priorityAverage) {
      return right.priorityAverage - left.priorityAverage
    }
    if (left.diagonalMeters !== right.diagonalMeters) {
      return left.diagonalMeters - right.diagonalMeters
    }
    if (right.fragmentCount !== left.fragmentCount) {
      return right.fragmentCount - left.fragmentCount
    }
    return right.totalPoints - left.totalPoints
  })

  return clusters[0]?.coordinates ?? []
}

function getPreferredSpotBounds(osm: OverpassJson, spotName: string): L.LatLngBounds | null {
  const normalizedSpotName = normalizeSpotName(spotName)
  if (!normalizedSpotName) {
    return null
  }

  const nodeMap = new Map<number, [number, number]>()
  const wayMap = new Map<number, OsmWayLike>()
  const relationMap = new Map<number, OsmRelationLike>()

  for (const element of osm.elements) {
    if (element.type === 'node') {
      nodeMap.set(element.id, [element.lat, element.lon])
      continue
    }
    if (element.type === 'way') {
      wayMap.set(element.id, element)
      continue
    }
    if (element.type === 'relation') {
      relationMap.set(element.id, element)
    }
  }

  const fragments: CoordinateFragment[] = []

  for (const element of osm.elements) {
    const elementName = element.tags?.name
    if (!elementName || normalizeSpotName(elementName) !== normalizedSpotName) {
      continue
    }

    if (element.type === 'node') {
      fragments.push({
        coordinates: [[element.lat, element.lon]],
        priority: 4,
      })
      continue
    }

    if (element.type === 'way') {
      const coordinates = getWayCoordinates(element, nodeMap)
      if (coordinates.length) {
        fragments.push({ coordinates, priority: 3 })
      }
      continue
    }

    collectRelationFragments(
      element,
      fragments,
      nodeMap,
      wayMap,
      relationMap,
      new Set<number>(),
    )
  }

  const preferredCoordinates = pickBestCoordinateCluster(fragments)
  if (!preferredCoordinates.length) {
    return null
  }

  return L.latLngBounds(preferredCoordinates)
}

function disableMapInteractions(map: L.Map) {
  map.dragging.disable()
  map.touchZoom.disable()
  map.doubleClickZoom.disable()
  map.scrollWheelZoom.disable()
  map.boxZoom.disable()
  map.keyboard.disable()

  const tapController = (map as L.Map & { tap?: { disable: () => void } }).tap
  tapController?.disable()
}

function initMap() {
  if (leafletMap) {
    return
  }

  leafletMap = L.map(mapElementId, {
    zoomControl: false,
    attributionControl: true,
    dragging: false,
    scrollWheelZoom: false,
    doubleClickZoom: false,
    boxZoom: false,
    keyboard: false,
    touchZoom: false,
  })

  disableMapInteractions(leafletMap)

  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors',
  }).addTo(leafletMap)
}

function renderStaticMap() {
  if (!leafletMap) {
    return
  }

  clearOsmLayer()

  if (!props.osm?.elements?.length) {
    leafletMap.setView([39.9042, 116.4074], 11)
    return
  }

  osmLayer = renderOsm(leafletMap, props.osm)
  leafletMap.invalidateSize()
  const preferredBounds = getPreferredSpotBounds(props.osm, props.spotName)
  const bounds = preferredBounds && preferredBounds.isValid() ? preferredBounds : osmLayer.getBounds()
  if (bounds.isValid()) {
    leafletMap.fitBounds(bounds, {
      padding: [14, 14],
      maxZoom: 18,
    })
  }
}

watch(
  () => props.osm,
  () => {
    nextTick(() => {
      initMap()
      renderStaticMap()
    })
  },
)

onMounted(() => {
  nextTick(() => {
    initMap()
    renderStaticMap()
  })
})

onBeforeUnmount(() => {
  clearOsmLayer()
  if (leafletMap) {
    leafletMap.remove()
    leafletMap = null
  }
})
// #endif
</script>

<template>
  <view class="map-card">
    <view class="map-head">
      <text class="map-eyebrow">SCENIC REGION</text>
      <text class="map-title">{{ spotName || '景区区域' }}</text>
    </view>

    <view class="map-shell">
      <!-- #ifdef H5 || APP-PLUS -->
      <view :id="mapElementId" class="leaflet-map"></view>
      <!-- #endif -->

      <!-- #ifndef H5 || APP-PLUS -->
      <view class="map-fallback"></view>
      <!-- #endif -->

      <view v-if="statusText" class="map-status">
        <text class="map-status-text">{{ statusText }}</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.map-card {
  position: relative;
  padding: calc(var(--status-bar-height) + 132rpx) 24rpx 20rpx;
  background:
    radial-gradient(circle at 18% 12%, rgba(118, 184, 255, 0.34), rgba(118, 184, 255, 0) 34%),
    radial-gradient(circle at 82% 14%, rgba(153, 212, 255, 0.26), rgba(153, 212, 255, 0) 30%),
    linear-gradient(180deg, var(--spot-bg-top) 0%, var(--spot-bg-mid) 100%);
}

.map-head {
  position: absolute;
  top: calc(var(--status-bar-height) + 16rpx);
  left: 110rpx;
  right: 110rpx;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
  text-align: center;
  pointer-events: none;
}

.map-eyebrow {
  font-size: 20rpx;
  font-weight: 700;
  letter-spacing: 4rpx;
  color: var(--spot-muted);
}

.map-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 40rpx;
  line-height: 1.18;
  font-weight: 650;
  color: var(--spot-ink-strong);
}

.map-shell {
  position: relative;
  height: 360rpx;
  overflow: hidden;
  border-radius: 28rpx;
  border: 2rpx solid var(--spot-border);
  box-shadow: 0 20rpx 40rpx rgba(66, 110, 178, 0.14);
  background:
    linear-gradient(24deg, rgba(93, 160, 255, 0.12) 2rpx, transparent 2rpx) 0 0 / 180rpx 94rpx,
    linear-gradient(90deg, rgba(146, 201, 255, 0.12) 2rpx, transparent 2rpx) 0 0 / 132rpx 132rpx,
    #dfeafb;
}

.leaflet-map,
.map-fallback {
  position: absolute;
  inset: 0;
}

.map-status {
  position: absolute;
  left: 18rpx;
  right: 18rpx;
  bottom: 18rpx;
  padding: 16rpx 18rpx;
  border-radius: 18rpx;
  background: rgba(13, 48, 94, 0.76);
  backdrop-filter: blur(8rpx);
}

.map-status-text {
  font-size: 24rpx;
  line-height: 1.4;
  color: #f3f8ff;
}
</style>
