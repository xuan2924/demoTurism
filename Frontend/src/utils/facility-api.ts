/**
 * 附近设施查询API
 */

import { buildApiUrl } from './api-base'

export interface FacilityItem {
  id: number
  name: string
  category: string
  categoryLabel: string
  categoryGroup: string
  lat: number
  lon: number
  distance: number
  duration: number
  distanceText: string
  durationText: string
  roadNodeId: number
}

export interface FacilityCategory {
  key: string
  label: string
  icon: string
  count: number
}

export interface FacilityResponse {
  spotId: number
  spotName: string
  category: string
  keyword: string
  total: number
  facilities: FacilityItem[]
  algorithm: string
}

export interface FacilityCategoriesResponse {
  spotId: number
  categories: FacilityCategory[]
}

interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

/**
 * 查询景区内附近设施
 */
export async function queryFacilities(params: {
  spotId: number
  category?: string
  keyword?: string
  limit?: number
  maxDistance?: number
  lat?: number
  lon?: number
}): Promise<FacilityResponse> {
  const { spotId, category, keyword, limit = 50, maxDistance = 5000, lat, lon } = params

  const queryParams: Record<string, any> = {
    spotId,
    limit,
    maxDistance,
  }
  if (category && category !== 'all') {
    queryParams.category = category
  }
  if (keyword) {
    queryParams.keyword = keyword
  }
  if (lat !== undefined && lon !== undefined) {
    queryParams.lat = lat
    queryParams.lon = lon
  }

  const res = await new Promise<ApiResponse<FacilityResponse>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/facilities'),
      method: 'GET',
      data: queryParams,
      success: (response) => resolve(response.data as ApiResponse<FacilityResponse>),
      fail: () => reject(new Error('查询设施失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '查询设施失败')
  }

  return res.data
}

/**
 * 通过景区名称查询附近设施
 */
export async function queryFacilitiesByName(params: {
  spotName: string
  category?: string
  keyword?: string
  limit?: number
  maxDistance?: number
}): Promise<FacilityResponse> {
  const { spotName, category, keyword, limit = 50, maxDistance = 5000 } = params

  const queryParams: Record<string, any> = {
    spotName,
    limit,
    maxDistance,
  }
  if (category && category !== 'all') {
    queryParams.category = category
  }
  if (keyword) {
    queryParams.keyword = keyword
  }

  const res = await new Promise<ApiResponse<FacilityResponse>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/facilities/by-name'),
      method: 'GET',
      data: queryParams,
      success: (response) => resolve(response.data as ApiResponse<FacilityResponse>),
      fail: () => reject(new Error('查询设施失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '查询设施失败')
  }

  return res.data
}

/**
 * 获取景区中可用的设施类别
 */
export async function getFacilityCategories(spotId: number): Promise<FacilityCategoriesResponse> {
  const res = await new Promise<ApiResponse<FacilityCategoriesResponse>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/facilities/categories'),
      method: 'GET',
      data: { spotId },
      success: (response) => resolve(response.data as ApiResponse<FacilityCategoriesResponse>),
      fail: () => reject(new Error('获取设施类别失败')),
    })
  })

  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '获取设施类别失败')
  }

  return res.data
}
