<script setup lang="ts">
import { computed } from 'vue'

import type { HomeRecommendationPreviewItem } from './home.types'

const props = defineProps<{
  items: HomeRecommendationPreviewItem[]
  loading: boolean
  errorMessage: string
}>()

const emit = defineEmits<{
  (event: 'retry'): void
  (event: 'view-more'): void
  (event: 'open-detail', spotId: number): void
}>()

const previewItems = computed(() => props.items.slice(0, 4))
</script>

<template>
  <view class="recommendation">
    <view class="recommendation-head">
      <text class="recommendation-title">景区推荐榜</text>
      <view class="recommendation-more" @click="emit('view-more')">
        <text class="recommendation-more-text">更多</text>
      </view>
    </view>

    <view v-if="props.loading && !props.items.length" class="recommendation-state">
      <text class="recommendation-state-title">正在按你的兴趣整理推荐榜</text>
      <text class="recommendation-state-sub">稍等片刻，系统正在匹配更适合你的景区。</text>
    </view>

    <view v-else-if="props.errorMessage" class="recommendation-state">
      <text class="recommendation-state-title">{{ props.errorMessage }}</text>
      <text class="recommendation-state-sub">网络恢复后再试一次，或者稍后回来查看。</text>
      <view class="recommendation-retry" @click="emit('retry')">
        <text class="recommendation-retry-text">重新加载</text>
      </view>
    </view>

    <view v-else-if="!props.items.length" class="recommendation-state">
      <text class="recommendation-state-title">暂时还没有推荐景区</text>
      <text class="recommendation-state-sub">先去个人页补充兴趣标签，推荐榜会更准确。</text>
    </view>

    <view v-else class="recommendation-list">
      <view
        v-for="item in previewItems"
        :key="item.id"
        class="recommendation-row"
        @click="emit('open-detail', item.id)"
      >
        <view class="recommendation-thumb" :class="[`is-${item.accent ?? 'warm'}`]">
          <image class="recommendation-thumb-image" :src="item.imageUrl" mode="aspectFill" />
        </view>
        <view class="recommendation-copy">
          <view class="recommendation-row-head">
            <text class="recommendation-name">{{ item.name }}</text>
            <text v-if="item.badgeText" class="recommendation-badge">{{ item.badgeText }}</text>
          </view>
          <text v-if="item.description" class="recommendation-description">{{ item.description }}</text>
          <view class="recommendation-meta">
            <view class="recommendation-tags">
              <text
                v-for="tag in item.tags"
                :key="tag.label"
                class="recommendation-tag"
                :class="[tag.matched ? 'is-matched' : 'is-default']"
              >
                {{ tag.label }}
              </text>
            </view>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.recommendation {
  width: 100%;
  height: 100%;
  min-height: 0;
  padding: 18rpx;
  border-radius: 28rpx;
  background: var(--app-surface-elevated);
  box-shadow: 0 10rpx 26rpx var(--app-shadow-color);
  border: 1rpx solid var(--app-border);
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

.recommendation-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10rpx;
}

.recommendation-title {
  font-size: 34rpx;
  line-height: 1.25;
  color: var(--home-reco-title);
  font-weight: var(--home-section-weight);
}

.recommendation-more {
  min-height: 48rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.recommendation-more-text {
  font-size: 22rpx;
  line-height: 1;
  color: var(--home-reco-more-text);
}

.recommendation-list {
  margin-top: 8rpx;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
  flex: 1;
  min-height: 0;
}

.recommendation-state {
  margin-top: 16rpx;
  padding: 24rpx 22rpx;
  border-radius: 28rpx;
  background: var(--app-surface-overlay);
}

.recommendation-state-title,
.recommendation-state-sub {
  display: block;
}

.recommendation-state-title {
  font-size: 28rpx;
  line-height: 1.35;
  color: var(--home-reco-state-title);
  font-weight: var(--home-item-weight);
}

.recommendation-state-sub {
  margin-top: 8rpx;
  font-size: 24rpx;
  line-height: 1.5;
  color: var(--home-reco-state-sub);
}

.recommendation-retry {
  margin-top: 16rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 54rpx;
  padding: 0 22rpx;
  border-radius: 999rpx;
  background: var(--app-primary);
}

.recommendation-retry-text {
  font-size: 24rpx;
  font-weight: 700;
  color: #f4f9ff;
  line-height: 1;
}

.recommendation-row {
  flex: 1 1 0;
  display: grid;
  grid-template-columns: 86rpx minmax(0, 1fr);
  gap: 12rpx;
  align-items: center;
  padding: 8rpx 10rpx;
  border-radius: 18rpx;
  background: var(--app-surface-soft);
  min-height: 0;
  box-sizing: border-box;
  cursor: pointer;
}

.recommendation-thumb {
  width: 86rpx;
  height: 86rpx;
  border-radius: 18rpx;
  overflow: hidden;
  box-shadow: none;
}

.recommendation-thumb.is-warm {
  background: linear-gradient(135deg, #ffd6a4 0%, #ffb26d 100%);
}

.recommendation-thumb.is-cool {
  background: linear-gradient(135deg, #bee0ff 0%, #7eb3f3 100%);
}

.recommendation-thumb-image {
  width: 100%;
  height: 100%;
  display: block;
}

.recommendation-copy {
  min-width: 0;
}

.recommendation-row-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10rpx;
}

.recommendation-name {
  display: block;
  font-size: 29rpx;
  line-height: 1.28;
  color: var(--home-reco-name);
  font-weight: var(--home-item-weight);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.recommendation-badge {
  flex-shrink: 0;
  padding: 5rpx 12rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  color: var(--home-reco-badge-text);
  font-size: 20rpx;
  line-height: 1.2;
  font-weight: var(--home-chip-weight);
}

.recommendation-meta {
  margin-top: 8rpx;
}

.recommendation-tags {
  display: flex;
  flex-wrap: nowrap;
  gap: 6rpx;
  overflow: hidden;
}

.recommendation-description {
  display: block;
  margin-top: 6rpx;
  font-size: 23rpx;
  line-height: 1.38;
  color: var(--home-reco-desc);
  white-space: normal;
  display: -webkit-box;
  overflow: hidden;
  text-overflow: ellipsis;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
}

.recommendation-tag {
  flex-shrink: 0;
  padding: 5rpx 10rpx;
  border-radius: 999rpx;
  font-size: 20rpx;
  line-height: 1.2;
  font-weight: 600;
}

.recommendation-tag.is-default {
  color: var(--app-warning);
  background: var(--app-warning-soft);
  border: 1rpx solid #ffd4a8;
}

.recommendation-tag.is-matched {
  color: var(--app-primary);
  background: var(--app-primary-soft);
  border: 1rpx solid rgba(15, 103, 215, 0.26);
  box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.18);
}
</style>
