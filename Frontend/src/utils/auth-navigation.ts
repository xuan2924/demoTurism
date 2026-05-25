const POST_LOGIN_DESTINATION_KEY = 'postLoginDestination'
const DEFAULT_POST_LOGIN_URL = '/pages/index/index'
const TAB_PAGE_PATHS = new Set([
  '/pages/index/index',
  '/pages/navigation/outdoor',
  '/pages/trip/index',
  '/pages/diary/index',
])

type LoginNavigationMode = 'navigateTo' | 'redirectTo' | 'reLaunch'

interface StoredPostLoginDestination {
  url: string
  isTab: boolean
}

function normalizeUrl(url: string): string {
  const trimmed = url.trim()
  if (!trimmed) {
    return DEFAULT_POST_LOGIN_URL
  }
  return trimmed.startsWith('/') ? trimmed : `/${trimmed}`
}

function getPathname(url: string): string {
  return normalizeUrl(url).split('?')[0].split('#')[0]
}

function isTabPageUrl(url: string): boolean {
  return TAB_PAGE_PATHS.has(getPathname(url))
}

function buildQueryString(options?: Record<string, unknown>): string {
  if (!options) {
    return ''
  }

  const entries = Object.entries(options)
    .filter(([, value]) => value !== undefined && value !== null && `${value}` !== '')
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`)

  return entries.join('&')
}

export function getCurrentPageUrl(): string {
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1] as { route?: string; options?: Record<string, unknown> } | undefined
  if (!currentPage?.route) {
    return DEFAULT_POST_LOGIN_URL
  }

  const pathname = normalizeUrl(currentPage.route)
  const queryString = buildQueryString(currentPage.options)
  return queryString ? `${pathname}?${queryString}` : pathname
}

export function savePostLoginDestination(url: string): void {
  const normalizedUrl = normalizeUrl(url)
  const payload: StoredPostLoginDestination = {
    url: normalizedUrl,
    isTab: isTabPageUrl(normalizedUrl),
  }

  try {
    uni.setStorageSync(POST_LOGIN_DESTINATION_KEY, payload)
  } catch {
    // ignore storage errors
  }
}

export function clearPostLoginDestination(): void {
  try {
    uni.removeStorageSync(POST_LOGIN_DESTINATION_KEY)
  } catch {
    // ignore storage errors
  }
}

export function consumePostLoginDestination(): StoredPostLoginDestination | null {
  try {
    const payload = uni.getStorageSync(POST_LOGIN_DESTINATION_KEY) as StoredPostLoginDestination | null
    clearPostLoginDestination()
    if (!payload?.url) {
      return null
    }

    const normalizedUrl = normalizeUrl(payload.url)
    return {
      url: normalizedUrl,
      isTab: Boolean(payload.isTab) || isTabPageUrl(normalizedUrl),
    }
  } catch {
    return null
  }
}

export function openLoginPage(options: {
  redirectUrl?: string
  mode?: LoginNavigationMode
} = {}): void {
  const { redirectUrl, mode = 'navigateTo' } = options
  if (redirectUrl) {
    savePostLoginDestination(redirectUrl)
  }

  if (mode === 'reLaunch') {
    uni.reLaunch({ url: '/pages/login/index' })
    return
  }

  if (mode === 'redirectTo') {
    uni.redirectTo({ url: '/pages/login/index' })
    return
  }

  uni.navigateTo({ url: '/pages/login/index' })
}

export function completeAuthNavigation(): void {
  const destination = consumePostLoginDestination()
  const targetUrl = destination?.url ?? DEFAULT_POST_LOGIN_URL

  if (destination?.isTab || isTabPageUrl(targetUrl)) {
    uni.switchTab({ url: getPathname(targetUrl) })
    return
  }

  uni.redirectTo({ url: targetUrl })
}
