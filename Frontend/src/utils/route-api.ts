import { buildApiUrl } from './api-base'

export interface RouteRequest {
  spot: string
  origin: number
  destination: number
  waypoints?: number[]
  strategy: 'distance' | 'time' | 'transport'
}

export interface RouteStep {
  distance: number
  duration: number
  vehicle: 'walk' | 'bike' | 'ebike'
  nodeIds: number[]
}

export interface RouteSegment {
  distance: number
  duration: number
  vehicle: 'walk' | 'mixed'
  nodeIds: number[]
  steps: RouteStep[]
}

export interface RouteResponse {
  totalDistance: number
  totalDuration: number
  order: number[]
  segments: RouteSegment[]
}

export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

export async function requestRoute(request: RouteRequest): Promise<RouteResponse> {
  return new Promise((resolve, reject) => {
    // #ifdef H5 || APP-PLUS
    uni.request({
      url: buildApiUrl('/api/route/outdoor'),
      method: 'POST',
      data: request,
      header: {
        'Content-Type': 'application/json',
      },
      success: (res) => {
        const response = res.data as ApiResponse<RouteResponse>
        if (response.code === 200 && response.data) {
          resolve(response.data)
          return
        }
        reject(new Error(response.message || '路径规划失败'))
      },
      fail: () => {
        reject(new Error('网络请求失败'))
      },
    })
    // #endif

    // #ifndef H5 || APP-PLUS
    reject(new Error('当前环境暂不支持路径规划'))
    // #endif
  })
}

export function validateRouteRequest(request: RouteRequest): { valid: boolean; error?: string } {
  if (!request.spot || typeof request.spot !== 'string') {
    return { valid: false, error: '景点名称不能为空' }
  }

  if (!request.origin || typeof request.origin !== 'number') {
    return { valid: false, error: '起点ID不能为空' }
  }

  if (!request.destination || typeof request.destination !== 'number') {
    return { valid: false, error: '终点ID不能为空' }
  }

  if (request.waypoints && (!Array.isArray(request.waypoints) || request.waypoints.length > 5)) {
    return { valid: false, error: '途经点数量不能超过5个' }
  }

  if (!['distance', 'time', 'transport'].includes(request.strategy)) {
    return { valid: false, error: '策略参数无效' }
  }

  return { valid: true }
}
