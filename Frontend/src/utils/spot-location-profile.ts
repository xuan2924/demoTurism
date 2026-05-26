import type { OverpassJson } from './osm-render'

export interface SpotLocationProfile {
  minLat: number
  maxLat: number
  minLon: number
  maxLon: number
  center: [number, number]
  radius: number
}

function getDistanceMeters(origin: [number, number], destination: [number, number]) {
  const earthRadiusMeters = 6371000
  const toRadians = (value: number) => (value * Math.PI) / 180
  const lat1 = toRadians(origin[0])
  const lat2 = toRadians(destination[0])
  const deltaLat = lat2 - lat1
  const deltaLon = toRadians(destination[1] - origin[1])
  const sinLat = Math.sin(deltaLat / 2)
  const sinLon = Math.sin(deltaLon / 2)
  const haversine =
    sinLat * sinLat + Math.cos(lat1) * Math.cos(lat2) * sinLon * sinLon
  return 2 * earthRadiusMeters * Math.asin(Math.min(1, Math.sqrt(haversine)))
}

export function extractNodeCoordinates(osm: OverpassJson): [number, number][] {
  const coordinates: [number, number][] = []
  osm.elements.forEach((element) => {
    if (element.type !== 'node') return
    if (typeof element.lat !== 'number' || typeof element.lon !== 'number') return
    coordinates.push([element.lat, element.lon])
  })
  return coordinates
}

export function buildSpotLocationProfile(osm: OverpassJson): SpotLocationProfile | null {
  const coordinates = extractNodeCoordinates(osm)
  if (!coordinates.length) {
    return null
  }

  const latitudes = coordinates.map(([lat]) => lat)
  const longitudes = coordinates.map(([, lon]) => lon)
  const centerLat = latitudes.reduce((sum, value) => sum + value, 0) / latitudes.length
  const centerLon = longitudes.reduce((sum, value) => sum + value, 0) / longitudes.length
  const center: [number, number] = [centerLat, centerLon]
  const radius = coordinates.reduce((maxDistance, coordinate) => {
    return Math.max(maxDistance, getDistanceMeters(center, coordinate))
  }, 0)

  return {
    minLat: Math.min(...latitudes),
    maxLat: Math.max(...latitudes),
    minLon: Math.min(...longitudes),
    maxLon: Math.max(...longitudes),
    center,
    radius,
  }
}
