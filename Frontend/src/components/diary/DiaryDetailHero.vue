<script setup lang="ts">
import { computed } from 'vue'

import { createMockCoverGradient } from '../../utils/diary-note'

interface Props {
  title: string
  coverImage: string
  authorName: string
  createdAtLabel: string
  previewMode: boolean
  likeCount: number
  likedByMe: boolean
  likeSubmitting?: boolean
  ratingAvg?: number
  ratingCount?: number
  viewCount?: number
  myRating?: number
  ratingSubmitting?: boolean
}

interface Emits {
  (e: 'back'): void
  (e: 'toggle-like'): void
  (e: 'rate', score: number): void
  (e: 'cancel-rating'): void
}

const props = withDefaults(defineProps<Props>(), {
  ratingAvg: 0,
  ratingCount: 0,
  viewCount: 0,
  myRating: 0,
  ratingSubmitting: false,
})
const emit = defineEmits<Emits>()

const fallbackBackground = computed(() => createMockCoverGradient(props.title))

const ratingStars = computed(() => {
  const stars = []
  for (let i = 1; i <= 5; i++) {
    stars.push({
      value: i,
      active: i <= (props.myRating || 0),
    })
  }
  return stars
})

function handleRateStar(score: number) {
  if (props.previewMode || props.ratingSubmitting) {
    return
  }
  if (!props.myRating || props.myRating !== score) {
    emit('rate', score)
  } else {
    emit('cancel-rating')
  }
}
</script>

<template>
  <view class="hero">
    <view class="hero-media" :style="!coverImage ? { background: fallbackBackground } : undefined">
      <image v-if="coverImage" class="hero-cover" :src="coverImage" mode="aspectFill" />
      <view class="hero-scrim"></view>

      <view class="hero-topbar">
        <view class="hero-back" @click="emit('back')">
          <view class="hero-back-arrow"></view>
        </view>
        <view v-if="previewMode" class="hero-badge">
          <text class="hero-badge-text">预览态</text>
        </view>
      </view>

      <view class="hero-copy">
        <text class="hero-title">{{ title }}</text>
        <view class="hero-stats">
          <view v-if="viewCount > 0" class="hero-stat">
            <text class="hero-stat-value">{{ viewCount }}</text>
            <text class="hero-stat-label">浏览</text>
          </view>
          <view v-if="ratingCount > 0" class="hero-stat">
            <text class="hero-stat-value">{{ ratingAvg.toFixed(1) }}</text>
            <text class="hero-stat-label">评分</text>
          </view>
        </view>
        <view class="hero-meta">
          <view class="hero-meta-copy">
            <text class="hero-meta-text">{{ authorName }}</text>
            <text class="hero-meta-sep">·</text>
            <text class="hero-meta-text">{{ createdAtLabel }}</text>
          </view>
          <view
            v-if="!previewMode"
            class="hero-like"
            :class="{ active: likedByMe, disabled: likeSubmitting }"
            @click.stop="emit('toggle-like')"
          >
            <image
              class="hero-like-icon"
              :src="likedByMe ? '/static/icons/heart-filled.svg' : '/static/icons/heart.svg'"
              mode="aspectFit"
            />
            <text class="hero-like-text">{{ likeCount }}</text>
          </view>
        </view>
        <view v-if="!previewMode" class="hero-rating">
          <text class="hero-rating-label">我的评分</text>
          <view class="hero-rating-stars">
            <view
              v-for="star in ratingStars"
              :key="star.value"
              class="hero-rating-star"
              :class="{ active: star.active, disabled: ratingSubmitting }"
              @click.stop="handleRateStar(star.value)"
            >
              <text class="hero-rating-star-text">{{ star.active ? '★' : '☆' }}</text>
            </view>
          </view>
          <text v-if="myRating > 0" class="hero-rating-hint">再次点击取消评分</text>
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.hero {
  padding: calc(18rpx + env(safe-area-inset-top)) 42rpx 0;
}

