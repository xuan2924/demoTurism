// 从 OSM JSON 过滤有 name 的 node/way
export interface SpotItem {
  id: number
  name: string
}

export interface OverpassJson {
  version: number
  generator: string
  osm3s: {
    timestamp_osm_base: string
    timestamp_areas_base: string
    copyright: string
  }
  elements: OverpassElement[]
}

export interface OverpassElement {
  type: 'node' | 'way' | 'relation'
  id: number
  lat?: number
  lon?: number
  nodes?: number[]
  tags?: {
    name?: string
    [key: string]: any
  }
}

export function getInternalSpots(osm: OverpassJson): SpotItem[] {
  return osm.elements
    .filter(el => el.type !== 'relation' && el.tags?.name)
    .map(el => ({
      id: el.id,
      name: el.tags!.name!
    }))
}
