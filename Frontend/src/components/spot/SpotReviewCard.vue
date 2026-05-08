<script setup lang="ts">
import { computed } from 'vue'

import type { SpotReviewItem } from '../../utils/spot-api'

const props = defineProps<{
  review: SpotReviewItem
}>()

const emit = defineEmits<{
  (event: 'open-note', noteId: number): void
}>()

const authorInitial = computed(() => {
  const source = props.review.author.nickname?.trim() || '游'
  return source.slice(0, 1).toUpperCase()
})

const scoreLabel = computed(() => `${props.review.score.toFixed(1)} 分`)

const avatarHue = computed(() => {
  const source = props.review.author.nickname || 'spot-review'
  const seed = source
    .split('')
    .reduce((sum, char) => sum + char.charCodeAt(0), 0) % 360
  return 205 + (seed % 24)
})

function previewImage(image: string) {
  uni.previewImage({
    urls: props.review.images,
    current: image,
  })
}
</script>

<template>
  <view class="review-card">
    <view class="review-head">
      <view class="review-author">
        <view
          class="review-avatar"
          :style="{ background: `linear-gradient(135deg, hsl(${avatarHue} 50% 78%), hsl(${(avatarHue + 28) % 360} 42% 58%))` }"
        >
          <text class="review-avatar-text">{{ authorInitial }}</text>
        </view>
        <view class="review-author-copy">
          <text class="review-author-name">{{ review.author.nickname }}</text>
          <text class="review-author-meta">公开评论 · 第 {{ review.displayOrder }} 段</text>
        </view>
      </view>

      <view class="review-score-pill">
        <text class="review-score-text">{{ scoreLabel }}</text>
      </view>
    </view>

    <text class="review-content">{{ review.content }}</text>

    <view v-if="review.images.length" class="review-gallery">
      <view
        v-for="(image, index) in review.images.slice(0, 3)"
        :key="`${review.id}-${index}`"
        class="review-photo"
        @click.stop="previewImage(image)"
      >
        <image class="review-photo-image" :src="image" mode="aspectFill" />
      </view>
    </view>

    <view class="review-foot">
      <view class="review-note-copy">
        <text class="review-note-eyebrow">来自游记</text>
        <text class="review-note-title">《{{ review.travelNoteTitle }}》</text>
      </view>

      <view class="review-open-btn" @click="emit('open-note', review.travelNoteId)">
        <text class="review-open-btn-text">整篇</text>
      </view>
    </view>
  </view>
</template>

<style scoped>
.review-card {
  padding: 24rpx;
  border-radius: 28rpx;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 16rpx 30rpx rgba(74, 109, 170, 0.08);
  border: 1rpx solid var(--spot-border);
}

.review-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18rpx;
}

.review-author {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.review-avatar {
  width: 72rpx;
  height: 72rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: inset 0 2rpx 4rpx rgba(255, 255, 255, 0.24);
}

.review-avatar-text {
  font-size: 28rpx;
  font-weight: 700;
  color: #f4f9ff;
}

.review-author-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}

.review-author-name {
  font-size: 28rpx;
  font-weight: 700;
  color: var(--spot-ink-strong);
}

.review-author-meta {
  font-size: 21rpx;
  line-height: 1.3;
  color: var(--spot-muted);
}

.review-score-pill {
  flex-shrink: 0;
  min-height: 50rpx;
  padding: 0 14rpx;
  border-radius: 999rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: rgba(22, 114, 255, 0.12);
}

.review-score-text {
  font-size: 21rpx;
  line-height: 1;
  font-weight: 700;
  color: #1672ff;
}

.review-content {
  display: block;
  margin-top: 18rpx;
  font-size: 27rpx;
  line-height: 1.82;
  color: #445a79;
  white-space: pre-wrap;
}

.review-gallery {
  margin-top: 18rpx;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12rpx;
}

.review-photo {
  overflow: hidden;
  min-height: 170rpx;
  border-radius: 20rpx;
  background: #d7e6fb;
}

.review-photo-image {
  width: 100%;
  height: 100%;
}

.review-foot {
  margin-top: 20rpx;
  padding-top: 18rpx;
  border-top: 1rpx dashed rgba(102, 137, 196, 0.28);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.review-note-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
}

.review-note-eyebrow {
  font-size: 18rpx;
  letter-spacing: 2rpx;
  color: #7d96bd;
}

.review-note-title {
  font-size: 24rpx;
  line-height: 1.4;
  color: #335888;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.review-open-btn {
  flex-shrink: 0;
  min-width: 90rpx;
  min-height: 50rpx;
  padding: 0 16rpx;
  border-radius: 999rpx;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  background: rgba(15, 103, 215, 0.1);
}

.review-open-btn-text {
  font-size: 22rpx;
  line-height: 1;
  font-weight: 700;
  color: #1f68d6;
}
</style>
