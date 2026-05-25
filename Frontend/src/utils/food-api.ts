import { buildApiUrl } from './api-base'

export type FoodSortBy = 'popularity' | 'rating' | 'distance'

export interface FoodRecommendationItem {
  id: string
  name: string
  spotName: string
  placeId: string
  imageUrl: string
  cuisine: string
  restaurant: string
  window: string
  popularity: number
  rating: number
  ratingCount: number
  distanceMeters: number
  description: string
  avgPrice: number
  price: string
  location: string
  signature: boolean
  tags: string[]
  keywords: string[]
  score: number
}

export interface FoodRecommendationPage {
  spotName: string | null
  cuisine: string
  sortBy: FoodSortBy
  topK: number
  total: number
  items: FoodRecommendationItem[]
  algorithm: string
}

export interface FoodCuisinePage {
  spotName: string | null
  items: string[]
}

interface ApiResponse<T> {
  code: number
  message?: string
  msg?: string
  data: T | null
}

interface FoodQuery {
  spotName?: string
  cuisine?: string
  sortBy?: FoodSortBy
  topK?: number
}

function requestFood<T>(path: string, data?: Record<string, unknown>): Promise<T> {
  return new Promise((resolve, reject) => {
    uni.request({
      url: buildApiUrl(path),
      method: 'GET',
      data,
      success: (response) => {
        const body = response.data as ApiResponse<T>
        if (response.statusCode >= 400 || body.code !== 200 || !body.data) {
          reject(new Error(body?.message || body?.msg || '美食数据加载失败'))
          return
        }
        resolve(body.data)
      },
      fail: () => reject(new Error('美食数据加载失败')),
    })
  })
}

export function fetchFoodRecommendations(query: FoodQuery): Promise<FoodRecommendationPage> {
  return requestFood<FoodRecommendationPage>('/api/food/recommend', {
    spotName: query.spotName,
    cuisine: query.cuisine || 'all',
    sortBy: query.sortBy || 'popularity',
    topK: query.topK || 10,
  })
}

export function searchFoodRecommendations(
  keyword: string,
  query: FoodQuery,
): Promise<FoodRecommendationPage> {
  return requestFood<FoodRecommendationPage>('/api/food/search', {
    keyword,
    spotName: query.spotName,
    cuisine: query.cuisine || 'all',
    sortBy: query.sortBy || 'popularity',
    topK: query.topK || 10,
  })
}

export function fetchFoodCuisines(spotName?: string): Promise<FoodCuisinePage> {
  return requestFood<FoodCuisinePage>('/api/food/cuisines', { spotName })
}
