// 景点相关API接口

export interface SpotItem {
  name: string
  initial: string
}

export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T | null
}

const BACKEND_API_BASE = 'http://localhost:8080'

// ============= Mock 数据 =============

function getMockHotSpots(topK: number): string[] {
  const all = ['故宫', '长城', '天坛公园', '颐和园', '西湖', '外滩', '黄山风景区', '九寨沟', '张家界', '大雁塔', '西安城墙', '华山', '宏村', '鼓浪屿', '庐山', '壶口瀑布', '桂林山水', '丽江古城', '布达拉宫', '苏州园林']
  return all.slice(0, Math.min(topK, all.length))
}

function getMockAllSpots(): SpotItem[] {
  return [
    { name: '故宫', initial: 'G' },
    { name: '长城', initial: 'C' },
    { name: '天坛公园', initial: 'T' },
    { name: '颐和园', initial: 'Y' },
    { name: '西湖', initial: 'X' },
    { name: '外滩', initial: 'W' },
    { name: '黄山风景区', initial: 'H' },
    { name: '九寨沟', initial: 'J' },
    { name: '张家界', initial: 'Z' },
    { name: '大雁塔', initial: 'D' },
    { name: '西安城墙', initial: 'X' },
    { name: '华山', initial: 'H' },
    { name: '宏村', initial: 'H' },
    { name: '鼓浪屿', initial: 'G' },
    { name: '庐山', initial: 'L' },
    { name: '壶口瀑布', initial: 'H' },
    { name: '桂林山水', initial: 'G' },
    { name: '丽江古城', initial: 'L' },
    { name: '布达拉宫', initial: 'B' },
    { name: '苏州园林', initial: 'S' }
  ]
}

// ============= 缓存 =============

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
  } catch { /* ignore */ }
}

// ============= API =============

/**
 * 获取热门景点列表
 */
export async function getHotSpots(topK: number = 10): Promise<string[]> {
  const cacheKey = `hotSpots_${topK}`
  const cached = getCache<string[]>(cacheKey)
  if (cached) return cached

  try {
    const res = await new Promise<ApiResponse<{ name: string }[]>>((resolve) => {
      uni.request({
        url: `${BACKEND_API_BASE}/api/spots/hot`,
        method: 'GET',
        data: { topK },
        success: (res) => resolve(res.data as ApiResponse<{ name: string }[]>),
        fail: () => resolve({ code: -1, message: '网络错误', data: null })
      })
    })

    if (res.code === 200 && res.data) {
      const result = res.data.map(item => item.name)
      setCache(cacheKey, result, 30 * 60 * 1000)
      return result
    }
  } catch { /* fall through to mock */ }

  // fallback 到 Mock 数据
  const mock = getMockHotSpots(topK)
  setCache(cacheKey, mock, 30 * 60 * 1000)
  return mock
}

/**
 * 获取全量景点名称列表
 */
export async function getAllSpots(): Promise<SpotItem[]> {
  const cacheKey = 'allSpots'
  const cached = getCache<SpotItem[]>(cacheKey)
  if (cached) return cached

  try {
    const res = await new Promise<ApiResponse<SpotItem[]>>((resolve) => {
      uni.request({
        url: `${BACKEND_API_BASE}/api/spots/all`,
        method: 'GET',
        success: (res) => resolve(res.data as ApiResponse<SpotItem[]>),
        fail: () => resolve({ code: -1, message: '网络错误', data: null })
      })
    })

    if (res.code === 200 && res.data) {
      setCache(cacheKey, res.data, 60 * 60 * 1000)
      return res.data
    }
  } catch { /* fall through to mock */ }

  // fallback 到 Mock 数据
  const mock = getMockAllSpots()
  setCache(cacheKey, mock, 60 * 60 * 1000)
  return mock
}

// ============= 历史记录 =============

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
    let history = getSpotHistory()
    history = history.filter(n => n !== spotName)
    history.unshift(spotName)
    if (history.length > 20) history = history.slice(0, 20)
    uni.setStorageSync('spotHistory', history)
  } catch { /* ignore */ }
}

export function clearSpotHistory(): void {
  try {
    uni.removeStorageSync('spotHistory')
  } catch { /* ignore */ }
}
