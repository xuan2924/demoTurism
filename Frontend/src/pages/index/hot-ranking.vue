<script setup lang="ts">
import { computed, shallowRef } from 'vue'

import HotRankingCard from '../../components/hot-ranking/HotRankingCard.vue'
import { useHomeHotRanking } from '../../composables/useHomeHotRanking'

const keyword = shallowRef('')
const {
  hotRankingItems,
  isLoading,
  errorMessage,
  loadHotRanking,
} = useHomeHotRanking(500)

const normalizedKeyword = computed(() => keyword.value.trim().toLowerCase())

const filteredItems = computed(() => {
  if (!normalizedKeyword.value) {
    return hotRankingItems.value
  }

  return hotRankingItems.value.filter((item) => {
    const haystack = `${item.name} ${item.description}`.toLowerCase()
    return haystack.includes(normalizedKeyword.value)
  })
})

const resultSummary = computed(() => {
  if (normalizedKeyword.value) {
    return `找到 ${filteredItems.value.length} 个匹配景点`
  }

  return `共收录 ${hotRankingItems.value.length} 个热门景点`
})

function goBack() {
  uni.navigateBack()
}

function clearKeyword() {
  keyword.value = ''
}

function retryLoad() {
  void loadHotRanking()
}

function openSpotDetail(spotId: number) {
  uni.navigateTo({ url: `/pages/spot/detail?spotId=${spotId}` })
}
</script>

<template>
  <view class="page">
    <view class="hero">
      <view class="hero-top">
        <view class="back-btn" @click="goBack">
          <text class="back-arrow">‹</text>
        </view>
        <view class="hero-copy">
          <text class="eyebrow">CITY HEAT INDEX</text>
          <text class="title">景点热门榜</text>
          <text class="subtitle">搜索你想看的景点，也可以直接浏览完整榜单。</text>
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
          placeholder="搜索景点名称或简介"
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
      <view v-if="isLoading && !hotRankingItems.length" class="state-card">
        <text class="state-title">榜单加载中</text>
        <text class="state-sub">正在整理城市里最受欢迎的景点。</text>
      </view>

      <view v-else-if="errorMessage" class="state-card">
        <text class="state-title">{{ errorMessage }}</text>
        <text class="state-sub">请重试，或者稍后再回来查看。</text>
        <view class="retry-btn" @click="retryLoad">
          <text class="retry-text">重新加载</text>
        </view>
      </view>

      <view v-else-if="!filteredItems.length" class="state-card">
        <text class="state-title">没有匹配结果</text>
        <text class="state-sub">换个关键词试试，比如景点名、学校名或简介中的词。</text>
      </view>

      <view v-else class="list-stack">
        <view
          v-for="(item, index) in filteredItems"
          :key="item.id"
          class="list-card-shell"
          @click="openSpotDetail(item.id)"
        >
          <HotRankingCard
            :item="item"
            :rank="index + 1"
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

.retry-btn {
  margin-top: 22rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 18rpx 26rpx;
  border-radius: 999rpx;
  background: var(--app-primary);
}

.retry-text {
  font-size: 24rpx;
  font-weight: 700;
  color: #fff;
  line-height: 1;
}
</style>

