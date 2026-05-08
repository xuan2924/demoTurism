import assert from 'node:assert/strict'
import {
  applyNavigationDestinationToPoints,
  normalizeNavigationDestination,
} from '../src/utils/navigation-destination.js'

const pendingDestination = normalizeNavigationDestination({
  id: 'hotel-1',
  name: '如家酒店',
  address: '海淀区中关村大街1号',
  category: 'hotel',
})

assert.deepEqual(
  pendingDestination,
  {
    externalId: 'hotel-1',
    name: '如家酒店',
    address: '海淀区中关村大街1号',
    category: 'hotel',
    source: 'nearby',
  },
  'nearby item should become a navigation destination payload',
)

assert.equal(normalizeNavigationDestination({ name: '   ' }), null, 'blank destination name should be ignored')
assert.equal(normalizeNavigationDestination(null), null, 'invalid destination payload should be ignored')

const points = [
  { id: 101, name: '校门', closable: false, role: 'origin' },
  { id: 202, name: '旧终点', closable: false, role: 'destination' },
]

const nextPoints = applyNavigationDestinationToPoints(points, pendingDestination)

assert.deepEqual(
  nextPoints,
  [
    { id: 101, name: '校门', closable: false, role: 'origin' },
    { name: '如家酒店', closable: false, role: 'destination' },
  ],
  'pending destination should fill the destination row and clear stale route id',
)

assert.deepEqual(points[1], { id: 202, name: '旧终点', closable: false, role: 'destination' }, 'input points should not be mutated')

console.log('navigation-destination tests passed')
