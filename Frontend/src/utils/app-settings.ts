const STORAGE_KEY = 'trip.app.settings'
const DARK_MEDIA_QUERY = '(prefers-color-scheme: dark)'

const THEME_TOKENS = {
  light: {
    '--app-page-bg': '#e7edf1',
    '--app-page-grad-top': '#edf4f8',
    '--app-page-grad-bottom': '#e4eef4',
    '--app-surface': 'rgba(255, 255, 255, 0.92)',
    '--app-surface-strong': '#ffffff',
    '--app-surface-soft': '#f7fafc',
    '--app-surface-elevated': 'rgba(255, 255, 255, 0.96)',
    '--app-surface-overlay': 'rgba(255, 255, 255, 0.82)',
    '--app-surface-panel': 'rgba(244, 248, 253, 0.98)',
    '--app-border': 'rgba(255, 255, 255, 0.9)',
    '--app-input-border': 'rgba(140, 168, 193, 0.24)',
    '--app-text': '#102332',
    '--app-text-muted': '#6b7d8f',
    '--app-text-soft': '#9aa8b7',
    '--app-primary': '#3d7fc0',
    '--app-primary-strong': '#255887',
    '--app-primary-soft': 'rgba(54, 129, 204, 0.1)',
    '--app-primary-soft-strong': '#2f6ea8',
    '--app-danger': '#dd4c3a',
    '--app-danger-strong': '#b42318',
    '--app-danger-soft': '#fff8f7',
    '--app-warning': '#b67b2d',
    '--app-warning-soft': 'rgba(255, 241, 223, 0.94)',
    '--app-success': '#1f9870',
    '--app-success-soft': 'rgba(224, 245, 238, 0.94)',
    '--app-backdrop': 'rgba(20, 34, 52, 0.22)',
    '--app-shadow-color': 'rgba(37, 69, 99, 0.08)',
    '--app-avatar-ring-bg': 'linear-gradient(145deg, rgba(103, 182, 255, 0.55) 0%, rgba(82, 134, 196, 0.18) 100%)',
    '--app-avatar-core-bg': 'radial-gradient(circle at 30% 30%, #fbfdff 0%, #9dd7ff 42%, #4b8bc8 100%)',
    '--app-avatar-core-shadow': 'inset 0 8rpx 14rpx rgba(255, 255, 255, 0.32), 0 8rpx 18rpx rgba(74, 123, 177, 0.22)',
    '--app-avatar-text-color': '#ffffff',
    '--app-avatar-text-shadow': '0 4rpx 10rpx rgba(34, 72, 118, 0.24)',
    '--app-icon-filter': 'none',
    '--home-hero-chip-text': '#6d8197',
    '--home-hero-search': '#7a8ea5',
    '--home-hero-greeting': '#5f82ab',
    '--home-hero-title': '#22384d',
    '--home-hero-subtitle': '#7d8fa3',
    '--home-mosaic-eyebrow': '#3d6e9f',
    '--home-mosaic-title': '#2a4056',
    '--home-mosaic-subtitle': '#8a98a8',
    '--home-ranking-title': '#22384d',
    '--home-ranking-more-text': '#71859c',
    '--home-ranking-state-title': '#203246',
    '--home-ranking-state-sub': '#7f91a4',
    '--home-ranking-row-title': '#2a4056',
    '--home-ranking-row-rank-text': '#4d83b8',
    '--home-ranking-row-desc': '#7d8fa3',
    '--home-ranking-row-meta': '#9aa8b7',
    '--home-reco-title': '#22384d',
    '--home-reco-more-text': '#71859c',
    '--home-reco-state-title': '#203246',
    '--home-reco-state-sub': '#7f91a4',
    '--home-reco-name': '#2a4056',
    '--home-reco-badge-text': '#71859c',
    '--home-reco-desc': '#7d8fa3',
    '--home-dock-title': '#24394f',
    '--home-dock-desc': '#7a8ea4',
    '--home-dock-action-text': '#3d7fc0',
    '--home-display-weight': '600',
    '--home-section-weight': '700',
    '--home-item-weight': '600',
    '--home-chip-weight': '600',
    '--app-map-filter': 'none',
    '--nav-page-bg': 'linear-gradient(180deg, #dfe9f7 0%, #ecf2fb 44%, #f5f8fd 100%)',
    '--nav-map-bg': '#c9d5c4',
    '--nav-map-overlay': 'linear-gradient(180deg, rgba(238, 244, 252, 0.08) 0%, rgba(230, 239, 248, 0) 28%, rgba(33, 68, 126, 0.16) 100%), radial-gradient(circle at 14% 18%, rgba(255, 255, 255, 0.32), transparent 28%)',
    '--nav-map-texture-base': '#dfe7dc',
    '--nav-leaflet-bg': '#e6ece8',
    '--nav-radar-bg': 'rgba(255, 255, 255, 0.92)',
    '--nav-radar-border': 'rgba(238, 242, 239, 0.86)',
    '--nav-radar-shadow': '0 18rpx 30rpx rgba(44, 94, 182, 0.16)',
    '--nav-radar-accent': '#2f6fed',
    '--nav-content-bg': 'linear-gradient(180deg, rgba(244, 247, 252, 0.95), rgba(238, 244, 252, 0.98))',
    '--nav-content-shadow': '0 -18rpx 42rpx rgba(44, 94, 182, 0.12)',
    '--nav-drag-bar': 'linear-gradient(90deg, rgba(134, 161, 209, 0.22), rgba(84, 127, 205, 0.55), rgba(134, 161, 209, 0.22))',
    '--nav-trip-card-bg': '#ffffff',
    '--nav-trip-card-shadow': '0 8rpx 24rpx rgba(58, 95, 150, 0.1)',
    '--nav-chip-bg': '#eef4fa',
    '--nav-chip-border': '#d9e5f2',
    '--nav-chip-active-bg': '#e2efff',
    '--nav-chip-active-border': '#9bc3ff',
    '--nav-title': '#21344d',
    '--nav-muted': '#73869c',
    '--nav-soft': '#6a7e96',
    '--nav-primary': '#2f6fed',
    '--nav-label-bg': 'rgba(255, 255, 255, 0.96)',
    '--nav-label-border': 'rgba(195, 203, 214, 0.9)',
    '--nav-label-shadow': '0 4px 14px rgba(15, 23, 42, 0.08)',
    '--nav-label-text': '#334155',
    '--trip-page-left-glow': 'rgba(137, 207, 255, 0.34)',
    '--trip-page-right-glow': 'rgba(208, 234, 255, 0.68)',
    '--trip-grid-line': 'rgba(255, 255, 255, 0.42)',
    '--trip-shell-bg': 'linear-gradient(180deg, rgba(255, 255, 255, 0.88) 0%, rgba(239, 246, 251, 0.72) 100%)',
    '--trip-shell-shadow': '0 18rpx 40rpx rgba(54, 87, 120, 0.1), inset 0 1rpx 0 rgba(255, 255, 255, 0.7)',
    '--trip-card-bg': 'linear-gradient(180deg, rgba(255, 255, 255, 0.96) 0%, rgba(245, 249, 253, 0.92) 100%)',
    '--trip-card-shadow': '0 14rpx 32rpx rgba(55, 86, 115, 0.1), inset 0 1rpx 0 rgba(255, 255, 255, 0.64)',
    '--trip-filter-chip-bg': 'rgba(246, 250, 253, 0.96)',
    '--trip-filter-chip-border': 'rgba(210, 221, 232, 0.9)',
    '--trip-secondary-btn-bg': 'rgba(255, 255, 255, 0.82)',
    '--trip-secondary-btn-shadow': '0 10rpx 22rpx rgba(62, 94, 125, 0.08), inset 0 1rpx 0 rgba(255, 255, 255, 0.72)',
    '--trip-create-glow-opacity': '0.55',
    '--trip-create-glow-bg': 'radial-gradient(circle, rgba(180, 223, 255, 0.5) 0%, rgba(180, 223, 255, 0) 72%)',
  },
  dark: {
    '--app-page-bg': '#101923',
    '--app-page-grad-top': '#182430',
    '--app-page-grad-bottom': '#0f1720',
    '--app-surface': 'rgba(24, 35, 49, 0.94)',
    '--app-surface-strong': '#182331',
    '--app-surface-soft': '#111c28',
    '--app-surface-elevated': 'rgba(20, 30, 42, 0.96)',
    '--app-surface-overlay': 'rgba(24, 35, 49, 0.82)',
    '--app-surface-panel': 'rgba(18, 28, 39, 0.98)',
    '--app-border': 'rgba(111, 138, 167, 0.18)',
    '--app-input-border': 'rgba(111, 138, 167, 0.26)',
    '--app-text': '#edf5ff',
    '--app-text-muted': '#a7b6c7',
    '--app-text-soft': '#7e90a5',
    '--app-primary': '#78aee8',
    '--app-primary-strong': '#4d82bb',
    '--app-primary-soft': 'rgba(120, 174, 232, 0.16)',
    '--app-primary-soft-strong': '#c4e0ff',
    '--app-danger': '#ff8a80',
    '--app-danger-strong': '#e35d52',
    '--app-danger-soft': '#2a1618',
    '--app-warning': '#f0b766',
    '--app-warning-soft': 'rgba(70, 47, 18, 0.76)',
    '--app-success': '#58c39f',
    '--app-success-soft': 'rgba(18, 65, 52, 0.76)',
    '--app-backdrop': 'rgba(3, 8, 16, 0.56)',
    '--app-shadow-color': 'rgba(0, 0, 0, 0.28)',
    '--app-avatar-ring-bg': 'linear-gradient(145deg, rgba(120, 174, 232, 0.24) 0%, rgba(54, 83, 114, 0.16) 100%)',
    '--app-avatar-core-bg': 'radial-gradient(circle at 30% 30%, #6b8eb3 0%, #35597f 42%, #21364f 100%)',
    '--app-avatar-core-shadow': 'inset 0 8rpx 14rpx rgba(255, 255, 255, 0.08), 0 8rpx 18rpx rgba(0, 0, 0, 0.28)',
    '--app-avatar-text-color': '#edf5ff',
    '--app-avatar-text-shadow': '0 4rpx 10rpx rgba(3, 8, 16, 0.28)',
    '--app-icon-filter': 'brightness(0) saturate(100%) invert(92%) sepia(10%) saturate(506%) hue-rotate(175deg) brightness(103%) contrast(101%)',
    '--home-hero-chip-text': '#a7b6c7',
    '--home-hero-search': '#a7b6c7',
    '--home-hero-greeting': '#78aee8',
    '--home-hero-title': '#edf5ff',
    '--home-hero-subtitle': '#a7b6c7',
    '--home-mosaic-eyebrow': '#78aee8',
    '--home-mosaic-title': '#edf5ff',
    '--home-mosaic-subtitle': '#a7b6c7',
    '--home-ranking-title': '#edf5ff',
    '--home-ranking-more-text': '#a7b6c7',
    '--home-ranking-state-title': '#edf5ff',
    '--home-ranking-state-sub': '#a7b6c7',
    '--home-ranking-row-title': '#edf5ff',
    '--home-ranking-row-rank-text': '#c4e0ff',
    '--home-ranking-row-desc': '#a7b6c7',
    '--home-ranking-row-meta': '#7e90a5',
    '--home-reco-title': '#edf5ff',
    '--home-reco-more-text': '#a7b6c7',
    '--home-reco-state-title': '#edf5ff',
    '--home-reco-state-sub': '#a7b6c7',
    '--home-reco-name': '#edf5ff',
    '--home-reco-badge-text': '#a7b6c7',
    '--home-reco-desc': '#a7b6c7',
    '--home-dock-title': '#edf5ff',
    '--home-dock-desc': '#a7b6c7',
    '--home-dock-action-text': '#78aee8',
    '--home-display-weight': '800',
    '--home-section-weight': '800',
    '--home-item-weight': '700',
    '--home-chip-weight': '700',
    '--app-map-filter': 'invert(100%) hue-rotate(180deg) brightness(0.86) contrast(0.92) saturate(0.82)',
    '--nav-page-bg': 'linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-bg) 42%, var(--app-page-grad-bottom) 100%)',
    '--nav-map-bg': '#152230',
    '--nav-map-overlay': 'linear-gradient(180deg, rgba(13, 21, 31, 0.08) 0%, rgba(13, 21, 31, 0.02) 28%, rgba(4, 10, 19, 0.34) 100%), radial-gradient(circle at 14% 18%, rgba(122, 169, 219, 0.18), transparent 30%)',
    '--nav-map-texture-base': '#172430',
    '--nav-leaflet-bg': '#15202b',
    '--nav-radar-bg': 'rgba(24, 35, 49, 0.92)',
    '--nav-radar-border': 'rgba(111, 138, 167, 0.24)',
    '--nav-radar-shadow': '0 16rpx 28rpx rgba(0, 0, 0, 0.24)',
    '--nav-radar-accent': 'var(--app-primary)',
    '--nav-content-bg': 'linear-gradient(180deg, rgba(18, 28, 39, 0.96), rgba(16, 25, 35, 0.98))',
    '--nav-content-shadow': '0 -18rpx 42rpx rgba(0, 0, 0, 0.24)',
    '--nav-drag-bar': 'linear-gradient(90deg, rgba(126, 144, 165, 0.12), rgba(120, 174, 232, 0.4), rgba(126, 144, 165, 0.12))',
    '--nav-trip-card-bg': 'var(--app-surface-strong)',
    '--nav-trip-card-shadow': '0 8rpx 24rpx var(--app-shadow-color)',
    '--nav-chip-bg': 'var(--app-surface-overlay)',
    '--nav-chip-border': 'var(--app-border)',
    '--nav-chip-active-bg': 'var(--app-primary-soft)',
    '--nav-chip-active-border': 'rgba(120, 174, 232, 0.42)',
    '--nav-title': 'var(--app-text)',
    '--nav-muted': 'var(--app-text-muted)',
    '--nav-soft': 'var(--app-text-soft)',
    '--nav-primary': 'var(--app-primary)',
    '--nav-label-bg': 'rgba(24, 35, 49, 0.96)',
    '--nav-label-border': 'rgba(111, 138, 167, 0.26)',
    '--nav-label-shadow': '0 4px 14px rgba(0, 0, 0, 0.22)',
    '--nav-label-text': 'var(--app-text)',
    '--trip-page-left-glow': 'rgba(125, 199, 255, 0.28)',
    '--trip-page-right-glow': 'rgba(191, 231, 255, 0.7)',
    '--trip-grid-line': 'rgba(255, 255, 255, 0.38)',
    '--trip-shell-bg': 'linear-gradient(180deg, var(--app-surface-elevated) 0%, var(--app-surface) 100%)',
    '--trip-shell-shadow': 'inset 0 1rpx 0 rgba(255, 255, 255, 0.14)',
    '--trip-card-bg': 'linear-gradient(180deg, var(--app-surface-elevated) 0%, var(--app-surface-soft) 100%)',
    '--trip-card-shadow': '0 12rpx 24rpx var(--app-shadow-color), inset 0 1rpx 0 rgba(255, 255, 255, 0.14)',
    '--trip-filter-chip-bg': 'var(--app-surface-elevated)',
    '--trip-filter-chip-border': 'var(--app-border)',
    '--trip-secondary-btn-bg': 'var(--app-surface-overlay)',
    '--trip-secondary-btn-shadow': '0 8rpx 18rpx var(--app-shadow-color), inset 0 1rpx 0 rgba(255, 255, 255, 0.16)',
    '--trip-create-glow-opacity': '0',
    '--trip-create-glow-bg': 'radial-gradient(circle, rgba(182, 226, 255, 0.42) 0%, rgba(182, 226, 255, 0) 70%)',
  },
} as const

