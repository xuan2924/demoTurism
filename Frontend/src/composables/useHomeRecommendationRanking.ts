import { onMounted, ref, shallowRef } from 'vue'

import {
  getHomeRecommendationRanking,
  type RecommendationRankingApiItem,
} from '../utils/spot-api'

interface UseHomeRecommendationRankingOptions {
  autoLoad?: boolean
  onUnauthorized?: () => void
}

export function useHomeRecommendationRanking(
  topK: number = 3,
  options: UseHomeRecommendationRankingOptions = {},
) {
  const recommendationRankingItems = ref<RecommendationRankingApiItem[]>([])
  const isLoading = shallowRef(false)
  const errorMessage = shallowRef('')
  const isUnauthorized = shallowRef(false)

  async function loadRecommendationRanking(): Promise<void> {
    isLoading.value = true
    errorMessage.value = ''

    try {
      recommendationRankingItems.value = await getHomeRecommendationRanking(topK)
      isUnauthorized.value = false
    } catch (error) {
      recommendationRankingItems.value = []
      const message = error instanceof Error ? error.message : '推荐榜加载失败'
      if (message === '请先登录') {
        isUnauthorized.value = true
        errorMessage.value = ''
        options.onUnauthorized?.()
        return
      }

      isUnauthorized.value = false
      errorMessage.value = '推荐榜加载失败'
      console.error('加载推荐榜失败:', error)
    } finally {
      isLoading.value = false
    }
  }

  function resetRecommendationRanking(): void {
    recommendationRankingItems.value = []
    isLoading.value = false
    errorMessage.value = ''
    isUnauthorized.value = false
  }

  if (options.autoLoad !== false) {
    onMounted(() => {
      void loadRecommendationRanking()
    })
  }

  return {
    recommendationRankingItems,
    isLoading,
    errorMessage,
    isUnauthorized,
    loadRecommendationRanking,
    resetRecommendationRanking,
  }
}
