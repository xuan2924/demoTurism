<template>
  <div class="map-container">
    <div ref="mapContainer" class="map-canvas"></div>
    
    <!-- 地图控制按钮 -->
    <div class="map-controls">
      <el-button-group>
        <el-button size="small" @click="resetView">
          <el-icon><Refresh /></el-icon>
        </el-button>
        <el-button size="small" @click="toggleFullscreen">
          <el-icon><FullScreen /></el-icon>
        </el-button>
      </el-button-group>
    </div>

    <!-- 图层控制 -->
    <div class="layer-controls">
      <el-card size="small">
        <template #header>
          <span>图层控制</span>
        </template>
        <el-space direction="vertical" size="small">
          <el-checkbox 
            v-model="mapStore.mapLayers.places"
            @change="toggleLayer('places')"
          >
            景点标注
          </el-checkbox>
          <el-checkbox 
            v-model="mapStore.mapLayers.routes"
            @change="toggleLayer('routes')"
          >
            路线显示
          </el-checkbox>
          <el-checkbox 
            v-model="mapStore.mapLayers.facilities"
            @change="toggleLayer('facilities')"
          >
            设施标注
          </el-checkbox>
        </el-space>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useMapStore } from '@/stores/map'
import { useRouteStore } from '@/stores/route'
import L from 'leaflet'
import { Refresh, FullScreen } from '@element-plus/icons-vue'

const props = defineProps({
  center: {
    type: Array,
    default: () => [39.9042, 116.4074]
  },
  zoom: {
    type: Number,
    default: 13
  },
  places: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['mapReady', 'placeClick', 'routeUpdate'])

const mapContainer = ref(null)
const mapStore = useMapStore()
const routeStore = useRouteStore()

let map = null
let markers = {}
let routeLayers = []

// 修复Leaflet默认图标问题
const fixLeafletIcon = () => {
  delete L.Icon.Default.prototype._getIconUrl
  L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon-2x.png',
    iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-icon.png',
    shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/images/marker-shadow.png',
  })
}

// 初始化地图
const initMap = () => {
  if (!mapContainer.value) return

  fixLeafletIcon()
  
  map = L.map(mapContainer.value, {
    center: props.center,
    zoom: props.zoom,
    zoomControl: true
  })

  // 添加地图图层
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '© OpenStreetMap contributors',
    maxZoom: 19
  }).addTo(map)

  // 保存地图实例到store
  mapStore.setMapInstance(map)
  
  // 地图点击事件
  map.on('click', (e) => {
    console.log('地图点击位置:', e.latlng)
  })

  emit('mapReady', map)
}

// 创建景点标记
const createPlaceMarker = (place) => {
  const icon = L.divIcon({
    className: 'custom-marker',
    html: `
      <div class="marker-icon ${place.type || 'place'}">
        <i class="marker-icon-symbol"></i>
        <span class="marker-label">${place.name}</span>
      </div>
    `,
    iconSize: [30, 30],
    iconAnchor: [15, 30],
    popupAnchor: [0, -30]
  })

  const marker = L.marker([place.lat, place.lng], { icon })
  
  // 创建弹出窗口内容
  const popupContent = `
    <div class="place-popup">
      <h4>${place.name}</h4>
      <p class="place-category">${place.category} ${place.type ? `(${place.type})` : ''}</p>
      <p class="place-rating">评分: ${place.rating || '暂无'}</p>
      ${place.city ? `<p class="place-city">城市: ${place.city}</p>` : ''}
      <button onclick="window.selectPlace(${place.id})">选择此地点</button>
    </div>
  `
  
  marker.bindPopup(popupContent)
  
  // 点击事件
  marker.on('click', () => {
    emit('placeClick', place)
  })

  return marker
}

// 更新景点标记
const updatePlaceMarkers = () => {
  // 清除现有标记
  Object.values(markers).forEach(marker => {
    map.removeLayer(marker)
  })
  markers = {}

  if (!mapStore.mapLayers.places) return

  // 添加新标记
  props.places.forEach(place => {
    const marker = createPlaceMarker(place)
    marker.addTo(map)
    markers[place.id] = marker
  })
}