export type AppTheme = 'system' | 'light' | 'dark'

export interface AppSettings {
  notificationsEnabled: boolean
  locationEnabled: boolean
  theme: AppTheme
}

export const APP_THEME_LABELS: Record<AppTheme, string> = Object.freeze({
  system: '跟随系统',
  light: '浅色',
  dark: '深色',
})

export const DEFAULT_APP_SETTINGS: Readonly<AppSettings> = Object.freeze({
  notificationsEnabled: true,
  locationEnabled: true,
  theme: 'system',
})

let memorySettings: AppSettings = cloneAppSettings(DEFAULT_APP_SETTINGS)

function cloneAppSettings(source: AppSettings): AppSettings {
  return {
    notificationsEnabled: source.notificationsEnabled,
    locationEnabled: source.locationEnabled,
    theme: source.theme,
  }
}

function getStorageApi():
  | {
    getStorageSync: (key: string) => unknown
    setStorageSync: (key: string, value: unknown) => void
  }
  | null {
  const api = globalThis.uni
  if (
    api
    && typeof api.getStorageSync === 'function'
    && typeof api.setStorageSync === 'function'
  ) {
    return api
  }
  return null
}

function isTheme(value: unknown): value is AppTheme {
  return value === 'system' || value === 'light' || value === 'dark'
}

