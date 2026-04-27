import { buildApiUrl } from './api-base'
import type { OverpassJson } from './osm-render'

interface ApiResponse<T> {
  code: number
  message?: string
  data?: T
}

export function requestSpotOsm(name: string): Promise<OverpassJson> {
  return new Promise((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/spots/osm'),
      method: 'GET',
      data: { name },
      success: (res) => {
        const body = res.data as ApiResponse<OverpassJson> | undefined
        if (body?.code === 200 && body.data && Array.isArray(body.data.elements)) {
          resolve(body.data)
          return
        }
        reject(new Error(body?.message || '景点地图加载失败'))
      },
      fail: () => reject(new Error('景点地图加载失败')),
    })
  })
}
