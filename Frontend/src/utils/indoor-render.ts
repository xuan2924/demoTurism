import type { FeatureGroup, Map as LeafletMap } from 'leaflet'
import type { IndoorMap, IndoorRouteResponse, IndoorRouteStep } from './indoor-api'

export interface IndoorIndexes {
  nodeMap: Map<number, IndoorMap['nodes'][number]>
  edgeMap: Map<number, IndoorMap['edges'][number]>
}

export function buildIndoorIndexes(indoorMap: Pick<IndoorMap, 'nodes' | 'edges'>): IndoorIndexes {
  return {
    nodeMap: new Map((indoorMap?.nodes || []).map((node) => [node.id, node])),
    edgeMap: new Map((indoorMap?.edges || []).map((edge) => [edge.id, edge])),
  }
}

export function getEdgesForFloor(indoorMap: Pick<IndoorMap, 'edges'>, indexes: IndoorIndexes, floor: string) {
  return (indoorMap?.edges || []).filter((edge) => {
    const start = indexes.nodeMap.get(edge.startNode)
    const end = indexes.nodeMap.get(edge.endNode)
    return Boolean(start && end && (start.floor === floor || end.floor === floor))
  })
}

export function getRouteNodeIdsForFloor(nodeIds: number[], indexes: IndoorIndexes, floor: string): number[] {
  const visible: number[] = []
  nodeIds.forEach((nodeId, index) => {
    const current = indexes.nodeMap.get(nodeId)
    const prev = indexes.nodeMap.get(nodeIds[index - 1])
    const next = indexes.nodeMap.get(nodeIds[index + 1])
    if (
      current?.floor === floor ||
      (prev?.floor === floor && current) ||
      (next?.floor === floor && current)
    ) {
      visible.push(nodeId)
    }
  })
  return visible
}

export function formatIndoorStepName(step: IndoorRouteStep, indexes: IndoorIndexes): string {
  if (step.type === 'elevator') {
    return `乘电梯 ${step.fromFloor} -> ${step.toFloor}`
  }
  const first = indexes.nodeMap.get(step.nodeIds[0])
  const last = indexes.nodeMap.get(step.nodeIds[step.nodeIds.length - 1])
  return `${first?.name || '起点'} -> ${last?.name || '终点'}`
}

export function getIndoorRouteFloorFragments(
  route: IndoorRouteResponse | null,
  indexes: IndoorIndexes,
  floor: string,
): number[][] {
  if (!route) return []
  return route.segments
    .map((segment) => getRouteNodeIdsForFloor(segment.nodeIds, indexes, floor))
    .filter((nodeIds) => nodeIds.length >= 2)
}

// #ifdef H5 || APP-PLUS
export function renderIndoorFloor(
  L: typeof import('leaflet'),
  map: LeafletMap,
  indoorMap: IndoorMap,
  floor: string,
  route: IndoorRouteResponse | null,
): FeatureGroup {
  const indexes = buildIndoorIndexes(indoorMap)
  const group = L.featureGroup()

  getEdgesForFloor(indoorMap, indexes, floor).forEach((edge) => {
    const start = indexes.nodeMap.get(edge.startNode)
    const end = indexes.nodeMap.get(edge.endNode)
    if (!start || !end) return
    L.polyline([[start.lat, start.lon], [end.lat, end.lon]], {
      color: start.floor === end.floor ? '#94a3b8' : '#64748b',
      weight: start.floor === end.floor ? 2 : 3,
      opacity: start.floor === end.floor ? 0.64 : 0.9,
      dashArray: start.floor === end.floor ? undefined : '4,6',
    }).addTo(group)
  })

  indoorMap.nodes
    .filter((node) => node.floor === floor)
    .forEach((node) => {
      L.circleMarker([node.lat, node.lon], {
        radius: node.type === '电梯' ? 6 : 4,
        color: node.type === '电梯' ? '#0f766e' : '#2563eb',
        fillColor: node.type === '电梯' ? '#14b8a6' : '#60a5fa',
        fillOpacity: 0.9,
        weight: 1,
      }).bindTooltip(node.name).addTo(group)
    })

  getIndoorRouteFloorFragments(route, indexes, floor).forEach((nodeIds) => {
    const points = nodeIds
      .map((nodeId) => indexes.nodeMap.get(nodeId))
      .filter(Boolean)
      .map((node) => [node!.lat, node!.lon] as [number, number])
    if (points.length >= 2) {
      L.polyline(points, {
        color: '#ef4444',
        weight: 5,
        opacity: 0.9,
      }).addTo(group)
    }
  })

  group.addTo(map)
  return group
}
// #endif
