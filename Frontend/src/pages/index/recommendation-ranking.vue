<script setup lang="ts">
import { computed, shallowRef } from 'vue'
import { onShow } from '@dcloudio/uni-app'

import RecommendationRankingCard from '../../components/recommendation-ranking/RecommendationRankingCard.vue'
import type { RecommendationRankingItem } from '../../components/recommendation-ranking/recommendation-ranking.types'
import type { RecommendationTagChip } from '../../components/home/home.types'
import { useHomeRecommendationRanking } from '../../composables/useHomeRecommendationRanking'
import { getCurrentUserFromStorage } from '../../utils/auth-api'
import { getCurrentPageUrl, openLoginPage } from '../../utils/auth-navigation'
import { getSpotImageUrl } from '../../utils/spot-api'

const keyword = shallowRef('')
const currentUser = shallowRef(getCurrentUserFromStorage())
const {
  recommendationRankingItems,
  isLoading,
  errorMessage,
  isUnauthorized,
  loadRecommendationRanking,
  resetRecommendationRanking,
} = useHomeRecommendationRanking(500, {
  autoLoad: false,
  onUnauthorized: () => {
    currentUser.value = getCurrentUserFromStorage()
  },
})

const normalizedKeyword = computed(() => keyword.value.trim().toLowerCase())
const currentUserTags = computed(() => new Set(currentUser.value?.tag ?? []))
const rankingItems = computed<RecommendationRankingItem[]>(() =>
  recommendationRankingItems.value.map((item, index) => ({
    id: item.id,
    rank: index + 1,
    name: item.name,
    description: item.description,
    tags: item.tags.map<RecommendationTagChip>((tag) => ({
      label: tag,
      matched: currentUserTags.value.has(tag),
    })),
    initial: item.initial,
    imageUrl: getSpotImageUrl(item.id),
    badgeText: item.matchingTagCount > 0 ? `${item.matchingTagCount}项` : '热推',
    accent: index % 2 === 0 ? 'warm' : 'cool',
  })),
)

const filteredItems = computed(() => {
  if (!normalizedKeyword.value) {
    return rankingItems.value
  }

  return rankingItems.value.filter((item) => {
    const haystack = `${item.name} ${item.description} ${item.tags.map((tag) => tag.label).join(' ')}`.toLowerCase()
    return haystack.includes(normalizedKeyword.value)
  })
})

const needsLogin = computed(() => !currentUser.value || isUnauthorized.value)

const resultSummary = computed(() => {
  if (normalizedKeyword.value) {
    return `找到 ${filteredItems.value.length} 个匹配景区`
  }

  return `共收录 ${rankingItems.value.length} 个推荐景区`
})

function goBack() {
  uni.navigateBack()
}

function clearKeyword() {
  keyword.value = ''
}

async function refreshRecommendationRanking() {
  currentUser.value = getCurrentUserFromStorage()
  if (!currentUser.value) {
    resetRecommendationRanking()
    return
  }

  await loadRecommendationRanking()
  currentUser.value = getCurrentUserFromStorage()
}

function retryLoad() {
  void refreshRecommendationRanking()
}

function goLogin() {
  openLoginPage({
    redirectUrl: getCurrentPageUrl(),
    mode: 'reLaunch',
  })
}

function openSpotDetail(spotId: number) {
  uni.navigateTo({ url: `/pages/spot/detail?spotId=${spotId}` })
}

onShow(() => {
  void refreshRecommendationRanking()
})
</script>

<template>
  <view class="page">
    <view class="hero">
      <view class="hero-top">
        <view class="back-btn" @click="goBack">
          <text class="back-arrow">‹</text>
        </view>
        <view class="hero-copy">
          <text class="eyebrow">SCENIC PICKS</text>
          <text class="title">景区推荐榜</text>
          <text class="subtitle">搜索你想看的景区，也可以直接浏览完整推荐榜。</text>
        </view>
      </view>

      <view class="search-shell">
        <view class="search-icon">
          <view class="search-circle"></view>
          <view class="search-handle"></view>
        </view>
        <input
          v-model="keyword"
          class="search-input"
          placeholder="搜索景区名称、简介或 tag"
          placeholder-class="search-placeholder"
          confirm-type="search"
        />
        <view v-if="keyword" class="clear-btn" @click="clearKeyword">
          <text class="clear-text">清空</text>
        </view>
      </view>

      <view class="summary-row">
        <text class="summary-text">{{ resultSummary }}</text>
      </view>
    </view>

    <scroll-view show-scrollbar="false" scroll-y class="list-scroll">
      <view v-if="needsLogin" class="state-card">
        <text class="state-title">登录后查看专属推荐榜</text>
        <text class="state-sub">推荐榜会按你的兴趣标签和景区热度动态排序。</text>
        <view class="state-action" @click="goLogin">
          <text class="state-action-text">去登录</text>
        </view>
      </view>

      <view v-else-if="isLoading && !rankingItems.length" class="state-card">
        <text class="state-title">推荐榜加载中</text>
        <text class="state-sub">正在根据你的兴趣标签整理更适合你的景区。</text>
      </view>

      <view v-else-if="errorMessage" class="state-card">
        <text class="state-title">{{ errorMessage }}</text>
        <text class="state-sub">请重试，或者稍后再回来查看。</text>
        <view class="state-action" @click="retryLoad">
          <text class="state-action-text">重新加载</text>
        </view>
      </view>

      <view v-else-if="!filteredItems.length" class="state-card">
        <text class="state-title">没有匹配结果</text>
        <text class="state-sub">换个关键词试试，比如景区名、简介里的词或者推荐 tag。</text>
      </view>

      <view v-else class="list-stack">
        <view
          v-for="item in filteredItems"
          :key="item.id"
          class="list-card-shell"
          @click="openSpotDetail(item.id)"
        >
          <RecommendationRankingCard
            :item="item"
          />
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<style scoped>
:global(html),
:global(body),
:global(#app) {
  height: 100%;
}

