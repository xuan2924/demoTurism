// 路径规划API相关接口

export interface RouteRequest {
  spot: string
  origin: number
  destination: number
  waypoints?: number[]
  strategy: 'distance' | 'time' | 'transport'
}

export interface RouteSegment {
  distance: number
  duration: number
  vehicle: 'walk' | 'bike' | 'shuttle'
  nodeIds: number[]
}

export interface RouteResponse {
  totalDistance: number
  totalDuration: number
  order: number[]
  segments: RouteSegment[]
}

export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T | null
}

// #ifdef H5 || APP-PLUS
const BACKEND_API_BASE = (import.meta.env.VITE_BACKEND_API_BASE as string | undefined) || 'http://localhost:8080'
// #endif

/**
 * 调用路径规划API
 * @param request 路径规划请求参数
 * @returns Promise<RouteResponse>
 */
export async function requestRoute(request: RouteRequest): Promise<RouteResponse> {
  return new Promise((resolve, reject) => {
    // #ifdef H5 || APP-PLUS
    uni.request({
      url: `${BACKEND_API_BASE}/api/route/outdoor`,
      method: 'POST',
      data: request,
      header: {
        'Content-Type': 'application/json'
      },
      success: (res) => {
        const response = res.data as ApiResponse<RouteResponse>
        if (response.code === 200 && response.data) {
          resolve(response.data)
        } else {
          reject(new Error(response.message || '路径规划失败'))
        }
      },
      fail: (error) => {
        reject(new Error('网络请求失败'))
      }
    })
    // #endif
    
    // #ifndef H5 || APP-PLUS
    // 小程序环境下的模拟实现
    setTimeout(() => {
      // Mock 数据用于小程序独立开发测试
      const mockResponse: RouteResponse = {
        totalDistance: 5000 + Math.floor(Math.random() * 5000),
        totalDuration: 1200 + Math.floor(Math.random() * 1200),
        order: [request.origin, ...(request.waypoints || []), request.destination],
        segments: [
          {
            distance: 2000 + Math.floor(Math.random() * 2000),
            duration: 600 + Math.floor(Math.random() * 600),
            vehicle: 'walk',
            nodeIds: [request.origin, request.destination]
          }
        ]
      }
      resolve(mockResponse)
    }, 300)
    // #endif
  })
}

/**
 * 验证路径规划请求参数
 * @param request 请求参数
 * @returns 验证结果
 */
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
