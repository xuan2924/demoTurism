import type { OverpassJson } from './osm-render'

export interface InternalSpotItem {
  id: number
  name: string
  initial: string
  lat?: number
  lon?: number
}

const INTERNAL_SPOT_HISTORY_LIMIT = 20
const INTERNAL_INCLUDE_KEYS = ['tourism', 'amenity', 'shop', 'historic', 'leisure', 'building', 'office', 'public_transport'] as const
const INTERNAL_EXCLUDE_KEYS = ['highway', 'railway', 'waterway', 'barrier', 'boundary', 'landuse'] as const
const PINYIN_BOUNDARIES = [
  ['A', '阿'],
  ['B', '芭'],
  ['C', '擦'],
  ['D', '搭'],
  ['E', '蛾'],
  ['F', '发'],
  ['G', '噶'],
  ['H', '哈'],
  ['J', '击'],
  ['K', '喀'],
  ['L', '垃'],
  ['M', '妈'],
  ['N', '拿'],
  ['O', '哦'],
  ['P', '啪'],
  ['Q', '期'],
  ['R', '然'],
  ['S', '撒'],
  ['T', '塌'],
  ['W', '挖'],
  ['X', '昔'],
  ['Y', '压'],
  ['Z', '匝'],
] as const

const pinyinCollator = typeof Intl !== 'undefined'
  ? new Intl.Collator('zh-CN-u-co-pinyin')
  : null

type NamedElement = Extract<OverpassJson['elements'][number], { type: 'node' | 'way' | 'relation' }>

function historyKey(spotName: string): string {
  return `internalSpotHistory_${spotName || 'default'}`
}

function shouldIncludeInternalElement(element: NamedElement): boolean {
  const tags = element.tags
  if (!tags?.name) return false

  if (INTERNAL_INCLUDE_KEYS.some((key) => Boolean(tags[key]))) {
    return true
  }

  if (INTERNAL_EXCLUDE_KEYS.some((key) => Boolean(tags[key]))) {
    return false
  }

  // 有 name 的 node/way/relation 都保留（排除无意义的纯几何元素）
  return true
}

export function getInternalSpotInitial(name: string): string {
  const firstChar = name.trim().charAt(0)
  if (!firstChar) return '#'

  const normalized = firstChar.toUpperCase()
  if (normalized >= 'A' && normalized <= 'Z') {
    return normalized
  }

  if (!pinyinCollator) {
    return '#'
  }

  for (let index = PINYIN_BOUNDARIES.length - 1; index >= 0; index -= 1) {
    const [initial, boundary] = PINYIN_BOUNDARIES[index]
    if (pinyinCollator.compare(firstChar, boundary) >= 0) {
      return initial
    }
  }

  return '#'
}

export function getInternalSpots(osm: OverpassJson): InternalSpotItem[] {
  // 预构建 node 坐标索引，用于 way/relation 坐标计算
  const nodeCoords = new Map<number, { lat: number; lon: number }>()
  for (const el of osm.elements) {
    if (el.type === 'node') {
      nodeCoords.set(el.id, { lat: el.lat, lon: el.lon })
    }
  }

  const items = (osm.elements as NamedElement[])
    .filter(shouldIncludeInternalElement)
    .map((element) => {
      let lat: number | undefined
      let lon: number | undefined
      if (element.type === 'node') {
        lat = element.lat
        lon = element.lon
      } else if (element.type === 'way' && element.nodes && element.nodes.length > 0) {
        const first = nodeCoords.get(element.nodes[0])
        if (first) {
          lat = first.lat
          lon = first.lon
        }
      } else if (element.type === 'relation' && element.members) {
        // 收集所有成员 node 的坐标，计算质心
        const coords: Array<{ lat: number; lon: number }> = []
        for (const member of element.members) {
          if (member.type === 'node') {
            const c = nodeCoords.get(member.ref)
            if (c) coords.push(c)
          } else if (member.type === 'way') {
            const way = osm.elements.find((e) => e.type === 'way' && e.id === member.ref) as { type: 'way'; nodes?: number[] } | undefined
            if (way?.nodes) {
              const c = nodeCoords.get(way.nodes[0])
              if (c) coords.push(c)
            }
          }
        }
        if (coords.length > 0) {
          lat = coords.reduce((s, c) => s + c.lat, 0) / coords.length
          lon = coords.reduce((s, c) => s + c.lon, 0) / coords.length
        }
      }
      return {
        id: element.id,
        name: element.tags!.name!,
        initial: getInternalSpotInitial(element.tags!.name!),
        lat,
        lon,
      }
    })

  items.sort((left, right) => {
    if (left.initial === right.initial) {
      return left.name.localeCompare(right.name, 'zh-CN')
    }
    if (left.initial === '#') return 1
    if (right.initial === '#') return -1
    return left.initial.localeCompare(right.initial)
  })

  return items
}

export function getInternalSpotHistory(spotName: string): InternalSpotItem[] {
  try {
    const history = uni.getStorageSync(historyKey(spotName))
    return Array.isArray(history) ? history : []
  } catch {
    return []
  }
}

export function saveInternalSpotHistory(spotName: string, spot: InternalSpotItem): void {
  try {
    const history = getInternalSpotHistory(spotName)
      .filter((item) => item.id !== spot.id)
    history.unshift(spot)
    uni.setStorageSync(historyKey(spotName), history.slice(0, INTERNAL_SPOT_HISTORY_LIMIT))
  } catch {
    // ignore storage errors
  }
}

export function clearInternalSpotHistory(spotName: string): void {
  try {
    uni.removeStorageSync(historyKey(spotName))
  } catch {
    // ignore storage errors
  }
}