:global(body) {
  margin: 0;
}

.page {
  height: 100vh;
  background:
    radial-gradient(circle at top right, rgba(147, 210, 255, 0.9), rgba(147, 210, 255, 0) 28%),
    linear-gradient(180deg, var(--app-page-grad-top) 0%, var(--app-page-grad-bottom) 100%);
  padding: calc(var(--status-bar-height) + 28rpx) 28rpx 36rpx;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.hero {
  position: relative;
  padding: 28rpx 28rpx 32rpx;
  border-radius: 42rpx;
  background:
    linear-gradient(145deg, var(--app-surface-overlay), rgba(255, 255, 255, 0.08)),
    linear-gradient(135deg, rgba(7, 73, 160, 0.12), rgba(255, 255, 255, 0));
  box-shadow: 0 26rpx 60rpx var(--app-shadow-color);
  overflow: hidden;
}

.hero::after {
  content: '';
  position: absolute;
  right: -60rpx;
  top: -80rpx;
  width: 240rpx;
  height: 240rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(17, 110, 221, 0.18), rgba(17, 110, 221, 0));
}

.hero-top {
  display: flex;
  gap: 22rpx;
  align-items: flex-start;
}

.back-btn {
  width: 76rpx;
  height: 76rpx;
  border-radius: 24rpx;
  background: var(--app-surface-overlay);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: inset 0 0 0 2rpx var(--app-border);
  flex-shrink: 0;
}

.back-arrow {
  font-size: 52rpx;
  line-height: 1;
  color: var(--app-text);
  transform: translateY(-4rpx);
}

.hero-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.eyebrow {
  font-size: 20rpx;
  font-weight: 700;
  letter-spacing: 3rpx;
  color: var(--app-primary);
}

.title {
  margin-top: 10rpx;
  font-size: 60rpx;
  line-height: 1.04;
  font-weight: 700;
  color: var(--app-text);
}

.subtitle {
  margin-top: 16rpx;
  font-size: 26rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.search-shell {
  margin-top: 28rpx;
  display: flex;
  align-items: center;
  gap: 18rpx;
  min-height: 92rpx;
  padding: 0 24rpx;
  border-radius: 999rpx;
  background: var(--app-surface);
  box-shadow: inset 0 0 0 2rpx var(--app-border);
}

.search-icon {
  position: relative;
  width: 42rpx;
  height: 42rpx;
  flex-shrink: 0;
}

.search-circle {
  position: absolute;
  left: 0;
  top: 0;
  width: 30rpx;
  height: 30rpx;
  border: 4rpx solid var(--app-text-soft);
  border-radius: 50%;
  box-sizing: border-box;
}

.search-handle {
  position: absolute;
  right: 2rpx;
  bottom: 2rpx;
  width: 6rpx;
  height: 18rpx;
  border-radius: 999rpx;
  background: var(--app-text-soft);
  transform: rotate(-45deg);
}

.search-input {
  flex: 1;
  min-width: 0;
  height: 92rpx;
  font-size: 30rpx;
  color: var(--app-text);
}

.search-placeholder {
  color: var(--app-text-soft);
}

.clear-btn {
  padding: 10rpx 20rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  flex-shrink: 0;
}

.clear-text {
  font-size: 24rpx;
  color: var(--app-primary);
  line-height: 1;
}

.summary-row {
  margin-top: 20rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-text {
  font-size: 24rpx;
  color: var(--app-text-muted);
}

.list-scroll {
  flex: 1;
  min-height: 0;
  margin-top: 24rpx;
}

.list-stack {
  display: flex;
  flex-direction: column;
  gap: 20rpx;
  padding-bottom: 72rpx;
}

.list-card-shell {
  cursor: pointer;
}

.state-card {
  padding: 40rpx 34rpx;
  border-radius: 34rpx;
  background: var(--app-surface-overlay);
  box-shadow: 0 20rpx 48rpx var(--app-shadow-color);
}

.state-title {
  display: block;
  font-size: 36rpx;
  font-weight: 700;
  color: var(--app-text);
}

.state-sub {
  display: block;
  margin-top: 12rpx;
  font-size: 26rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.state-action {
  margin-top: 22rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 18rpx 26rpx;
  border-radius: 999rpx;
  background: var(--app-primary);
}

.state-action-text {
  font-size: 24rpx;
  font-weight: 700;
  color: #fff;
  line-height: 1;
}
</style>

