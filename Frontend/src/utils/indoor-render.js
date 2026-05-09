export function buildIndoorIndexes(indoorMap) {
  return {
    nodeMap: new Map((indoorMap?.nodes || []).map((node) => [node.id, node])),
    edgeMap: new Map((indoorMap?.edges || []).map((edge) => [edge.id, edge])),
  }
}

export function getEdgesForFloor(indoorMap, indexes, floor) {
  return (indoorMap?.edges || []).filter((edge) => {
    const start = indexes.nodeMap.get(edge.startNode)
    const end = indexes.nodeMap.get(edge.endNode)
    return Boolean(start && end && (start.floor === floor || end.floor === floor))
  })
}

export function getRouteNodeIdsForFloor(nodeIds, indexes, floor) {
  const visible = []
  for (let index = 0; index < nodeIds.length; index += 1) {
    const current = indexes.nodeMap.get(nodeIds[index])
    const prev = indexes.nodeMap.get(nodeIds[index - 1])
    const next = indexes.nodeMap.get(nodeIds[index + 1])
    if (
      current?.floor === floor ||
      (prev?.floor === floor && current) ||
      (next?.floor === floor && current)
    ) {
      visible.push(nodeIds[index])
    }
  }
  return visible
}

export function formatIndoorStepName(step, indexes) {
  if (step.type === 'elevator') {
    return `乘电梯 ${step.fromFloor} -> ${step.toFloor}`
  }
  const first = indexes.nodeMap.get(step.nodeIds[0])
  const last = indexes.nodeMap.get(step.nodeIds[step.nodeIds.length - 1])
  return `${first?.name || '起点'} -> ${last?.name || '终点'}`
}
