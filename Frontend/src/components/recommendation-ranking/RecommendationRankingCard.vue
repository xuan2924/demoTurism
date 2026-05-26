<script setup lang="ts">
import type { RecommendationRankingItem } from './recommendation-ranking.types'

const props = defineProps<{
  item: RecommendationRankingItem
}>()
</script>

<template>
  <view class="card">
    <view class="rank-chip">
      <text class="rank-number">#{{ item.rank }}</text>
    </view>
    <view class="cover" :class="[`is-${item.accent ?? 'warm'}`]">
      <image class="cover-image" :src="item.imageUrl" mode="aspectFill" />
    </view>
    <view class="content">
      <view class="title-row">
        <text class="title">{{ item.name }}</text>
        <view v-if="item.badgeText" class="score-pill">
          <text class="score-text">{{ item.badgeText }}</text>
        </view>
      </view>
      <view class="tag-row">
        <text
          v-for="tag in item.tags"
          :key="tag.label"
          class="tag-chip"
          :class="[tag.matched ? 'is-matched' : 'is-default']"
        >
          {{ tag.label }}
        </text>
      </view>
      <text class="description">{{ item.description }}</text>
    </view>
  </view>
</template>

<style scoped>
.card {
  position: relative;
  display: grid;
  grid-template-columns: 156rpx minmax(0, 1fr);
  gap: 20rpx;
  padding: 26rpx;
  border-radius: 34rpx;
  background:
    linear-gradient(180deg, var(--app-surface-elevated), var(--app-surface-soft)),
    linear-gradient(135deg, rgba(145, 208, 255, 0.2), rgba(255, 255, 255, 0));
  box-shadow: 0 22rpx 50rpx var(--app-shadow-color);
  overflow: hidden;
}

.card::after {
  content: '';
  position: absolute;
  inset: auto -30rpx -60rpx auto;
  width: 180rpx;
  height: 180rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(158, 220, 255, 0.3), rgba(158, 220, 255, 0));
}

.rank-chip {
  position: absolute;
  top: 18rpx;
  left: 18rpx;
  z-index: 1;
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  background: #0d6efd;
  box-shadow: 0 10rpx 24rpx rgba(13, 110, 253, 0.26);
}

.rank-number {
  font-size: 22rpx;
  font-weight: 700;
  color: #fff;
  line-height: 1;
}

.cover {
  width: 156rpx;
  height: 156rpx;
  border-radius: 26rpx;
  overflow: hidden;
}

.cover.is-warm {
  background: linear-gradient(135deg, #ffd6a4, #ffb26d);
}

.cover.is-cool {
  background: linear-gradient(135deg, #cae8ff, #90c7ff);
}

.cover-image {
  width: 100%;
  height: 100%;
  display: block;
}

.content {
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.title-row {
  display: flex;
  align-items: flex-start;
  gap: 12rpx;
}

.title {
  flex: 1;
  min-width: 0;
  font-size: 36rpx;
  line-height: 1.2;
  font-weight: 700;
  color: var(--app-text);
}

.score-pill {
  flex-shrink: 0;
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
}

.score-text {
  font-size: 22rpx;
  font-weight: 700;
  color: var(--app-text-muted);
  line-height: 1.2;
}

.tag-row {
  margin-top: 12rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
}

.tag-chip {
  padding: 6rpx 12rpx;
  border-radius: 999rpx;
  font-size: 18rpx;
  line-height: 1.2;
  font-weight: 600;
}

.tag-chip.is-default {
  color: var(--app-warning);
  background: var(--app-warning-soft);
  border: 1rpx solid #ffd4a8;
}

.tag-chip.is-matched {
  color: var(--app-primary);
  background: var(--app-primary-soft);
  border: 1rpx solid rgba(15, 103, 215, 0.26);
  box-shadow: inset 0 0 0 1rpx rgba(255, 255, 255, 0.18);
}

.description {
  margin-top: 14rpx;
  font-size: 26rpx;
  line-height: 1.45;
  color: var(--app-text-muted);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
