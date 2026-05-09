declare const __BACKEND_API_BASE__: string | undefined

export const BACKEND_API_BASE = (typeof __BACKEND_API_BASE__ === 'string' ? __BACKEND_API_BASE__ : '')
  .trim()
  .replace(/\/+$/, '')

export function buildApiUrl(path: string): string {
  const normalizedPath = path.startsWith('/') ? path : `/${path}`
  return `${BACKEND_API_BASE}${normalizedPath}`
}

