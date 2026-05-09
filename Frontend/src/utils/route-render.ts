import type { OverpassJson } from './osm-render'

export type Coordinate = [number, number]

export interface OsmIndexes {
  nodeMap: Map<number, Coordinate>
  wayNodeMap: Map<number, number[]>
  elementCoordMap: Map<number, Coordinate>
}

interface MarkerInfo {
  elementId: number
  index: number
  coordinate: Coordinate | null
}

function avgCoordinate(points: Coordinate[]): Coordinate {
  const total = points.reduce(
    (acc, point) => {
      acc[0] += point[0]
      acc[1] += point[1]
      return acc
    },
    [0, 0] as Coordinate
  )
  return [total[0] / points.length, total[1] / points.length]
}

export function buildOsmIndexes(osm: OverpassJson): OsmIndexes {
  const nodeMap = new Map<number, Coordinate>()
  const wayNodeMap = new Map<number, number[]>()
  const elementCoordMap = new Map<number, Coordinate>()

  for (const el of osm.elements) {
    if (el.type === 'node') {
      const coordinate: Coordinate = [el.lat, el.lon]
      nodeMap.set(el.id, coordinate)
      elementCoordMap.set(el.id, coordinate)
      continue
    }

    if (el.type === 'way') {
      wayNodeMap.set(el.id, el.nodes)
    }
  }

  for (const [wayId, nodeIds] of wayNodeMap) {
    const points: Coordinate[] = []
    for (const nodeId of nodeIds) {
      const point = nodeMap.get(nodeId)
      if (point) points.push(point)
    }
    if (points.length > 0) {
      elementCoordMap.set(wayId, avgCoordinate(points))
    }
  }

  for (const el of osm.elements) {
    if (el.type !== 'relation') continue

    const points: Coordinate[] = []
    for (const member of el.members) {
      const point = elementCoordMap.get(member.ref)
      if (point) points.push(point)
    }

    if (points.length > 0) {
      elementCoordMap.set(el.id, avgCoordinate(points))
    }
  }

  return { nodeMap, wayNodeMap, elementCoordMap }
}

export function buildOrderMarkers(order: number[], indexes: OsmIndexes): MarkerInfo[] {
  return order.map((elementId, index) => ({
    elementId,
    index,
    coordinate: indexes.elementCoordMap.get(elementId) ?? null,
  }))
}
