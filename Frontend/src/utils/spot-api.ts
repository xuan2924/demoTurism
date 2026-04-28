import { buildApiUrl } from './api-base'

export interface SpotItem {
  name: string
  initial: string
}

export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

interface CacheItem<T> {
  data: T
  timestamp: number
  expireTime: number
}

function getCache<T>(key: string): T | null {
  try {
    const cached = uni.getStorageSync(`cache_${key}`) as CacheItem<T>
    if (!cached) return null
    if (Date.now() > cached.timestamp + cached.expireTime) {
      uni.removeStorageSync(`cache_${key}`)
      return null
    }
    return cached.data
  } catch {
    return null
  }
}

function setCache<T>(key: string, data: T, expireTime: number): void {
  try {
    uni.setStorageSync(`cache_${key}`, { data, timestamp: Date.now(), expireTime })
  } catch {
    // ignore storage errors
  }
}

export async function getHotSpots(topK: number = 10): Promise<string[]> {
  const cacheKey = `hotSpots_${topK}`
  const cached = getCache<string[]>(cacheKey)
  if (cached) return cached

  const res = await new Promise<ApiResponse<{ name: string }[]>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/spots/hot'),
      method: 'GET',
      data: { topK },
      success: (response) => resolve(response.data as ApiResponse<{ name: string }[]>),
      fail: () => reject(new Error('热门景点加载失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '热门景点加载失败')
  }

  const result = res.data.map((item) => item.name)
  setCache(cacheKey, result, 30 * 60 * 1000)
  return result
}

export async function getAllSpots(): Promise<SpotItem[]> {
  const cacheKey = 'allSpots'
  const cached = getCache<SpotItem[]>(cacheKey)
  if (cached) return cached

  const res = await new Promise<ApiResponse<SpotItem[]>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/spots/all'),
      method: 'GET',
      success: (response) => resolve(response.data as ApiResponse<SpotItem[]>),
      fail: () => reject(new Error('景点列表加载失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '景点列表加载失败')
  }

  setCache(cacheKey, res.data, 60 * 60 * 1000)
  return res.data
}

export async function getNearestSpot(lat: number, lon: number): Promise<string> {
  const res = await new Promise<ApiResponse<{ name: string }>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/spots/nearest'),
      method: 'GET',
      data: { lat, lon },
      success: (response) => {
        if (response.statusCode === 404) {
          reject(new Error('您当前不在支持的景区中'))
          return
        }
        resolve(response.data as ApiResponse<{ name: string }>)
      },
      fail: () => reject(new Error('定位查询失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '定位查询失败')
  }

  return res.data.name
}

export function getSpotHistory(): string[] {
  try {
    const history = uni.getStorageSync('spotHistory')
    return Array.isArray(history) ? history : []
  } catch {
    return []
  }
}

export function saveSpotToHistory(spotName: string): void {
  try {
    const nextHistory = getSpotHistory()
      .filter((name) => name !== spotName)
    nextHistory.unshift(spotName)
    uni.setStorageSync('spotHistory', nextHistory.slice(0, 20))
  } catch {
    // ignore storage errors
  }
}

export function clearSpotHistory(): void {
  try {
    uni.removeStorageSync('spotHistory')
  } catch {
    // ignore storage errors
  }
}
