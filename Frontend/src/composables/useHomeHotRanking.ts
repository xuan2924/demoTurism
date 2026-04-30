import { onMounted, ref, shallowRef } from 'vue'

import { getHomeHotRanking, type HomeHotRankingItem } from '../utils/spot-api'

export function useHomeHotRanking(topK: number = 3) {
  const hotRankingItems = ref<HomeHotRankingItem[]>([])
  const isLoading = shallowRef(false)
  const errorMessage = shallowRef('')

  async function loadHotRanking(): Promise<void> {
    isLoading.value = true
    errorMessage.value = ''

    try {
      hotRankingItems.value = await getHomeHotRanking(topK)
    } catch (error) {
      console.error('加载首页热门榜失败:', error)
      hotRankingItems.value = []
      errorMessage.value = '热门榜加载失败'
    } finally {
      isLoading.value = false
    }
  }

  function formatRatingSummary(item: HomeHotRankingItem): string {
    return `${item.ratingAvg.toFixed(1)}分 · ${item.ratingCount}人评分`
  }

  onMounted(() => {
    void loadHotRanking()
  })

  return {
    hotRankingItems,
    isLoading,
    errorMessage,
    loadHotRanking,
    formatRatingSummary,
  }
}
