export interface NavigationDestinationPayload {
  externalId?: string
  name: string
  address?: string
  category?: string
  source: 'nearby'
}

interface RoutePointLike {
  id?: number
  name: string
  closable: boolean
  role: 'origin' | 'destination' | 'waypoint'
  index?: number
}

function readString(value: unknown) {
  return typeof value === 'string' ? value.trim() : ''
}

export function normalizeNavigationDestination(value: unknown): NavigationDestinationPayload | null {
  if (!value || typeof value !== 'object') return null

  const source = value as Record<string, unknown>
  const name = readString(source.name)
  if (!name) return null

  const externalId = readString(source.externalId) || readString(source.id)
  const address = readString(source.address)
  const category = readString(source.category)

  return {
    ...(externalId ? { externalId } : {}),
    name,
    ...(address ? { address } : {}),
    ...(category ? { category } : {}),
    source: 'nearby',
  }
}

export function applyNavigationDestinationToPoints<T extends RoutePointLike>(
  points: T[],
  destination: NavigationDestinationPayload,
): T[] {
  return points.map((point) => {
    if (point.role !== 'destination') return { ...point }

    const { id: _staleInternalId, ...rest } = point
    return {
      ...rest,
      name: destination.name,
    } as T
  })
}
