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
function getNodeTheme(type: string) {
  const normalized = type || ''
  if (normalized.includes('电梯')) {
    return { color: '#7c3aed', fillColor: '#ede9fe', labelClass: 'indoor-label-elevator', short: '梯' }
  }
  if (normalized.includes('入口') || normalized.includes('出口') || normalized.includes('门')) {
    return { color: '#059669', fillColor: '#d1fae5', labelClass: 'indoor-label-entry', short: '门' }
  }
  if (normalized.includes('卫生间') || normalized.includes('洗手间')) {
    return { color: '#0284c7', fillColor: '#e0f2fe', labelClass: 'indoor-label-service', short: '卫' }
  }
  if (normalized.includes('楼梯')) {
    return { color: '#ea580c', fillColor: '#ffedd5', labelClass: 'indoor-label-stair', short: '梯' }
  }
  return { color: '#2563eb', fillColor: '#dbeafe', labelClass: 'indoor-label-room', short: '点' }
}

function escapeHtml(value: string) {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

export function renderIndoorFloor(
  L: typeof import('leaflet'),
  map: LeafletMap,
  indoorMap: IndoorMap,
  floor: string,
  route: IndoorRouteResponse | null,
): FeatureGroup {
  const indexes = buildIndoorIndexes(indoorMap)
  const group = L.featureGroup()
  const floorNodes = indoorMap.nodes.filter((node) => node.floor === floor)

  if (floorNodes.length >= 2) {
    const bounds = L.latLngBounds(floorNodes.map((node) => [node.lat, node.lon] as [number, number]))
    if (bounds.isValid()) {
      const padded = bounds.pad(0.08)
      L.rectangle(padded, {
        color: '#c7d2e3',
        weight: 1,
        opacity: 0.75,
        fillColor: '#f8fbff',
        fillOpacity: 0.74,
        dashArray: '8,8',
        interactive: false,
      }).addTo(group)
    }
  }

  getEdgesForFloor(indoorMap, indexes, floor).forEach((edge) => {
    const start = indexes.nodeMap.get(edge.startNode)
    const end = indexes.nodeMap.get(edge.endNode)
    if (!start || !end) return
    const sameFloor = start.floor === end.floor
    L.polyline([[start.lat, start.lon], [end.lat, end.lon]], {
      color: sameFloor ? '#d8e1ec' : '#c4b5fd',
      weight: sameFloor ? 9 : 7,
      opacity: sameFloor ? 0.52 : 0.32,
      lineCap: 'round',
    }).addTo(group)
    L.polyline([[start.lat, start.lon], [end.lat, end.lon]], {
      color: sameFloor ? '#475569' : '#7c3aed',
      weight: sameFloor ? 3 : 3.4,
      opacity: sameFloor ? 0.82 : 0.94,
      dashArray: sameFloor ? undefined : '6,8',
      lineCap: 'round',
    }).addTo(group)
  })

  floorNodes
    .forEach((node) => {
      const theme = getNodeTheme(node.type)
      const radius = node.type === '电梯' ? 8 : 5.6
      L.circleMarker([node.lat, node.lon], {
        radius,
        color: '#ffffff',
        fillColor: theme.color,
        fillOpacity: 0.96,
        weight: 2.4,
      }).bindTooltip(`${node.name}${node.type ? ` · ${node.type}` : ''}`).addTo(group)

      L.marker([node.lat, node.lon], {
        interactive: false,
        icon: L.divIcon({
          className: 'indoor-node-label-anchor',
          html: `<span class="indoor-node-label ${theme.labelClass}"><b>${theme.short}</b>${escapeHtml(node.name)}</span>`,
          iconSize: [1, 1],
          iconAnchor: [-8, 24],
        }),
      }).addTo(group)
    })

  getIndoorRouteFloorFragments(route, indexes, floor).forEach((nodeIds) => {
    const points = nodeIds
      .map((nodeId) => indexes.nodeMap.get(nodeId))
      .filter(Boolean)
      .map((node) => [node!.lat, node!.lon] as [number, number])
    if (points.length >= 2) {
      L.polyline(points, {
        color: '#ffffff',
        weight: 12,
        opacity: 0.94,
        lineCap: 'round',
        lineJoin: 'round',
      }).addTo(group)
      L.polyline(points, {
        color: '#dc2626',
        weight: 6,
        opacity: 0.96,
        lineCap: 'round',
        lineJoin: 'round',
      }).addTo(group)

      const middle = points[Math.floor((points.length - 1) / 2)]
      if (middle) {
        L.marker(middle, {
          interactive: false,
          icon: L.divIcon({
            className: 'indoor-route-chip-anchor',
            html: '<span class="indoor-route-chip">路线</span>',
            iconSize: [1, 1],
            iconAnchor: [18, 18],
          }),
        }).addTo(group)
      }
    }
  })

  group.addTo(map)
  return group
}
// #endif
