export interface HomeMetricItem {
  label: string
  value: string
}

export interface HomeActionMosaicItem {
  key: string
  eyebrow: string
  title: string
  subtitle: string
  badge: string
  icon: string
  variant: 'ocean' | 'sand' | 'forest'
  featured?: boolean
}

export interface HomePromptItem {
  key: string
  label: string
  helper: string
}

export interface HomeTabItem {
  key: string
  label: string
  icon: string
  activeIcon: string
}

export interface HomeHotPreviewItem {
  id: number
  rank: number
  name: string
  description: string
  metaText: string
  imageUrl: string
}

export interface RecommendationTagChip {
  label: string
  matched: boolean
}

export interface HomeRecommendationPreviewItem {
  id: number
  name: string
  description?: string
  tags: RecommendationTagChip[]
  initial: string
  imageUrl: string
  badgeText?: string
  accent?: 'warm' | 'cool'
}
