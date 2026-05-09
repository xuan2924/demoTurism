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

type NamedElement = Extract<OverpassJson['elements'][number], { type: 'node' | 'way' }>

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

  return element.type === 'node'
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
  const items = osm.elements
    .filter((element): element is NamedElement => element.type !== 'relation')
    .filter(shouldIncludeInternalElement)
    .map((element) => {
      let lat: number | undefined
      let lon: number | undefined
      if (element.type === 'node') {
        lat = element.lat
        lon = element.lon
      } else if (element.type === 'way' && element.nodes && element.nodes.length > 0) {
        // we just use the first node's lat/lon if we can find it in osm.elements,
        // to be precise we should build a lookup, but for simplicity let's find the first node
        const firstNode = osm.elements.find((e) => e.type === 'node' && e.id === element.nodes![0])
        if (firstNode && firstNode.type === 'node') {
          lat = firstNode.lat
          lon = firstNode.lon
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
