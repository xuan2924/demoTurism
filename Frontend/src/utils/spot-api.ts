import { buildApiUrl } from './api-base'
import { clearAuthSession, getAuthToken } from './auth-api'

export interface SpotItem {
  id: number
  name: string
  initial: string
}

export interface HomeHotRankingItem {
  id: number
  name: string
  ratingAvg: number
  ratingCount: number
  description: string
}

export interface RecommendationRankingApiItem {
  id: number
  name: string
  initial: string
  description: string
  tags: string[]
  ratingAvg: number
  ratingCount: number
  matchingTagCount: number
}

export interface SpotDetail {
  id: number
  name: string
  initial: string
  description: string
  tags: string[]
  ratingAvg: number
  ratingCount: number
  imageUrl: string
}

export interface SpotReviewAuthor {
  userId: number
  nickname: string
}

export interface SpotReviewItem {
  id: number
  travelNoteId: number
  travelNoteTitle: string
  travelNoteCoverImage: string
  author: SpotReviewAuthor
  score: number
  content: string
  images: string[]
  displayOrder: number
  createdAt: string
}

export interface SpotReviewPage {
  spotId: number
  page: number
  pageSize: number
  total: number
  items: SpotReviewItem[]
}

export interface CurrentSpotLocation {
  latitude: number
  longitude: number
  spotName: string
}

export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

interface SpotReviewItemApi {
  id: number
  travelNoteId: number
  travelNoteTitle: string
  travelNoteCoverImage: string
  author: SpotReviewAuthor
  score: number
  content: string
  images: string[]
  displayOrder: number
  createdAt: string
}

interface SpotReviewPageApi {
  spotId: number
  page: number
  pageSize: number
  total: number
  items: SpotReviewItemApi[]
}

function resolveSpotMediaUrl(path: string): string {
  if (!path) {
    return ''
  }
  if (/^https?:\/\//.test(path)) {
    return path
  }
  if (path.startsWith('/')) {
    return buildApiUrl(path)
  }
  return path
}

export async function getHotSpots(topK: number = 10): Promise<string[]> {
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
  return result
}

export async function getHomeHotRanking(topK: number = 3): Promise<HomeHotRankingItem[]> {
  const res = await new Promise<ApiResponse<HomeHotRankingItem[]>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/home/hot-ranking'),
      method: 'GET',
      data: { topK },
      success: (response) => resolve(response.data as ApiResponse<HomeHotRankingItem[]>),
      fail: () => reject(new Error('首页热门榜加载失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '首页热门榜加载失败')
  }

  return res.data
}

export async function getHomeRecommendationRanking(topK: number = 3): Promise<RecommendationRankingApiItem[]> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }

  const res = await new Promise<ApiResponse<RecommendationRankingApiItem[]>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/home/recommend-ranking'),
      method: 'GET',
      data: { topK },
      header: { Authorization: token },
      success: (response) => resolve(response.data as ApiResponse<RecommendationRankingApiItem[]>),
      fail: () => reject(new Error('推荐榜加载失败')),
    })
  })

  if (res.code === 401) {
    clearAuthSession()
    throw new Error('请先登录')
  }

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '推荐榜加载失败')
  }

  return res.data.map((item) => ({
    ...item,
    tags: Array.isArray(item.tags) ? item.tags : [],
  }))
}

export async function getRecommendedSpots(topK: number = 10): Promise<string[]> {
  const token = getAuthToken()
  if (!token) {
    return []
  }

  const res = await new Promise<ApiResponse<{ name: string }[]>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/spots/recommend'),
      method: 'GET',
      data: { topK },
      header: { Authorization: token },
      success: (response) => resolve(response.data as ApiResponse<{ name: string }[]>),
      fail: () => reject(new Error('推荐景点加载失败')),
    })
  })

  if (res.code === 401) {
    clearAuthSession()
    return []
  }

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '推荐景点加载失败')
  }

  return res.data.map((item) => item.name)
}

export async function getAllSpots(): Promise<SpotItem[]> {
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

  return res.data
}

export function getSpotImageUrl(spotId: number): string {
  return buildApiUrl(`/api/spots/${spotId}/image`)
}

export async function fetchSpotDetail(spotId: number): Promise<SpotDetail> {
  const res = await new Promise<ApiResponse<SpotDetail>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl(`/api/spots/${spotId}/detail`),
      method: 'GET',
      success: (response) => resolve(response.data as ApiResponse<SpotDetail>),
      fail: () => reject(new Error('景区详情加载失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '景区详情加载失败')
  }

  return {
    ...res.data,
    tags: Array.isArray(res.data.tags) ? res.data.tags : [],
    imageUrl: resolveSpotMediaUrl(res.data.imageUrl),
  }
}

export async function fetchSpotReviewsPage(
  spotId: number,
  page: number = 1,
  pageSize: number = 10,
): Promise<SpotReviewPage> {
  const res = await new Promise<ApiResponse<SpotReviewPageApi>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl(`/api/spots/${spotId}/reviews`),
      method: 'GET',
      data: { page, pageSize },
      success: (response) => resolve(response.data as ApiResponse<SpotReviewPageApi>),
      fail: () => reject(new Error('景区评论加载失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '景区评论加载失败')
  }

  return {
    spotId: res.data.spotId,
    page: res.data.page,
    pageSize: res.data.pageSize,
    total: res.data.total,
    items: (res.data.items || []).map((item) => ({
      ...item,
      travelNoteCoverImage: resolveSpotMediaUrl(item.travelNoteCoverImage),
      images: Array.isArray(item.images) ? item.images.map((image) => resolveSpotMediaUrl(image)) : [],
    })),
  }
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

export async function resolveCurrentSpotByLocation(): Promise<CurrentSpotLocation> {
  const location = await new Promise<UniApp.GetLocationSuccess>((resolve, reject) => {
    uni.getLocation({
      type: 'wgs84',
      success: resolve,
      fail: () => reject(new Error('定位失败，请检查权限')),
    })
  })

  const spotName = await getNearestSpot(location.latitude, location.longitude)
  return {
    latitude: location.latitude,
    longitude: location.longitude,
    spotName,
  }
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
