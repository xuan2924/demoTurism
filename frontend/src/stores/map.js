import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useMapStore = defineStore('map', () => {
  const mapInstance = ref(null)
  const currentCenter = ref([39.9042, 116.4074]) // 默认北京坐标
  const currentZoom = ref(13)
  const selectedPlace = ref(null)
  const places = ref([])
  const mapLayers = ref({
    places: true,
    routes: true,
    facilities: true
  })

  const hasMap = computed(() => !!mapInstance.value)

  const setMapInstance = (map) => {
    mapInstance.value = map
  }

  const setCenter = (center) => {
    currentCenter.value = center
    if (mapInstance.value) {
      mapInstance.value.setView(center, currentZoom.value)
    }
  }

  const setZoom = (zoom) => {
    currentZoom.value = zoom
    if (mapInstance.value) {
      mapInstance.value.setZoom(zoom)
    }
  }

  const setSelectedPlace = (place) => {
    selectedPlace.value = place
  }

  const setPlaces = (newPlaces) => {
    places.value = newPlaces
  }

  const addPlace = (place) => {
    const existingIndex = places.value.findIndex(p => p.id === place.id)
    if (existingIndex >= 0) {
      places.value[existingIndex] = place
    } else {
      places.value.push(place)
    }
  }

  const toggleLayer = (layerName) => {
    if (mapLayers.value.hasOwnProperty(layerName)) {
      mapLayers.value[layerName] = !mapLayers.value[layerName]
    }
  }

  const flyToPlace = (place) => {
    if (place?.lat && place?.lng && mapInstance.value) {
      mapInstance.value.flyTo([place.lat, place.lng], 16)
      setSelectedPlace(place)
    }
  }

  const clearSelection = () => {
    selectedPlace.value = null
  }

  const resetMap = () => {
    setCenter([39.9042, 116.4074])
    setZoom(13)
    clearSelection()
  }

  return {
    mapInstance,
    currentCenter,
    currentZoom,
    selectedPlace,
    places,
    mapLayers,
    hasMap,
    setMapInstance,
    setCenter,
    setZoom,
    setSelectedPlace,
    setPlaces,
    addPlace,
    toggleLayer,
    flyToPlace,
    clearSelection,
    resetMap
  }
})
