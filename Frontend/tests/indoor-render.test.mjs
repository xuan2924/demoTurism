import assert from 'node:assert/strict'
import test from 'node:test'

import {
  buildIndoorIndexes,
  getEdgesForFloor,
  getRouteNodeIdsForFloor,
  formatIndoorStepName,
} from '../src/utils/indoor-render.js'

const indoorMap = {
  nodes: [
    { id: 1, name: 'DIOR', type: '时尚品牌', floor: '1L', lat: 1, lon: 1, connectedEdgeIds: [1] },
    { id: 2, name: '麻六记', type: '餐厅', floor: '1L', lat: 2, lon: 2, connectedEdgeIds: [1, 2] },
    { id: 10, name: '2L电梯', type: '电梯', floor: '2L', lat: 3, lon: 3, connectedEdgeIds: [2] },
  ],
  edges: [
    { id: 1, startNode: 1, endNode: 2, distance: 20, walkSpeed: 1, bikeSpeed: 0, ebikeSpeed: 0 },
    { id: 2, startNode: 2, endNode: 10, distance: 0, walkSpeed: 1, bikeSpeed: 0, ebikeSpeed: 0 },
  ],
}

test('buildIndoorIndexes maps nodes and edges by id', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.equal(indexes.nodeMap.get(1).name, 'DIOR')
  assert.equal(indexes.edgeMap.get(2).endNode, 10)
})

test('getEdgesForFloor includes same-floor edges and cross-floor elevator edges touching floor', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.deepEqual(getEdgesForFloor(indoorMap, indexes, '1L').map((edge) => edge.id), [1, 2])
  assert.deepEqual(getEdgesForFloor(indoorMap, indexes, '2L').map((edge) => edge.id), [2])
})

test('getRouteNodeIdsForFloor keeps contiguous route nodes visible on the floor', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.deepEqual(getRouteNodeIdsForFloor([1, 2, 10], indexes, '1L'), [1, 2, 10])
  assert.deepEqual(getRouteNodeIdsForFloor([1, 2, 10], indexes, '2L'), [2, 10])
})

test('formatIndoorStepName formats walk and elevator steps', () => {
  const indexes = buildIndoorIndexes(indoorMap)

  assert.equal(
    formatIndoorStepName({ type: 'walk', fromFloor: '1L', toFloor: '1L', nodeIds: [1, 2], distance: 20, duration: 20 }, indexes),
    'DIOR -> 麻六记'
  )
  assert.equal(
    formatIndoorStepName({ type: 'elevator', fromFloor: '1L', toFloor: '2L', nodeIds: [2, 10], distance: 0, duration: 1 }, indexes),
    '乘电梯 1L -> 2L'
  )
})
