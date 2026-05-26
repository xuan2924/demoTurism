<script setup lang="ts">
import { computed } from 'vue'

import { getSpotImageUrl, type HomeHotRankingItem } from '../../utils/spot-api'

const props = defineProps<{
  item: HomeHotRankingItem
  rank: number
}>()

const imageUrl = computed(() => getSpotImageUrl(props.item.id))
const scoreText = computed(() => `${props.item.ratingAvg.toFixed(1)} 分`)
const countText = computed(() => `${props.item.ratingCount} 条评分`)
</script>

<template>
  <view class="card">
    <view class="rank-chip">
      <text class="rank-number">#{{ rank }}</text>
    </view>
    <image class="cover" :src="imageUrl" mode="aspectFill" />
    <view class="content">
      <view class="title-row">
        <text class="title">{{ item.name }}</text>
        <view class="score-pill">
          <text class="score-text">{{ scoreText }}</text>
        </view>
      </view>
      <text class="meta">{{ countText }}</text>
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
  background: linear-gradient(135deg, #cae8ff, #90c7ff);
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
  padding: 10rpx 16rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
}

.score-text {
  font-size: 22rpx;
  font-weight: 700;
  color: var(--app-primary);
  line-height: 1;
}

.meta {
  margin-top: 12rpx;
  font-size: 24rpx;
  color: var(--app-text-muted);
  line-height: 1.2;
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
