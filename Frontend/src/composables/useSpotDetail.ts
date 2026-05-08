import { ref, shallowRef } from 'vue'

import { requestSpotOsm } from '../utils/osm-api'
import type { OverpassJson } from '../utils/osm-render'
import {
  fetchSpotDetail,
  fetchSpotReviewsPage,
  type SpotDetail,
  type SpotReviewItem,
} from '../utils/spot-api'

const REVIEW_PAGE_SIZE = 10

export function useSpotDetail() {
  const spot = shallowRef<SpotDetail | null>(null)
  const osm = shallowRef<OverpassJson | null>(null)
  const reviews = ref<SpotReviewItem[]>([])
  const isLoading = shallowRef(false)
  const mapLoading = shallowRef(false)
  const reviewLoading = shallowRef(false)
  const errorMessage = shallowRef('')
  const mapErrorMessage = shallowRef('')
  const reviewErrorMessage = shallowRef('')
  const hasMoreReviews = shallowRef(false)
  const currentPage = shallowRef(0)
  const currentSpotId = shallowRef(0)

  async function loadMapBySpotName(spotName: string): Promise<void> {
    mapLoading.value = true
    mapErrorMessage.value = ''
    osm.value = null

    try {
      osm.value = await requestSpotOsm(spotName)
    } catch (error) {
      mapErrorMessage.value = error instanceof Error ? error.message : '景区地图加载失败'
      osm.value = null
    } finally {
      mapLoading.value = false
    }
  }

  async function loadReviews(page: number, append: boolean): Promise<void> {
    if (!currentSpotId.value) {
      return
    }

    reviewLoading.value = true
    reviewErrorMessage.value = ''

    try {
      const reviewPage = await fetchSpotReviewsPage(currentSpotId.value, page, REVIEW_PAGE_SIZE)
      currentPage.value = reviewPage.page
      reviews.value = append ? [...reviews.value, ...reviewPage.items] : reviewPage.items
      hasMoreReviews.value = reviews.value.length < reviewPage.total
    } catch (error) {
      reviewErrorMessage.value = error instanceof Error ? error.message : '景区评论加载失败'
      if (!append) {
        reviews.value = []
        hasMoreReviews.value = false
      }
    } finally {
      reviewLoading.value = false
    }
  }

  async function loadDetail(spotId: number): Promise<void> {
    currentSpotId.value = spotId
    isLoading.value = true
    errorMessage.value = ''
    mapErrorMessage.value = ''
    reviewErrorMessage.value = ''
    spot.value = null
    osm.value = null
    reviews.value = []
    currentPage.value = 0
    hasMoreReviews.value = false

    try {
      const detail = await fetchSpotDetail(spotId)
      spot.value = detail

      await Promise.allSettled([
        loadMapBySpotName(detail.name),
        loadReviews(1, false),
      ])
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : '景区详情加载失败'
      spot.value = null
    } finally {
      isLoading.value = false
    }
  }

  async function loadNextReviews(): Promise<void> {
    if (!spot.value || reviewLoading.value || !hasMoreReviews.value) {
      return
    }
    await loadReviews(currentPage.value + 1, true)
  }

  async function reloadReviews(): Promise<void> {
    if (!spot.value || reviewLoading.value) {
      return
    }
    await loadReviews(1, false)
  }

  async function reload(): Promise<void> {
    if (!currentSpotId.value) {
      return
    }
    await loadDetail(currentSpotId.value)
  }

  return {
    spot,
    osm,
    reviews,
    isLoading,
    mapLoading,
    reviewLoading,
    errorMessage,
    mapErrorMessage,
    reviewErrorMessage,
    hasMoreReviews,
    loadDetail,
    loadNextReviews,
    reloadReviews,
    reload,
  }
}
