function readString(value) {
  return typeof value === 'string' ? value.trim() : ''
}

export function normalizeNavigationDestination(value) {
  if (!value || typeof value !== 'object') return null

  const name = readString(value.name)
  if (!name) return null

  const externalId = readString(value.externalId) || readString(value.id)
  const address = readString(value.address)
  const category = readString(value.category)

  return {
    ...(externalId ? { externalId } : {}),
    name,
    ...(address ? { address } : {}),
    ...(category ? { category } : {}),
    source: 'nearby',
  }
}

export function applyNavigationDestinationToPoints(points, destination) {
  return points.map((point) => {
    if (point.role !== 'destination') return { ...point }

    const { id: _staleInternalId, ...rest } = point
    return {
      ...rest,
      name: destination.name,
    }
  })
}