function normalizeAppSettings(input: unknown): AppSettings {
  if (!input || typeof input !== 'object') {
    return cloneAppSettings(DEFAULT_APP_SETTINGS)
  }

  const source = input as Partial<AppSettings>
  return {
    notificationsEnabled: typeof source.notificationsEnabled === 'boolean'
      ? source.notificationsEnabled
      : DEFAULT_APP_SETTINGS.notificationsEnabled,
    locationEnabled: typeof source.locationEnabled === 'boolean'
      ? source.locationEnabled
      : DEFAULT_APP_SETTINGS.locationEnabled,
    theme: isTheme(source.theme) ? source.theme : DEFAULT_APP_SETTINGS.theme,
  }
}

function readStoredSettings(): AppSettings {
  const storageApi = getStorageApi()
  if (!storageApi) {
    return cloneAppSettings(memorySettings)
  }

  try {
    return normalizeAppSettings(storageApi.getStorageSync(STORAGE_KEY))
  } catch {
    return cloneAppSettings(memorySettings)
  }
}

function writeStoredSettings(nextSettings: AppSettings): AppSettings {
  memorySettings = cloneAppSettings(nextSettings)

  const storageApi = getStorageApi()
  if (!storageApi) {
    return cloneAppSettings(memorySettings)
  }

  try {
    storageApi.setStorageSync(STORAGE_KEY, memorySettings)
  } catch {
    // Ignore storage write failures and keep in-memory state.
  }

  return cloneAppSettings(memorySettings)
}

