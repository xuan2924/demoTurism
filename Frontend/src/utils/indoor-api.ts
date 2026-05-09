import { buildApiUrl } from './api-base'

export type IndoorStrategyType = 'distance' | 'time' | 'transport'

export interface IndoorBuilding {
  id: string
  name: string
  floors: string[]
}

export interface IndoorNode {
  id: number
  name: string
  type: string
  floor: string
  lat: number
  lon: number
  connectedEdgeIds: number[]
}

export interface IndoorEdge {
  id: number
  startNode: number
  endNode: number
  distance: number
  walkSpeed: number
  bikeSpeed: number
  ebikeSpeed: number
}

export interface IndoorMap {
  buildingId: string
  buildingName: string
  floors: string[]
  nodes: IndoorNode[]
  edges: IndoorEdge[]
}

export interface IndoorRouteRequest {
  buildingId: string
  origin: number
  destination: number
  waypoints?: number[]
  strategy: IndoorStrategyType
}

export interface IndoorRouteStep {
  type: 'walk' | 'elevator'
  fromFloor: string
  toFloor: string
  nodeIds: number[]
  distance: number
  duration: number
}

export interface IndoorRouteSegment {
  distance: number
  duration: number
  vehicle: 'walk'
  nodeIds: number[]
  steps: IndoorRouteStep[]
}

export interface IndoorRouteResponse {
  totalDistance: number
  totalDuration: number
  order: number[]
  segments: IndoorRouteSegment[]
}

interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

function requestJson<T>(options: UniApp.RequestOptions): Promise<T> {
  return new Promise((resolve, reject) => {
    uni.request({
      ...options,
      success: (res) => {
        const response = res.data as ApiResponse<T>
        if (response.code === 200 && response.data !== null) {
          resolve(response.data)
          return
        }
        reject(new Error(response.message || '请求失败'))
      },
      fail: () => reject(new Error('网络请求失败')),
    })
  })
}

export function requestIndoorBuildings(): Promise<IndoorBuilding[]> {
  return requestJson<IndoorBuilding[]>({
    url: buildApiUrl('/api/indoor/buildings'),
    method: 'GET',
  })
}

export function requestIndoorMap(buildingId: string): Promise<IndoorMap> {
  return requestJson<IndoorMap>({
    url: buildApiUrl(`/api/indoor/buildings/${encodeURIComponent(buildingId)}/map`),
    method: 'GET',
  })
}

export function requestIndoorRoute(request: IndoorRouteRequest): Promise<IndoorRouteResponse> {
  return requestJson<IndoorRouteResponse>({
    url: buildApiUrl('/api/route/indoor'),
    method: 'POST',
    data: request,
    header: {
      'Content-Type': 'application/json',
    },
  })
}

export function validateIndoorRouteRequest(request: IndoorRouteRequest): { valid: boolean; error?: string } {
  if (!request.buildingId || typeof request.buildingId !== 'string') {
    return { valid: false, error: '室内建筑不能为空' }
  }

  if (typeof request.origin !== 'number') {
    return { valid: false, error: '起点不能为空' }
  }

  if (typeof request.destination !== 'number') {
    return { valid: false, error: '终点不能为空' }
  }

  if (request.waypoints && (!Array.isArray(request.waypoints) || request.waypoints.length > 5)) {
    return { valid: false, error: '途经点数量不能超过 5 个' }
  }

  if (!['distance', 'time', 'transport'].includes(request.strategy)) {
    return { valid: false, error: '策略参数无效' }
  }

  return { valid: true }
}
