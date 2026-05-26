<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import { onLoad, onShow } from '@dcloudio/uni-app'

import SpotReviewFeed from '../../components/spot/SpotReviewFeed.vue'
import SpotStaticMap from '../../components/spot/SpotStaticMap.vue'
import SpotSummaryCard from '../../components/spot/SpotSummaryCard.vue'
import { useSpotDetail } from '../../composables/useSpotDetail'
import { getCurrentUserFromStorage } from '../../utils/auth-api'

const routeSpotId = shallowRef(0)
const routeSpotName = shallowRef('')
const routeErrorMessage = shallowRef('')

const {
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
} = useSpotDetail()

const pageErrorMessage = computed(() => routeErrorMessage.value || errorMessage.value)
const heroTitle = computed(() => spot.value?.name || routeSpotName.value || '景区详情')
const currentUserTags = shallowRef<string[]>([])

function syncCurrentUserTags() {
  currentUserTags.value = getCurrentUserFromStorage()?.tag ?? []
}

function goBack() {
  if (getCurrentPages().length > 1) {
    uni.navigateBack()
    return
  }
  uni.switchTab({ url: '/pages/index/index' })
}

function openTravelNote(noteId: number) {
  uni.navigateTo({ url: `/pages/diary/detail?noteId=${noteId}` })
}

function handleReload() {
  if (!routeSpotId.value) {
    return
  }
  void reload()
}

function handleReloadReviews() {
  void reloadReviews()
}

function handleLoadMoreReviews() {
  void loadNextReviews()
}

onLoad((options) => {
  syncCurrentUserTags()
  const normalizedOptions = (options ?? {}) as Record<string, string | undefined>
  routeSpotName.value = normalizedOptions.name?.trim() || ''

  const nextSpotId = Number(normalizedOptions.spotId)
  if (!Number.isInteger(nextSpotId) || nextSpotId <= 0) {
    routeErrorMessage.value = '景区不存在'
    return
  }

  routeSpotId.value = nextSpotId
  routeErrorMessage.value = ''
  void loadDetail(nextSpotId)
})

onShow(() => {
  syncCurrentUserTags()
})
</script>

<template>
  <view class="page">
    <scroll-view show-scrollbar="false" scroll-y class="page-scroll">
      <view class="hero-block">
        <SpotStaticMap
          :spot-name="heroTitle"
          :osm="osm"
          :loading="mapLoading"
          :error-message="mapErrorMessage"
        />

        <view class="hero-bar">
          <view class="hero-back" @click="goBack">
            <text class="hero-back-text">‹</text>
          </view>
          <view class="hero-chip">
            <text class="hero-chip-text">DETAIL</text>
          </view>
        </view>
      </view>

      <view class="page-body">
        <view v-if="pageErrorMessage && !spot" class="state-card">
          <text class="state-title">{{ pageErrorMessage }}</text>
          <text class="state-subtitle">当前景区详情没有拉起来，可以回到榜单页重进，或直接在这里重试。</text>
          <view class="state-action" @click="handleReload">
            <text class="state-action-text">重新加载</text>
          </view>
        </view>

        <view v-else-if="isLoading && !spot" class="state-card">
          <text class="state-title">景区详情加载中</text>
          <text class="state-subtitle">正在拉取景区摘要、地图区域和公开评论。</text>
        </view>

        <template v-else-if="spot">
          <SpotSummaryCard :spot="spot" :matched-tags="currentUserTags" />

          <SpotReviewFeed
            :items="reviews"
            :loading="reviewLoading"
            :has-more="hasMoreReviews"
            :error-message="reviewErrorMessage"
            @load-more="handleLoadMoreReviews"
            @retry="handleReloadReviews"
            @open-note="openTravelNote"
          />
        </template>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
.page {
  --spot-bg-top: var(--app-page-grad-top);
  --spot-bg-mid: var(--app-page-bg);
  --spot-bg-bottom: var(--app-page-grad-bottom);
  --spot-ink: var(--app-text);
  --spot-ink-strong: var(--app-text);
  --spot-muted: var(--app-text-muted);
  --spot-muted-strong: var(--app-text-muted);
  --spot-border: var(--app-border);
  min-height: 100vh;
  background:
    radial-gradient(circle at top right, rgba(126, 191, 255, 0.34), rgba(126, 191, 255, 0) 28%),
    radial-gradient(circle at 18% 42%, rgba(178, 223, 255, 0.22), rgba(178, 223, 255, 0) 30%),
    linear-gradient(180deg, var(--spot-bg-top) 0%, var(--spot-bg-mid) 48%, var(--spot-bg-bottom) 100%);
}

.page-scroll {
  height: 100vh;
}

.hero-block {
  position: relative;
}

.hero-bar {
  position: absolute;
  left: 24rpx;
  right: 24rpx;
  top: calc(var(--status-bar-height) + 20rpx);
  display: flex;
  align-items: center;
  justify-content: space-between;
  pointer-events: none;
}

.hero-back,
.hero-chip {
  pointer-events: auto;
  min-width: 78rpx;
  height: 54rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: var(--app-surface-overlay);
  border: 1rpx solid var(--spot-border);
  box-shadow: 0 10rpx 20rpx var(--app-shadow-color);
  backdrop-filter: blur(12rpx);
}

.hero-back-text,
.hero-chip-text {
  color: var(--app-primary-strong);
  line-height: 1;
}

.hero-back-text {
  font-size: 46rpx;
  transform: translateY(-2rpx);
}

.hero-chip-text {
  font-size: 20rpx;
  font-weight: 700;
  letter-spacing: 3rpx;
}

.page-body {
  padding: 18rpx 24rpx calc(40rpx + env(safe-area-inset-bottom));
}

.state-card {
  margin-top: 8rpx;
  padding: 28rpx 24rpx;
  border-radius: 26rpx;
  background: var(--app-surface-elevated);
  border: 1rpx solid var(--spot-border);
  box-shadow: 0 18rpx 30rpx var(--app-shadow-color);
}

.state-title {
  display: block;
  font-size: 30rpx;
  line-height: 1.4;
  font-weight: 700;
  color: var(--spot-ink);
}

.state-subtitle {
  display: block;
  margin-top: 12rpx;
  font-size: 24rpx;
  line-height: 1.6;
  color: var(--spot-muted);
}

.state-action {
  margin-top: 18rpx;
  min-height: 56rpx;
  padding: 0 20rpx;
  border-radius: 999rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--app-primary) 0%, var(--app-primary-strong) 100%);
}

.state-action-text {
  font-size: 23rpx;
  line-height: 1;
  font-weight: 700;
  color: #f4f9ff;
}
</style>
