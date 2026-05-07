import type { RecommendationTagChip } from '../home/home.types'

export interface RecommendationRankingItem {
  id: number
  rank: number
  name: string
  description: string
  tags: RecommendationTagChip[]
  initial: string
  imageUrl: string
  badgeText?: string
  accent?: 'warm' | 'cool'
}
