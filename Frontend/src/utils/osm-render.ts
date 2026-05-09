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

const SUBTLE_ROAD_COLOR = '#c7ced6'
const SUBTLE_LINE_COLOR = '#d3d9df'
const SUBTLE_POI_STROKE = '#c2c9d1'
const SUBTLE_POI_FILL = '#dfe4e9'
const SUBTLE_POLYGON_STROKE = '#cfd5db'
const SUBTLE_POLYGON_FILL = '#eef1f4'

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value))
}

function getZoomMetrics(zoom: number) {
  const normalized = clamp((zoom - 15) / 3, -1, 1)
  return {
    lineWeight: clamp(1.2 + normalized * 0.9, 0.8, 2.1),
    roadWeight: clamp(1.6 + normalized * 1.1, 1.1, 2.7),
    polygonWeight: clamp(0.5 + normalized * 0.25, 0.35, 0.8),
    polygonFillOpacity: clamp(0.06 + Math.max(normalized, 0) * 0.08, 0.05, 0.14),
    poiRadius: clamp(1.8 + normalized * 1.6, 1.2, 3.4),
    poiStrokeWeight: clamp(0.55 + normalized * 0.25, 0.45, 0.8),
  }
}

function pickStyle(tags: Tags | undefined): StyleSet {
  return pickStyleByZoom(tags, 15)
}

function pickStyleByZoom(tags: Tags | undefined, zoom: number): StyleSet {
  const metrics = getZoomMetrics(zoom)
  const base: StyleSet = {
    polyline: { color: SUBTLE_LINE_COLOR, weight: metrics.lineWeight, opacity: 0.82 },
    polygon: { color: SUBTLE_POLYGON_STROKE, weight: metrics.polygonWeight, fillColor: SUBTLE_POLYGON_FILL, fillOpacity: metrics.polygonFillOpacity },
    circle: { color: SUBTLE_POI_STROKE, weight: metrics.poiStrokeWeight, fillColor: SUBTLE_POI_FILL, fillOpacity: 0.88, radius: metrics.poiRadius } as PathOptions & { radius: number },
  }
  if (!tags) return base

  if (tags.highway) {
    base.polyline = { color: SUBTLE_ROAD_COLOR, weight: metrics.roadWeight, opacity: 0.92 }
  } else if (tags.railway) {
    base.polyline = { color: SUBTLE_LINE_COLOR, weight: metrics.lineWeight, opacity: 0.72, dashArray: '6 4' }
  } else if (tags.waterway || tags.natural === 'water') {
    base.polyline = { color: '#4ea3d9', weight: metrics.lineWeight, opacity: 0.88 }
    base.polygon = { color: '#9dcce7', weight: metrics.polygonWeight, fillColor: '#dcedf7', fillOpacity: clamp(metrics.polygonFillOpacity + 0.04, 0.08, 0.18) }
  } else if (tags.building) {
    base.polygon = { color: '#d8cbbb', weight: metrics.polygonWeight, fillColor: '#f3ece4', fillOpacity: clamp(metrics.polygonFillOpacity + 0.02, 0.06, 0.16) }
  } else if (tags.landuse === 'forest' || tags.natural === 'wood' || tags.leisure === 'park' || tags.landuse === 'grass') {
    base.polygon = { color: '#b8d5b0', weight: metrics.polygonWeight, fillColor: '#ebf5e6', fillOpacity: clamp(metrics.polygonFillOpacity + 0.01, 0.06, 0.14) }
  } else if (tags.leisure === 'pitch' || tags.leisure === 'playground') {
    base.polygon = { color: '#c3d7ba', weight: metrics.polygonWeight, fillColor: '#edf5e8', fillOpacity: clamp(metrics.polygonFillOpacity + 0.01, 0.06, 0.14) }
  }

  if (tags.tourism || tags.historic || tags.amenity || tags.shop || tags.leisure || tags.natural) {
    base.circle = { color: SUBTLE_POI_STROKE, weight: metrics.poiStrokeWeight, fillColor: SUBTLE_POI_FILL, fillOpacity: 0.88, radius: clamp(metrics.poiRadius + 0.2, 1.4, 3.6) } as PathOptions & { radius: number }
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
  const currentZoom = map.getZoom()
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
    const style = pickStyleByZoom(el.tags, currentZoom)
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
    const style = pickStyleByZoom(el.tags, currentZoom)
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
    const style = pickStyleByZoom(el.tags, currentZoom)
    const marker = L.circleMarker([el.lat, el.lon], style.circle)
    const name = el.tags?.name
    if (name) marker.bindTooltip(name)
    layers.push(marker)
  }

  const group = L.featureGroup(layers)
  group.addTo(map)
  return group
}
