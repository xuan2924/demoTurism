<script setup lang="ts">
import { computed } from 'vue'

import type { SpotDetail } from '../../utils/spot-api'

const props = defineProps<{
  spot: SpotDetail
  matchedTags?: string[]
}>()

const ratingLabel = computed(() => `${props.spot.ratingAvg.toFixed(1)} 分`)
const reviewCountLabel = computed(() => `${props.spot.ratingCount} 条评论`)
const matchedTagSet = computed(() => new Set(props.matchedTags ?? []))

function previewCover() {
  if (!props.spot.imageUrl) {
    return
  }
  uni.previewImage({
    urls: [props.spot.imageUrl],
    current: props.spot.imageUrl,
  })
}
</script>

<template>
  <view class="summary-card">
    <view class="summary-media" @click="previewCover">
      <image class="summary-image" :src="spot.imageUrl" mode="aspectFill" />
      <view class="summary-image-mask"></view>
    </view>

    <view class="summary-copy">
      <text class="summary-title">{{ spot.name }}</text>
      <text class="summary-description">{{ spot.description }}</text>

      <view v-if="spot.tags.length" class="summary-tags">
        <text
          v-for="tag in spot.tags"
          :key="tag"
          class="summary-tag"
          :class="{ 'summary-tag-matched': matchedTagSet.has(tag) }"
        >
          {{ tag }}
        </text>
      </view>

      <view class="summary-meta">
        <view class="summary-pill summary-pill-score">
          <text class="summary-pill-mark">★</text>
          <text class="summary-pill-text">{{ ratingLabel }}</text>
        </view>
        <view class="summary-pill summary-pill-count">
          <text class="summary-pill-text">{{ reviewCountLabel }}</text>
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.summary-card {
  display: grid;
  grid-template-columns: 180rpx minmax(0, 1fr);
  gap: 20rpx;
  padding: 22rpx;
  border-radius: 30rpx;
  background:
    linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(246, 250, 255, 0.96)),
    linear-gradient(135deg, rgba(76, 147, 255, 0.08), rgba(255, 255, 255, 0));
  box-shadow: 0 20rpx 38rpx rgba(68, 104, 165, 0.08);
  border: 1rpx solid var(--spot-border);
}

.summary-media {
  position: relative;
  height: 180rpx;
  overflow: hidden;
  border-radius: 24rpx;
  background: linear-gradient(135deg, #d2e7ff 0%, #97c2ff 100%);
}

.summary-image,
.summary-image-mask {
  position: absolute;
  inset: 0;
}

.summary-image {
  width: 100%;
  height: 100%;
}

.summary-image-mask {
  background: linear-gradient(180deg, rgba(18, 44, 82, 0.08) 0%, rgba(18, 44, 82, 0.52) 100%);
}

.summary-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.summary-title {
  font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans SC", sans-serif;
  font-size: 42rpx;
  line-height: 1.18;
  font-weight: 600;
  color: var(--spot-ink-strong);
}

.summary-description {
  margin-top: 12rpx;
  font-size: 25rpx;
  line-height: 1.6;
  color: var(--spot-muted-strong);
}

.summary-tags {
  margin-top: 16rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
}

.summary-tag {
  padding: 8rpx 14rpx;
  border-radius: 999rpx;
  background: rgba(29, 118, 255, 0.1);
  border: 1rpx solid rgba(29, 118, 255, 0.22);
  color: #1f68d6;
  font-size: 20rpx;
  line-height: 1.2;
  font-weight: 600;
}

.summary-tag-matched {
  background: linear-gradient(135deg, rgba(255, 218, 92, 0.28), rgba(255, 239, 168, 0.52));
  border-color: rgba(236, 189, 40, 0.52);
  color: #8f6200;
  box-shadow: inset 0 0 0 1rpx rgba(255, 244, 196, 0.6);
}

.summary-meta {
  margin-top: 18rpx;
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
}

.summary-pill {
  min-height: 54rpx;
  padding: 0 16rpx;
  border-radius: 999rpx;
  display: inline-flex;
  align-items: center;
  gap: 8rpx;
}

.summary-pill-score {
  background: linear-gradient(135deg, #1672ff 0%, #0d63ec 100%);
  box-shadow: 0 10rpx 18rpx rgba(22, 114, 255, 0.18);
}

.summary-pill-count {
  background: rgba(15, 103, 215, 0.1);
}

.summary-pill-mark,
.summary-pill-text {
  font-size: 22rpx;
  line-height: 1;
  font-weight: 700;
}

.summary-pill-score .summary-pill-mark,
.summary-pill-score .summary-pill-text {
  color: #f3f8ff;
}

.summary-pill-count .summary-pill-text {
  color: #2f64a8;
}
</style>
