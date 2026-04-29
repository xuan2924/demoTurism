// 从 OSM JSON 过滤有 name 的 node/way
export interface SpotItem {
  id: number
  name: string
  initial: string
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

// Mock OSM 数据用于无后端时独立开发测试
export const MOCK_OSM_DATA: OverpassJson = {
  version: 0.6,
  generator: "Mock Data",
  osm3s: {
    timestamp_osm_base: "2026-04-23T00:00:00Z",
    timestamp_areas_base: "2026-04-23T00:00:00Z",
    copyright: "Mock data for testing"
  },
  elements: [
    // 景点节点
    { type: "node", id: 1001, lat: 39.9969, lon: 116.2789, tags: { name: "东宫门" } },
    { type: "node", id: 1002, lat: 39.9980, lon: 116.2810, tags: { name: "长廊" } },
    { type: "node", id: 1003, lat: 39.9995, lon: 116.2830, tags: { name: "排云殿" } },
    { type: "node", id: 1004, lat: 40.0005, lon: 116.2850, tags: { name: "佛香阁" } },
    { type: "node", id: 1005, lat: 40.0015, lon: 116.2840, tags: { name: "智慧海" } },
    { type: "node", id: 1006, lat: 40.0000, lon: 116.2820, tags: { name: "听鹂馆" } },
    { type: "node", id: 1007, lat: 39.9985, lon: 116.2800, tags: { name: "石舫" } },
    { type: "node", id: 1008, lat: 39.9970, lon: 116.2770, tags: { name: "十七孔桥" } },
    { type: "node", id: 1009, lat: 39.9955, lon: 116.2750, tags: { name: "南湖岛" } },
    { type: "node", id: 1010, lat: 39.9940, lon: 116.2730, tags: { name: "西堤" } },
    { type: "node", id: 1011, lat: 39.9960, lon: 116.2795, tags: { name: "仁寿殿" } },
    { type: "node", id: 1012, lat: 39.9975, lon: 116.2785, tags: { name: "玉澜堂" } },
    // 设施节点
    { type: "node", id: 2001, lat: 39.9972, lon: 116.2782, tags: { name: "游客服务中心" } },
    { type: "node", id: 2002, lat: 39.9965, lon: 116.2790, tags: { name: "公共厕所" } },
    { type: "node", id: 2003, lat: 39.9988, lon: 116.2815, tags: { name: "小卖部" } },
    { type: "node", id: 2004, lat: 40.0000, lon: 116.2835, tags: { name: "茶室" } },
    // 道路
    { type: "way", id: 3001, nodes: [1001, 1011, 1012, 1002], tags: { name: "北宫门路", highway: "footway" } },
    { type: "way", id: 3002, nodes: [1002, 1003, 1004, 1005], tags: { name: "登山步道", highway: "footway" } },
    { type: "way", id: 3003, nodes: [1006, 1007], tags: { name: "昆明湖东路", highway: "footway" } },
    { type: "way", id: 3004, nodes: [1008, 1009, 1010], tags: { name: "西堤步道", highway: "footway" } },
  ]
}

export function getMockOsmData(): OverpassJson {
  return MOCK_OSM_DATA
}

export function getInternalSpots(osm: OverpassJson): SpotItem[] {
  return osm.elements
    .filter(el => el.type !== 'relation' && el.tags?.name)
    .map(el => ({
      id: el.id,
      name: el.tags!.name!,
      initial: getInternalSpotInitial(el.tags!.name!)
    }))
}

export function getInternalSpotInitial(name: string): string {
  const first = name.trim().charAt(0).toUpperCase()
  return /^[A-Z]$/.test(first) ? first : '#'
}

function historyKey(spotName: string): string {
  return `internalSpotHistory_${spotName || 'default'}`
}

export function getInternalSpotHistory(spotName: string): SpotItem[] {
  try {
    const history = uni.getStorageSync(historyKey(spotName))
    return Array.isArray(history) ? history : []
  } catch {
    return []
  }
}

export function saveInternalSpotHistory(spotName: string, spot: SpotItem): void {
  try {
    let history = getInternalSpotHistory(spotName).filter(item => item.id !== spot.id)
    history.unshift(spot)
    if (history.length > 20) history = history.slice(0, 20)
    uni.setStorageSync(historyKey(spotName), history)
  } catch { /* ignore */ }
}

export function clearInternalSpotHistory(spotName: string): void {
  try {
    uni.removeStorageSync(historyKey(spotName))
  } catch { /* ignore */ }
}