// 绘制路线
const drawRoute = (route) => {
  if (!map || !route || !route.segments) return

  // 清除现有路线
  clearRoute()

  const colorMap = {
    walk: '#2E75B6',
    bike: '#1D6A39', 
    cart: '#E67E22'
  }

  route.segments.forEach(segment => {
    const color = colorMap[segment.road_type] || '#2E75B6'
    
    // 直接使用segment中携带的坐标
    const fromLat = segment.from_lat
    const fromLng = segment.from_lng
    const toLat = segment.to_lat
    const toLng = segment.to_lng

    if (fromLat == null || fromLng == null || toLat == null || toLng == null) {
      console.warn('找不到地点坐标:', { from: segment.from, to: segment.to })
      return
    }
    
    // 创建路线坐标
    const latlngs = [
      [fromLat, fromLng],
      [toLat, toLng]
    ]

    // 绘制路线
    const polyline = L.polyline(latlngs, {
      color: color,
      weight: 4,
      opacity: 0.8
    })

    polyline.addTo(map)
    routeLayers.push(polyline)

    // 添加路线方向箭头（简化版本，不依赖polylineDecorator）
    const midPoint = [
      (fromLat + toLat) / 2,
      (fromLng + toLng) / 2
    ]
    
    const arrowMarker = L.divIcon({
      className: 'route-arrow',
      html: `<div style="color: ${color}; font-size: 16px; transform: rotate(${getArrowAngle(fromLng, fromLat, toLng, toLat)}deg);">➤</div>`,
      iconSize: [16, 16],
      iconAnchor: [8, 8]
    })
    
    const arrowMarkerLayer = L.marker(midPoint, { icon: arrowMarker })
    arrowMarkerLayer.addTo(map)
    routeLayers.push(arrowMarkerLayer)
  })

  // 调整地图视野以包含整个路线
  if (routeLayers.length > 0) {
    // 过滤出有效的路线图层（polyline类型）
    const validRouteLayers = routeLayers.filter(layer => layer.getLatLngs && typeof layer.getLatLngs === 'function')
    
    if (validRouteLayers.length > 0) {
      const group = new L.featureGroup(validRouteLayers)
      map.fitBounds(group.getBounds().pad(0.1))
    }
  }

  emit('routeUpdate', route)
}

// 计算箭头角度
const getArrowAngle = (fromLng, fromLat, toLng, toLat) => {
  const dx = toLng - fromLng
  const dy = toLat - fromLat
  const angle = Math.atan2(dy, dx) * 180 / Math.PI
  return angle - 90
}

// 清除路线
const clearRoute = () => {
  routeLayers.forEach(layer => {
    map.removeLayer(layer)
  })
  routeLayers = []
}

// 重置视图
const resetView = () => {
  if (map) {
    map.setView(props.center, props.zoom)
  }
}

// 切换全屏
const toggleFullscreen = () => {
  const mapContainer = document.querySelector('.map-container')
  if (!document.fullscreenElement) {
    mapContainer.requestFullscreen()
  } else {
    document.exitFullscreen()
  }
}

// 切换图层
const toggleLayer = (layerName) => {
  mapStore.toggleLayer(layerName)
  
  if (layerName === 'places') {
    updatePlaceMarkers()
  } else if (layerName === 'routes' && routeStore.currentRoute) {
    if (mapStore.mapLayers.routes) {
      drawRoute(routeStore.currentRoute)
    } else {
      clearRoute()
    }
  }
}

// 全局选择地点函数
window.selectPlace = (placeId) => {
  const place = props.places.find(p => p.id === placeId)
  if (place) {
    emit('placeClick', place)
    mapStore.flyToPlace(place)
  }
}

// 监听props变化
watch(() => props.places, updatePlaceMarkers, { deep: true })

// 监听路线变化
watch(() => routeStore.currentRoute, (newRoute) => {
  if (newRoute && mapStore.mapLayers.routes) {
    drawRoute(newRoute)
  } else {
    clearRoute()
  }
}, { deep: true })

onMounted(() => {
  initMap()
  updatePlaceMarkers()
})

onUnmounted(() => {
  if (map) {
    map.remove()
  }
})
</script>

<style lang="scss" scoped>
.map-container {
  position: relative;
  height: 100%;
  width: 100%;
}

.map-canvas {
  height: 100%;
  width: 100%;
}

.map-controls {
  position: absolute;
  top: 10px;
  right: 10px;
  z-index: 1000;
}

.layer-controls {
  position: absolute;
  top: 10px;
  left: 10px;
  z-index: 1000;
  min-width: 150px;
}

:deep(.custom-marker) {
  background: transparent;
  border: none;
  
  .marker-icon {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: bold;
    color: white;
    position: relative;
    
    &.scenic {
      background: #409EFF;
    }
    
    &.building {
      background: #67C23A;
    }
    
    &.facility {
      background: #E6A23C;
    }
    
    &.junction {
      background: #909399;
    }
    
    &.place {
      background: #F56C6C;
    }
  }
  
  .marker-label {
    position: absolute;
    top: -20px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(0, 0, 0, 0.7);
    color: white;
    padding: 2px 6px;
    border-radius: 3px;
    font-size: 12px;
    white-space: nowrap;
    pointer-events: none;
  }
}

:deep(.place-popup) {
  min-width: 200px;
  
  h4 {
    margin: 0 0 8px 0;
    color: #303133;
  }
  
  .place-category {
    color: #909399;
    font-size: 12px;
    margin: 4px 0;
  }
  
  .place-rating {
    color: #E6A23C;
    font-size: 12px;
    margin: 4px 0;
  }
  
  button {
    background: #409EFF;
    color: white;
    border: none;
    padding: 4px 8px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 12px;
    
    &:hover {
      background: #337ecc;
    }
  }
}
</style>
