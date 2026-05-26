import { buildApiUrl } from './api-base'

export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T | null
}

export interface AuthUserInfo {
  id: number
  phone: string
  nickname: string
  tag: string[]
  visitedSpots: number[]
  lastLoginAt: string | null
}

export interface AuthPayload {
  token: string
  expiredAt: string
  userInfo: AuthUserInfo
}

export interface CheckInPayload {
  spotId: number
  spotName: string
  alreadyCheckedIn: boolean
  userInfo: AuthUserInfo
}

export interface RemoveCheckInPayload {
  spotId: number
  removed: boolean
  userInfo: AuthUserInfo
}

interface StoredAuthSession {
  token: string
  expiredAt: string
  userInfo: AuthUserInfo
}

const AUTH_SESSION_KEY = 'authSession'
const REMEMBERED_PHONE_KEY = 'rememberedPhone'

export function parseApiDateTime(value: string): number {
  const directTime = Date.parse(value)
  if (!Number.isNaN(directTime)) {
    return directTime
  }

  if (/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?$/.test(value)) {
    return Date.parse(`${value}Z`)
  }

  return Number.NaN
}

export const INTEREST_TAG_CANDIDATES = [
  '自然风光',
  '人文历史',
  '城市漫游',
  '休闲放松',
  '亲子出游',
  '美食探店',
  '购物逛街',
  '运动健身',
  '观光打卡',
  '摄影出片',
  '学习参观',
  '娱乐体验',
  '社交聚会',
  '深度探索',
  '轻松随行',
] as const

function request<T>(
  path: string,
  options: {
    method?: 'GET' | 'POST' | 'PATCH' | 'DELETE'
    data?: Record<string, unknown>
    token?: string
  } = {},
): Promise<ApiResponse<T>> {
  const { method = 'GET', data, token } = options
  return new Promise((resolve, reject) => {
    uni.request({
      url: buildApiUrl(path),
      method,
      data,
      header: token ? { Authorization: token } : undefined,
      success: (response) => resolve(response.data as ApiResponse<T>),
      fail: () => reject(new Error('网络请求失败')),
    })
  })
}

function normalizeUserInfo(userInfo: AuthUserInfo): AuthUserInfo {
  return {
    ...userInfo,
    tag: Array.isArray(userInfo.tag) ? userInfo.tag : [],
    visitedSpots: Array.isArray(userInfo.visitedSpots) ? userInfo.visitedSpots : [],
    lastLoginAt: userInfo.lastLoginAt ?? null,
  }
}

function saveAuthSession(payload: AuthPayload): void {
  const session: StoredAuthSession = {
    token: payload.token,
    expiredAt: payload.expiredAt,
    userInfo: normalizeUserInfo(payload.userInfo),
  }
  try {
    uni.setStorageSync(AUTH_SESSION_KEY, session)
  } catch {
    // ignore storage errors
  }
}

function updateStoredUserInfo(userInfo: AuthUserInfo): void {
  const session = getAuthSession()
  if (!session) {
    return
  }
  saveAuthSession({
    token: session.token,
    expiredAt: session.expiredAt,
    userInfo: normalizeUserInfo(userInfo),
  })
}

function isExpired(expiredAt: string): boolean {
  const expiredAtMs = parseApiDateTime(expiredAt)
  return Number.isNaN(expiredAtMs) || expiredAtMs <= Date.now()
}

export function getAuthSession(): StoredAuthSession | null {
  try {
    const session = uni.getStorageSync(AUTH_SESSION_KEY) as StoredAuthSession | null
    if (!session?.token || !session.expiredAt || !session.userInfo) {
      return null
    }
    if (isExpired(session.expiredAt)) {
      clearAuthSession()
      return null
    }
    return {
      ...session,
      userInfo: normalizeUserInfo(session.userInfo),
    }
  } catch {
    return null
  }
}

export function getAuthToken(): string {
  return getAuthSession()?.token ?? ''
}

export function getCurrentUserFromStorage(): AuthUserInfo | null {
  return getAuthSession()?.userInfo ?? null
}

export function clearAuthSession(): void {
  try {
    uni.removeStorageSync(AUTH_SESSION_KEY)
  } catch {
    // ignore storage errors
  }
}

export function saveRememberedPhone(phone: string): void {
  try {
    uni.setStorageSync(REMEMBERED_PHONE_KEY, phone)
  } catch {
    // ignore storage errors
  }
}

export function getRememberedPhone(): string {
  try {
    const phone = uni.getStorageSync(REMEMBERED_PHONE_KEY)
    return typeof phone === 'string' ? phone : ''
  } catch {
    return ''
  }
}

export function clearRememberedPhone(): void {
  try {
    uni.removeStorageSync(REMEMBERED_PHONE_KEY)
  } catch {
    // ignore storage errors
  }
}