export function getAppSettings(): AppSettings {
  memorySettings = readStoredSettings()
  return cloneAppSettings(memorySettings)
}

export function updateAppSettings(patch: Partial<AppSettings>): AppSettings {
  const current = getAppSettings()
  return writeStoredSettings(normalizeAppSettings({
    ...current,
    ...patch,
  }))
}

export function setNotificationsEnabled(enabled: boolean): AppSettings {
  return updateAppSettings({ notificationsEnabled: Boolean(enabled) })
}

export function setLocationEnabled(enabled: boolean): AppSettings {
  return updateAppSettings({ locationEnabled: Boolean(enabled) })
}

export function setAppTheme(theme: AppTheme): AppSettings {
  const nextSettings = updateAppSettings({
    theme: isTheme(theme) ? theme : DEFAULT_APP_SETTINGS.theme,
  })
  applyDocumentTheme(nextSettings.theme)
  return nextSettings
}

export function getThemeLabel(theme: AppTheme): string {
  return APP_THEME_LABELS[theme] ?? APP_THEME_LABELS[DEFAULT_APP_SETTINGS.theme]
}

export function resolveAppliedTheme(theme: AppTheme): 'light' | 'dark' {
  if (theme === 'light' || theme === 'dark') {
    return theme
  }

  if (typeof window !== 'undefined' && typeof window.matchMedia === 'function') {
    return window.matchMedia(DARK_MEDIA_QUERY).matches ? 'dark' : 'light'
  }

  return 'light'
}

export function applyDocumentTheme(theme: AppTheme = getAppSettings().theme): 'light' | 'dark' {
  const appliedTheme = resolveAppliedTheme(theme)
  if (typeof document === 'undefined') {
    return appliedTheme
  }

  const root = document.documentElement
  const tokens = THEME_TOKENS[appliedTheme]
  root.dataset.appTheme = appliedTheme
  root.dataset.appThemePreference = theme
  root.style.colorScheme = appliedTheme
  Object.entries(tokens).forEach(([key, value]) => {
    root.style.setProperty(key, value)
  })
  root.style.backgroundColor = tokens['--app-page-bg']
  document.body?.setAttribute('data-app-theme', appliedTheme)
  document.body?.setAttribute('data-app-theme-preference', theme)
  if (document.body) {
    document.body.style.colorScheme = appliedTheme
    document.body.style.backgroundColor = tokens['--app-page-bg']
  }
  return appliedTheme
}

export function syncDocumentThemeFromSettings(): 'light' | 'dark' {
  return applyDocumentTheme(getAppSettings().theme)
}
