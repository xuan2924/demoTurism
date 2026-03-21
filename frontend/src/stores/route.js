import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useRouteStore = defineStore('route', () => {
  const currentRoute = ref(null)
  const routeHistory = ref([])
  const routeStrategy = ref('distance') // distance, time, multimodal
  const routeVehicle = ref('walk') // walk, bike, cart
  const returnToStart = ref(false)
  const isPlanning = ref(false)
  const routeError = ref(null)

  const hasRoute = computed(() => !!currentRoute.value)
  const totalDistance = computed(() => {
    return currentRoute.value?.total_distance || 0
  })
  const totalTime = computed(() => {
    return currentRoute.value?.total_time || 0
  })

  const setRouteStrategy = (strategy) => {
    routeStrategy.value = strategy
  }

  const setRouteVehicle = (vehicle) => {
    routeVehicle.value = vehicle
  }

  const setReturnToStart = (returnStart) => {
    returnToStart.value = returnStart
  }

  const setCurrentRoute = (route) => {
    currentRoute.value = route
    if (route) {
      // 添加到历史记录
      const historyItem = {
        id: Date.now(),
        route: { ...route },
        strategy: routeStrategy.value,
        vehicle: routeVehicle.value,
        returnToStart: returnToStart.value,
        timestamp: new Date().toISOString()
      }
      routeHistory.value.unshift(historyItem)
      
      // 限制历史记录数量
      if (routeHistory.value.length > 10) {
        routeHistory.value = routeHistory.value.slice(0, 10)
      }
    }
  }

  const clearRoute = () => {
    currentRoute.value = null
    routeError.value = null
  }

  const setPlanning = (planning) => {
    isPlanning.value = planning
  }

  const setRouteError = (error) => {
    routeError.value = error
  }

  const clearRouteError = () => {
    routeError.value = null
  }

  const removeFromHistory = (historyId) => {
    const index = routeHistory.value.findIndex(item => item.id === historyId)
    if (index >= 0) {
      routeHistory.value.splice(index, 1)
    }
  }

  const clearHistory = () => {
    routeHistory.value = []
  }

  const loadRouteFromHistory = (historyItem) => {
    setCurrentRoute(historyItem.route)
    setRouteStrategy(historyItem.strategy)
    setRouteVehicle(historyItem.vehicle)
    setReturnToStart(historyItem.returnToStart)
  }

  const getRouteColor = (roadType) => {
    const colorMap = {
      walk: '#2E75B6',
      bike: '#1D6A39',
      cart: '#E67E22'
    }
    return colorMap[roadType] || '#2E75B6'
  }

  const formatDistance = (distance) => {
    if (distance < 1000) {
      return `${Math.round(distance)}m`
    } else {
      return `${(distance / 1000).toFixed(1)}km`
    }
  }

  const formatTime = (seconds) => {
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    
    if (hours > 0) {
      return `${hours}h ${minutes}m`
    } else {
      return `${minutes}m`
    }
  }

  return {
    currentRoute,
    routeHistory,
    routeStrategy,
    routeVehicle,
    returnToStart,
    isPlanning,
    routeError,
    hasRoute,
    totalDistance,
    totalTime,
    setRouteStrategy,
    setRouteVehicle,
    setReturnToStart,
    setCurrentRoute,
    clearRoute,
    setPlanning,
    setRouteError,
    clearRouteError,
    removeFromHistory,
    clearHistory,
    loadRouteFromHistory,
    getRouteColor,
    formatDistance,
    formatTime
  }
})