export async function login(phone: string, password: string): Promise<AuthPayload> {
  const res = await request<AuthPayload>('/api/auth/login', {
    method: 'POST',
    data: { phone, password },
  })
  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '登录失败')
  }
  const payload = {
    ...res.data,
    userInfo: normalizeUserInfo(res.data.userInfo),
  }
  saveAuthSession(payload)
  return payload
}

export async function register(phone: string, password: string): Promise<AuthPayload> {
  const res = await request<AuthPayload>('/api/auth/register', {
    method: 'POST',
    data: { phone, password },
  })
  if (res.code !== 200 || !res.data) {
    throw new Error(res.message || '注册失败')
  }
  const payload = {
    ...res.data,
    userInfo: normalizeUserInfo(res.data.userInfo),
  }
  saveAuthSession(payload)
  return payload
}

export async function fetchCurrentUser(): Promise<AuthUserInfo> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  const res = await request<AuthUserInfo>('/api/auth/me', {
    method: 'GET',
    token,
  })
  if (res.code !== 200 || !res.data) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '获取用户信息失败')
  }
  const userInfo = normalizeUserInfo(res.data)
  updateStoredUserInfo(userInfo)
  return userInfo
}

export async function updateProfile(profile: {
  nickname: string
  phone: string
}): Promise<AuthUserInfo> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  const res = await request<AuthUserInfo>('/api/auth/me/profile', {
    method: 'PATCH',
    token,
    data: profile,
  })
  if (res.code !== 200 || !res.data) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '更新个人资料失败')
  }

  const userInfo = normalizeUserInfo(res.data)
  updateStoredUserInfo(userInfo)
  return userInfo
}

export async function changePassword(payload: {
  currentPassword: string
  newPassword: string
}): Promise<void> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  const res = await request<null>('/api/auth/me/password', {
    method: 'PATCH',
    token,
    data: payload,
  })
  if (res.code !== 200) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '修改密码失败')
  }
}

export async function deleteAccount(password: string): Promise<void> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  const res = await request<null>('/api/auth/me', {
    method: 'DELETE',
    token,
    data: { password },
  })
  if (res.code !== 200) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '注销账号失败')
  }
  clearAuthSession()
}

export async function addCheckIn(lat: number, lon: number): Promise<CheckInPayload> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  const res = await request<CheckInPayload>('/api/auth/me/checkins', {
    method: 'POST',
    token,
    data: { lat, lon },
  })
  if (res.code !== 200 || !res.data) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '打卡失败')
  }

  const payload = {
    ...res.data,
    userInfo: normalizeUserInfo(res.data.userInfo),
  }
  updateStoredUserInfo(payload.userInfo)
  return payload
}

export async function removeCheckIn(spotId: number): Promise<RemoveCheckInPayload> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('璇峰厛鐧诲綍')
  }
  const res = await request<RemoveCheckInPayload>(`/api/auth/me/checkins/${spotId}`, {
    method: 'DELETE',
    token,
  })
  if (res.code !== 200 || !res.data) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '鍒犻櫎鎵撳崱璁板綍澶辫触')
  }

  const payload = {
    ...res.data,
    userInfo: normalizeUserInfo(res.data.userInfo),
  }
  updateStoredUserInfo(payload.userInfo)
  return payload
}

export async function logout(): Promise<void> {
  const token = getAuthToken()
  if (!token) {
    clearAuthSession()
    return
  }
  const res = await request<null>('/api/auth/logout', {
    method: 'POST',
    token,
  })
  clearAuthSession()
  if (res.code !== 200) {
    throw new Error(res.message || '退出登录失败')
  }
}

export async function ensureAuthenticated(): Promise<AuthUserInfo> {
  const session = getAuthSession()
  if (!session) {
    throw new Error('请先登录')
  }
  return fetchCurrentUser()
}

export async function addInterestTags(tags: string[]): Promise<AuthUserInfo> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  const res = await request<AuthUserInfo>('/api/auth/me/tags', {
    method: 'POST',
    token,
    data: { tags },
  })
  if (res.code !== 200 || !res.data) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '添加兴趣标签失败')
  }
  const userInfo = normalizeUserInfo(res.data)
  updateStoredUserInfo(userInfo)
  return userInfo
}

export async function removeInterestTags(tags: string[]): Promise<AuthUserInfo> {
  const token = getAuthToken()
  if (!token) {
    throw new Error('请先登录')
  }
  const res = await request<AuthUserInfo>('/api/auth/me/tags', {
    method: 'DELETE',
    token,
    data: { tags },
  })
  if (res.code !== 200 || !res.data) {
    if (res.code === 401) {
      clearAuthSession()
    }
    throw new Error(res.message || '删除兴趣标签失败')
  }
  const userInfo = normalizeUserInfo(res.data)
  updateStoredUserInfo(userInfo)
  return userInfo
}
