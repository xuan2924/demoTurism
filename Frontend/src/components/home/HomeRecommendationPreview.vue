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
}>()

const previewItems = computed(() => props.items.slice(0, 3))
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
  padding: 18rpx;
  border-radius: 28rpx;
  background: rgba(251, 253, 255, 0.98);
  box-shadow: 0 8rpx 20rpx rgba(115, 146, 190, 0.08);
  border: 1rpx solid rgba(210, 222, 242, 0.9);
}

.recommendation-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10rpx;
}

.recommendation-title {
  font-size: 30rpx;
  color: #2f4f7f;
  font-weight: 700;
}

.recommendation-more {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: #eef4fd;
  flex-shrink: 0;
}

.recommendation-more-text {
  font-size: 18rpx;
  line-height: 1;
  color: #6d84a9;
}

.recommendation-list {
  margin-top: 10rpx;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
}

.recommendation-state {
  margin-top: 12rpx;
  padding: 20rpx 18rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.82);
}

.recommendation-state-title,
.recommendation-state-sub {
  display: block;
}

.recommendation-state-title {
  font-size: 22rpx;
  color: #244a89;
  font-weight: 700;
}

.recommendation-state-sub {
  margin-top: 8rpx;
  font-size: 18rpx;
  line-height: 1.5;
  color: #657da5;
}

.recommendation-retry {
  margin-top: 14rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  background: #1f68d6;
}

.recommendation-retry-text {
  font-size: 16rpx;
  font-weight: 700;
  color: #f4f9ff;
  line-height: 1;
}

.recommendation-row {
  display: grid;
  grid-template-columns: 74rpx minmax(0, 1fr);
  gap: 10rpx;
  align-items: center;
  padding: 10rpx 12rpx;
  border-radius: 16rpx;
  background: #f7faff;
}

.recommendation-thumb {
  width: 74rpx;
  height: 74rpx;
  border-radius: 16rpx;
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
  font-size: 24rpx;
  line-height: 1.25;
  color: #2f4f7f;
  font-weight: 700;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.recommendation-badge {
  flex-shrink: 0;
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  background: #edf4fd;
  color: #6d84a9;
  font-size: 16rpx;
  line-height: 1.2;
  font-weight: 700;
}

.recommendation-meta {
  margin-top: 6rpx;
}

.recommendation-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6rpx;
}

.recommendation-description {
  display: block;
  margin-top: 4rpx;
  font-size: 18rpx;
  line-height: 1.35;
  color: #7387a6;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.recommendation-tag {
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  font-size: 16rpx;
  line-height: 1.2;
  font-weight: 600;
}

.recommendation-tag.is-default {
  color: #9b5a14;
  background: #fff3e4;
  border: 1rpx solid #ffd4a8;
}

.recommendation-tag.is-matched {
  color: #0f67d7;
  background: rgba(15, 103, 215, 0.12);
  border: 1rpx solid rgba(15, 103, 215, 0.26);
  box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.18);
}
</style>
