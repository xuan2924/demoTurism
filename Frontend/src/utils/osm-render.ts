import type {
  FeatureGroup,
  LatLngExpression,
  LatLngTuple,
  Layer,
  Map as LeafletMap,
  PathOptions,
} from 'leaflet'
import L from 'leaflet'

type Tags = Record<string, string>

interface OsmNode {
  type: 'node'
  id: number
  lat: number
  lon: number
  tags?: Tags
}

interface OsmWay {
  type: 'way'
  id: number
  nodes: number[]
  tags?: Tags
}

interface OsmRelationMember {
  type: 'node' | 'way' | 'relation'
  ref: number
  role: string
}

interface OsmRelation {
  type: 'relation'
  id: number
  members: OsmRelationMember[]
  tags?: Tags
}

type OsmElement = OsmNode | OsmWay | OsmRelation

export interface OverpassJson {
  version?: number
  generator?: string
  elements: OsmElement[]
}

const POI_TAG_KEYS = ['tourism', 'amenity', 'shop', 'historic', 'leisure', 'natural']

const AREA_WAY_KEYS: Record<string, true> = {
  building: true,
  landuse: true,
  leisure: true,
  amenity: true,
  natural: true,
  waterway: true,
  area: true,
  man_made: true,
  boundary: true,
}

interface StyleSet {
  polyline: PathOptions
  polygon: PathOptions
  circle: PathOptions
}

function pickStyle(tags: Tags | undefined): StyleSet {
  const base: StyleSet = {
    polyline: { color: '#7a8b99', weight: 2, opacity: 0.9 },
    polygon: { color: '#8f9aa3', weight: 1, fillColor: '#d6dde3', fillOpacity: 0.55 },
    circle: { color: '#ff6b6b', weight: 1, fillColor: '#ffb3b3', fillOpacity: 0.9, radius: 4 } as PathOptions & { radius: number },
  }
  if (!tags) return base

  if (tags.highway) {
    base.polyline = { color: '#4a5866', weight: 3, opacity: 0.9 }
  } else if (tags.railway) {
    base.polyline = { color: '#555', weight: 2, opacity: 0.8, dashArray: '6 4' }
  } else if (tags.waterway || tags.natural === 'water') {
    base.polyline = { color: '#4ea3d9', weight: 2, opacity: 0.9 }
    base.polygon = { color: '#4ea3d9', weight: 1, fillColor: '#b7dcf0', fillOpacity: 0.55 }
  } else if (tags.building) {
    base.polygon = { color: '#b79b85', weight: 1, fillColor: '#e4d4c1', fillOpacity: 0.7 }
  } else if (tags.landuse === 'forest' || tags.natural === 'wood' || tags.leisure === 'park' || tags.landuse === 'grass') {
    base.polygon = { color: '#6aa36a', weight: 1, fillColor: '#c7e2b8', fillOpacity: 0.6 }
  } else if (tags.leisure === 'pitch' || tags.leisure === 'playground') {
    base.polygon = { color: '#8ab17d', weight: 1, fillColor: '#d6e9c7', fillOpacity: 0.6 }
  }

  if (tags.tourism) {
    base.circle = { color: '#d97706', weight: 1, fillColor: '#fbbf24', fillOpacity: 0.95, radius: 5 } as PathOptions & { radius: number }
  } else if (tags.historic) {
    base.circle = { color: '#7c3aed', weight: 1, fillColor: '#c4b5fd', fillOpacity: 0.95, radius: 5 } as PathOptions & { radius: number }
  } else if (tags.amenity) {
    base.circle = { color: '#0ea5e9', weight: 1, fillColor: '#7dd3fc', fillOpacity: 0.95, radius: 4 } as PathOptions & { radius: number }
  }

  return base
}

function isPoiNode(tags: Tags | undefined): boolean {
  if (!tags) return false
  if (tags.name) return true
  return POI_TAG_KEYS.some((k) => tags[k])
}

function wayIsArea(way: OsmWay, closed: boolean): boolean {
  if (!closed) return false
  const tags = way.tags
  if (!tags) return false
  if (tags.area === 'yes') return true
  if (tags.area === 'no') return false
  for (const k of Object.keys(tags)) {
    if (AREA_WAY_KEYS[k]) return true
  }
  return false
}

function wayLatLngs(way: OsmWay, nodeMap: Map<number, LatLngTuple>): LatLngTuple[] {
  const list: LatLngTuple[] = []
  for (const ref of way.nodes) {
    const p = nodeMap.get(ref)
    if (p) list.push(p)
  }
  return list
}

export function renderOsm(map: LeafletMap, osm: OverpassJson): FeatureGroup {
  const nodeMap = new Map<number, LatLngTuple>()
  const wayMap = new Map<number, OsmWay>()

  for (const el of osm.elements) {
    if (el.type === 'node') {
      nodeMap.set(el.id, [el.lat, el.lon])
    } else if (el.type === 'way') {
      wayMap.set(el.id, el)
    }
  }

  const layers: Layer[] = []
  const renderedWayIds = new Set<number>()

  for (const el of osm.elements) {
    if (el.type !== 'relation') continue
    if (el.tags?.type !== 'multipolygon') continue
    const outers: LatLngTuple[][] = []
    const inners: LatLngTuple[][] = []
    for (const m of el.members) {
      if (m.type !== 'way') continue
      const way = wayMap.get(m.ref)
      if (!way) continue
      const ring = wayLatLngs(way, nodeMap)
      if (ring.length < 3) continue
      if (m.role === 'inner') inners.push(ring)
      else outers.push(ring)
      renderedWayIds.add(way.id)
    }
    if (outers.length === 0) continue
    const style = pickStyle(el.tags)
    const latlngs: LatLngExpression[][][] = outers.map((outer) => [outer, ...inners])
    const poly = L.polygon(latlngs, style.polygon)
    const name = el.tags?.name
    if (name) poly.bindTooltip(name)
    layers.push(poly)
  }

  for (const el of osm.elements) {
    if (el.type !== 'way') continue
    if (renderedWayIds.has(el.id)) continue
    const pts = wayLatLngs(el, nodeMap)
    if (pts.length < 2) continue
    const closed = pts.length >= 4 && pts[0][0] === pts[pts.length - 1][0] && pts[0][1] === pts[pts.length - 1][1]
    const style = pickStyle(el.tags)
    let layer: Layer
    if (wayIsArea(el, closed)) {
      layer = L.polygon(pts, style.polygon)
    } else {
      layer = L.polyline(pts, style.polyline)
    }
    const name = el.tags?.name
    if (name) (layer as L.Path).bindTooltip(name)
    layers.push(layer)
  }

  for (const el of osm.elements) {
    if (el.type !== 'node') continue
    if (!isPoiNode(el.tags)) continue
    const style = pickStyle(el.tags)
    const marker = L.circleMarker([el.lat, el.lon], style.circle)
    const name = el.tags?.name
    if (name) marker.bindTooltip(name)
    layers.push(marker)
  }

  const group = L.featureGroup(layers)
  group.addTo(map)
  return group
}
