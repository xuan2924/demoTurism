import { buildApiUrl } from './api-base'
import { clearAuthSession, getAuthToken, type ApiResponse } from './auth-api'

export type TripSource = 'navigation' | 'manual'
export type TripStrategy = 'distance' | 'time' | 'transport'
export type TripStatus = 'planned' | 'active' | 'completed'

export interface TripStop {
  id: number
  segmentId?: number | null
  internalPointId: number
  internalPointName: string
  displayOrder: number
  checkedIn: boolean
  checkedInAt: string | null
}

export interface TripSummary {
  id: number
  title: string
  spotName: string
  status: TripStatus
  source: TripSource
  strategy: TripStrategy | null
  stopCount: number
  checkedInCount: number
  totalDistance: number | null
  totalDuration: number | null
  createdAt: string
  updatedAt: string
}

export interface TripSegment {
  id: number | null
  spotId: number
  spotName: string
  displayOrder: number
  checkedIn?: boolean
  stops: TripStop[]
}

export interface TripDetail extends Omit<TripSummary, 'stopCount' | 'checkedInCount'> {
  spotId: number
  stops: TripStop[]
  segments?: TripSegment[]
}

export interface TripPage {
  page: number
  pageSize: number
  total: number
  items: TripSummary[]
}

export interface TripStopCreateInput {
  internalPointId: number
  internalPointName: string
  displayOrder: number
}

export interface TripCreateInput {
  title: string
  spotId?: number
  spotName?: string
  source: TripSource
  strategy?: TripStrategy | null
  totalDistance?: number | null
  totalDuration?: number | null
  stops?: TripStopCreateInput[]
  segments?: Array<{
    spotId: number
    spotName: string
    displayOrder: number
    stops: TripStopCreateInput[]
  }>
}

function ensureToken(): string {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  return token
}

function request<T>(
  path: string,
  options: {
    method?: 'GET' | 'POST' | 'PATCH' | 'DELETE'
    data?: Record<string, unknown>
  } = {},
): Promise<ApiResponse<T>> {
  const token = ensureToken()
  const { method = 'GET', data } = options
  return new Promise((resolve, reject) => {
    uni.request({
      url: buildApiUrl(path),
      method,
      data,
      header: { Authorization: token },
      success: (response) => resolve(response.data as ApiResponse<T>),
      fail: () => reject(new Error('网络请求失败')),
    })
  })
}

function assertData<T>(res: ApiResponse<T>, fallbackMessage: string): T {
  if (res.code === 401) {
    clearAuthSession()
  }
  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || fallbackMessage)
  }
  return res.data
}

export async function createTrip(input: TripCreateInput): Promise<TripDetail> {
  const res = await request<TripDetail>('/api/auth/me/trips', {
    method: 'POST',
    data: {
      title: input.title,
      spotId: input.spotId,
      spotName: input.spotName,
      source: input.source,
      strategy: input.strategy || undefined,
      totalDistance: input.totalDistance ?? undefined,
      totalDuration: input.totalDuration ?? undefined,
      stops: input.stops,
      segments: input.segments,
    },
  })
  return assertData(res, '行程保存失败')
}

export async function fetchMyTrips(page: number = 1, pageSize: number = 10): Promise<TripPage> {
  const res = await request<TripPage>('/api/auth/me/trips', {
    data: { page, pageSize },
  })
  return assertData(res, '行程列表加载失败')
}

export async function fetchTripDetail(tripId: number): Promise<TripDetail> {
  const res = await request<TripDetail>(`/api/auth/me/trips/${tripId}`)
  return assertData(res, '行程详情加载失败')
}

export async function updateTrip(tripId: number, input: TripCreateInput): Promise<TripDetail> {
  const res = await request<TripDetail>(`/api/auth/me/trips/${tripId}`, {
    method: 'PATCH',
    data: {
      title: input.title,
      spotId: input.spotId,
      spotName: input.spotName,
      source: input.source,
      strategy: input.strategy || undefined,
      totalDistance: input.totalDistance ?? undefined,
      totalDuration: input.totalDuration ?? undefined,
      stops: input.stops,
      segments: input.segments,
    },
  })
  return assertData(res, '行程更新失败')
}

export async function updateTripStopCheckIn(
  tripId: number,
  stopId: number,
  checkedIn: boolean,
): Promise<TripStop> {
  const res = await request<TripStop>(`/api/auth/me/trips/${tripId}/stops/${stopId}`, {
    method: 'PATCH',
    data: { checkedIn },
  })
  return assertData(res, '打卡状态更新失败')
}

export async function deleteTrip(tripId: number): Promise<void> {
  const res = await request<{ id: number, deleted: boolean }>(`/api/auth/me/trips/${tripId}`, {
    method: 'DELETE',
  })
  const data = assertData(res, '行程删除失败')
  if (!data.deleted) {
    throw new Error('行程删除失败')
  }
}
