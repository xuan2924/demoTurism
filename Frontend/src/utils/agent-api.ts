import { buildApiUrl } from './api-base'
import { getAuthToken, type ApiResponse } from './auth-api'

export interface AgentStop {
  internalPointId: number
  internalPointName: string
  displayOrder: number
}

export interface AgentSegment {
  spotId: number
  spotName: string
  displayOrder: number
  stops: AgentStop[]
}

export interface AgentDraft {
  title: string
  summary: string
  segments: AgentSegment[]
}

export interface AgentPlanResult {
  isTripPlan: boolean
  message: string
  draft: AgentDraft | null
}

export interface AgentTranscriptionPayload {
  audioBase64: string
  mimeType: string
  durationMs: number
}

export interface AgentTranscriptionResult {
  text: string
}

export interface NavigatePlanResult {
  spotId: number
  spotName: string
  origin: { id: number; name: string } | null
  destination: { id: number; name: string }
  waypoints: { id: number; name: string }[]
}

export async function requestAgentPlan(message: string): Promise<AgentPlanResult> {
  const token = getAuthToken()
  const res = await new Promise<ApiResponse<AgentPlanResult>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/agent/plan'),
      method: 'POST',
      data: { message },
      header: token ? { Authorization: token } : {},
      success: (response) => resolve(response.data as ApiResponse<AgentPlanResult>),
      fail: () => reject(new Error('网络请求失败')),
    })
  })
  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '行程规划请求失败')
  }
  return res.data
}

export async function requestAgentTranscription(
  payload: AgentTranscriptionPayload,
): Promise<AgentTranscriptionResult> {
  const token = getAuthToken()
  const res = await new Promise<ApiResponse<AgentTranscriptionResult>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/agent/transcribe'),
      method: 'POST',
      data: payload,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: token } : {}),
      },
      success: (response) => resolve(response.data as ApiResponse<AgentTranscriptionResult>),
      fail: () => reject(new Error('网络请求失败')),
    })
  })
  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '识别失败')
  }
  return res.data
}

export async function requestAgentNavigate(payload: {
  message: string
  currentSpotName?: string
}): Promise<NavigatePlanResult> {
  const token = getAuthToken()
  const res = await new Promise<ApiResponse<NavigatePlanResult>>((resolve, reject) => {
    uni.request({
      url: buildApiUrl('/api/agent/navigate'),
      method: 'POST',
      data: payload,
      header: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: token } : {}),
      },
      success: (response) => resolve(response.data as ApiResponse<NavigatePlanResult>),
      fail: () => reject(new Error('网络请求失败')),
    })
  })
  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '导航识别请求失败')
  }
  return res.data
}