.hero-media {
  position: relative;
  height: 560rpx;
  border-radius: 36rpx;
  overflow: hidden;
  background: linear-gradient(135deg, #dce9f5 0%, #b7d0ea 54%, #90b1d8 100%);
  box-shadow: 0 28rpx 70rpx rgba(31, 48, 69, 0.22);
}

.hero-cover {
  display: block;
  width: 100%;
  height: 100%;
}

.hero-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(180deg, rgba(13, 31, 56, 0.04) 0%, rgba(13, 31, 56, 0.14) 32%, rgba(13, 31, 56, 0.68) 100%);
}

.hero-topbar {
  position: absolute;
  top: 22rpx;
  left: 22rpx;
  right: 22rpx;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.hero-back,
.hero-badge {
  min-width: 88rpx;
  height: 58rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  background: rgba(13, 31, 56, 0.14);
  border: 2rpx solid rgba(255, 255, 255, 0.24);
}

.hero-back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid rgba(255, 255, 255, 0.98);
  border-bottom: 4rpx solid rgba(255, 255, 255, 0.98);
  transform: rotate(45deg);
}

.hero-badge-text {
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.98);
}

.hero-copy {
  position: absolute;
  left: 28rpx;
  right: 28rpx;
  bottom: 30rpx;
  z-index: 1;
}

.hero-title {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 52rpx;
  line-height: 1.18;
  color: #f8fbff;
  text-shadow: 0 10rpx 24rpx rgba(5, 12, 24, 0.46);
}

.hero-stats {
  display: flex;
  align-items: center;
  gap: 24rpx;
  margin-top: 12rpx;
}

.hero-stat {
  display: flex;
  align-items: baseline;
  gap: 6rpx;
}

.hero-stat-value {
  font-size: 28rpx;
  font-weight: 600;
  color: rgba(248, 251, 255, 0.98);
  text-shadow: 0 4rpx 14rpx rgba(5, 12, 24, 0.34);
}

.hero-stat-label {
  font-size: 20rpx;
  color: rgba(242, 248, 255, 0.78);
  text-shadow: 0 4rpx 14rpx rgba(5, 12, 24, 0.34);
}

.hero-meta {
  margin-top: 12rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
}

.hero-meta-copy {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10rpx;
}

.hero-meta-text,
.hero-meta-sep {
  font-size: 24rpx;
  color: rgba(242, 248, 255, 0.94);
  text-shadow: 0 4rpx 14rpx rgba(5, 12, 24, 0.34);
}

.hero-like {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8rpx;
}

.hero-like.active {
}

.hero-like.disabled {
  opacity: 0.72;
}

.hero-like-icon {
  width: 24rpx;
  height: 24rpx;
}

.hero-like-text {
  font-size: 22rpx;
  color: rgba(248, 251, 255, 0.98);
  text-shadow: 0 4rpx 14rpx rgba(5, 12, 24, 0.34);
}

.hero-rating {
  margin-top: 16rpx;
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.hero-rating-label {
  font-size: 22rpx;
  color: rgba(242, 248, 255, 0.78);
  text-shadow: 0 4rpx 14rpx rgba(5, 12, 24, 0.34);
}

.hero-rating-stars {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.hero-rating-star {
  padding: 4rpx;
}

.hero-rating-star.disabled {
  opacity: 0.72;
}

.hero-rating-star-text {
  font-size: 36rpx;
  color: rgba(242, 248, 255, 0.48);
  text-shadow: 0 4rpx 14rpx rgba(5, 12, 24, 0.34);
}

.hero-rating-star.active .hero-rating-star-text {
  color: #ffd700;
}

.hero-rating-hint {
  font-size: 18rpx;
  color: rgba(242, 248, 255, 0.58);
  text-shadow: 0 4rpx 14rpx rgba(5, 12, 24, 0.34);
}
</style>
