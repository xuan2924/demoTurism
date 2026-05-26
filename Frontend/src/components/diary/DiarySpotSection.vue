<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  sectionId: string
  displayOrder: number
  spotName: string
  score: number | null
  content: string
  images: string[]
}

const props = defineProps<Props>()

const galleryClassName = computed(() => {
  if (props.images.length <= 1) {
    return 'section-gallery-one'
  }

  if (props.images.length === 2) {
    return 'section-gallery-two'
  }

  return 'section-gallery-three'
})

const scoreLabel = computed(() => {
  if (props.score === null) {
    return '未评分'
  }

  return `${props.score}.0 分`
})

function previewImage(image: string) {
  uni.previewImage({
    urls: props.images,
    current: image,
  })
}
</script>

<template>
  <view :id="sectionId" class="section">
    <text class="section-index">{{ String(displayOrder).padStart(2, '0') }}</text>

    <view class="section-main">
      <view class="section-head">
        <view class="section-title-wrap">
          <text class="section-title">{{ spotName }}</text>
          <view class="section-line"></view>
        </view>
        <view class="section-score-chip" :class="{ 'section-score-chip-empty': score === null }">
          <view class="section-score-star-badge">
            <text class="section-score-star">★</text>
          </view>
          <text class="section-score-text">{{ scoreLabel }}</text>
        </view>
      </view>

      <text class="section-content">{{ content }}</text>

      <view v-if="images.length" class="section-gallery" :class="galleryClassName">
        <view
          v-for="(image, index) in images"
          :key="`${sectionId}-${index}`"
          class="section-photo"
          :class="{
            'section-photo-primary': images.length >= 3 && index === 0,
            'section-photo-secondary': images.length >= 3 && index === 1,
            'section-photo-tertiary': images.length >= 3 && index === 2,
            'section-photo-wide': images.length === 2 && index === 0,
          }"
          @click="previewImage(image)"
        >
          <image class="section-image" :src="image" mode="aspectFill" />
        </view>
      </view>
    </view>
  </view>
</template>

<style scoped>
.section {
  display: grid;
  grid-template-columns: 58rpx minmax(0, 1fr);
  gap: 16rpx;
  padding: 0 18rpx 34rpx;
}

.section-index {
  padding-top: 4rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 30rpx;
  line-height: 1;
  color: var(--app-text-soft);
}

.section-main {
  min-width: 0;
}

.section-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.section-title-wrap {
  min-width: 0;
  flex: 1;
  display: flex;
  align-items: center;
  gap: 16rpx;
}

.section-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 38rpx;
  line-height: 1.2;
  color: var(--app-text);
}

.section-line {
  flex: 1;
  height: 2rpx;
  background: linear-gradient(90deg, rgba(93, 116, 138, 0.2) 0%, rgba(93, 116, 138, 0) 100%);
}

.section-score-chip {
  flex-shrink: 0;
  min-width: 128rpx;
  height: 56rpx;
  padding: 0 14rpx 0 8rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10rpx;
  background: linear-gradient(180deg, rgba(255, 249, 235, 0.98), rgba(249, 236, 196, 0.94));
  border: 2rpx solid rgba(222, 188, 102, 0.18);
  box-shadow: 0 10rpx 22rpx rgba(173, 134, 55, 0.08);
}

.section-score-chip-empty {
  background: rgba(235, 241, 246, 0.94);
  border-color: rgba(157, 176, 197, 0.18);
  box-shadow: none;
}

.section-score-star-badge {
  width: 34rpx;
  height: 34rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(180deg, rgba(255, 212, 97, 0.96), rgba(234, 164, 27, 0.92));
  box-shadow: inset 0 2rpx 4rpx rgba(255, 255, 255, 0.34);
}

.section-score-chip-empty .section-score-star-badge {
  background: rgba(183, 197, 213, 0.86);
}

.section-score-star {
  font-size: 18rpx;
  line-height: 1;
  color: #fffdf7;
}

.section-score-text {
  font-size: 23rpx;
  font-weight: 600;
  letter-spacing: 0.5rpx;
  color: #7c5a14;
}

.section-score-chip-empty .section-score-text {
  color: var(--app-text-muted);
}

.section-content {
  display: block;
  margin-top: 18rpx;
  font-size: 29rpx;
  line-height: 1.95;
  color: var(--app-text);
  white-space: pre-wrap;
}

.section-gallery {
  margin-top: 22rpx;
  display: grid;
  gap: 14rpx;
}

.section-gallery-one {
  grid-template-columns: 1fr;
}

.section-gallery-two {
  grid-template-columns: 1.2fr 0.8fr;
}

.section-gallery-three {
  grid-template-columns: 1.1fr 0.9fr;
  grid-template-areas:
    "main side"
    "main bottom";
}

.section-photo {
  overflow: hidden;
  border-radius: 24rpx;
  background: var(--app-surface-panel);
  box-shadow: 0 16rpx 36rpx var(--app-shadow-color);
  min-height: 240rpx;
}

.section-photo-wide {
  min-height: 320rpx;
}

.section-photo-primary {
  grid-area: main;
  min-height: 460rpx;
}

.section-photo-secondary {
  grid-area: side;
  min-height: 220rpx;
}

.section-photo-tertiary {
  grid-area: bottom;
  min-height: 220rpx;
}

.section-image {
  width: 100%;
  height: 100%;
}
</style>
