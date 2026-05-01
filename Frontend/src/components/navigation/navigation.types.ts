export type NavigationScene = 'outdoor' | 'indoor'

export type StrategyType = 'distance' | 'time' | 'transport'

export interface RoutePoint {
  id?: number
  name: string
  closable: boolean
  role: 'origin' | 'destination' | 'waypoint'
  index?: number
}

export interface PathListItem {
  idx: number
  name: string
  meta: string
  color: string
  details?: PathListDetailItem[]
}

export interface PathListDetailItem {
  key: string
  name: string
  meta: string
}

export interface NavigationTabItem {
  key: string
  label: string
  icon: string
  activeIcon?: string
  url: string
}
