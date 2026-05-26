<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  localId: string
  displayOrder: number
  spotName: string
  internalPointName?: string
  score: number | null
  content: string
  images: string[]
  canMoveUp: boolean
  canMoveDown: boolean
}

interface Emits {
  'replace-spot': [reviewLocalId: string]
  'delete-review': [reviewLocalId: string]
  'update:score': [payload: { reviewLocalId: string; value: number }]
  'update:content': [payload: { reviewLocalId: string; value: string }]
  'add-images': [reviewLocalId: string]
  'remove-image': [payload: { reviewLocalId: string; imageIndex: number }]
  'move-up': [reviewLocalId: string]
  'move-down': [reviewLocalId: string]
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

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
  <view class="review-card">
    <view class="review-head">
      <view class="review-heading">
        <text class="review-index">{{ String(displayOrder).padStart(2, '0') }}</text>
        <view class="review-spot-copy">
          <text class="review-spot-name">{{ internalPointName || spotName || '选择景点' }}</text>
          <text v-if="internalPointName && spotName" class="review-spot-parent">{{ spotName }}</text>
          <text class="review-spot-subtitle">这一段只描述这一个景点，并单独打分</text>
        </view>
      </view>

      <view class="review-head-actions">
        <view class="ghost-button" @click="emit('replace-spot', localId)">
          <text class="ghost-button-text">更换景点</text>
        </view>
        <view class="icon-button danger-button" @click="emit('delete-review', localId)">
          <text class="icon-button-text">删段</text>
        </view>
      </view>
    </view>

    <view class="score-panel">
      <view class="score-copy">
        <text class="score-label">景点评分</text>
        <text class="score-hint">发布时必填，每段单独记分</text>
      </view>
      <view class="score-value-chip" :class="{ 'score-value-chip-empty': score === null }">
        <text class="score-value-text">{{ scoreLabel }}</text>
      </view>
    </view>

    <view class="score-interaction">
      <view class="score-stars-inline">
        <view class="score-rail"></view>
        <view
        v-for="star in 5"
        :key="`${localId}-star-${star}`"
        class="score-star-trigger"
        @click="emit('update:score', { reviewLocalId: localId, value: star })"
      >
          <text class="score-star-text" :class="{ 'score-star-text-active': score !== null && star <= score }">★</text>
        </view>
      </view>
      <text class="score-interaction-hint">轻点星星选择 1 - 5 分</text>
    </view>

    <textarea
      class="review-content"
      :value="content"
      maxlength="1000"
      auto-height
      placeholder="写下你在这个景点的路线、体验和建议"
      placeholder-class="review-placeholder"
      @input="emit('update:content', { reviewLocalId: localId, value: $event.detail.value })"
    />

    <view class="review-images">
      <view
        v-for="(image, imageIndex) in images"
        :key="`${localId}-${imageIndex}`"
        class="review-image-tile"
        @click="previewImage(image)"
      >
        <image class="review-image" :src="image" mode="aspectFill" />
        <view class="review-image-remove" @click.stop="emit('remove-image', { reviewLocalId: localId, imageIndex })">
          <text class="review-image-remove-text">×</text>
        </view>
      </view>

      <view v-if="images.length < 9" class="review-image-add" @click="emit('add-images', localId)">
        <text class="review-image-add-plus">+</text>
        <text class="review-image-add-text">添加图片</text>
      </view>
    </view>

    <view class="review-footer">
      <view class="move-group">
        <view
          class="move-button"
          :class="{ 'move-button-disabled': !canMoveUp }"
          @click="canMoveUp && emit('move-up', localId)"
        >
          <text class="move-button-text">上移</text>
        </view>
        <view
          class="move-button"
          :class="{ 'move-button-disabled': !canMoveDown }"
          @click="canMoveDown && emit('move-down', localId)"
        >
          <text class="move-button-text">下移</text>
        </view>
      </view>

      <text class="image-counter">{{ images.length }}/9 张图</text>
    </view>
  </view>
</template>

<style scoped>
.review-card {
  position: relative;
  overflow: hidden;
  padding: 28rpx;
  border-radius: 32rpx;
  border: 2rpx solid var(--app-border);
  background: var(--app-surface-overlay);
  box-shadow: 0 18rpx 40rpx var(--app-shadow-color);
}

.review-head {
  display: flex;
  justify-content: space-between;
  gap: 20rpx;
}

.review-heading {
  flex: 1;
  min-width: 0;
  display: flex;
  gap: 18rpx;
}

.review-index {
  width: 70rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 30rpx;
  line-height: 1.1;
  color: var(--app-text-soft);
}

.review-spot-copy {
  flex: 1;
  min-width: 0;
}

.review-spot-name {
  display: block;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  line-height: 1.25;
  color: var(--app-text);
}

.review-spot-subtitle {
  display: block;
  margin-top: 10rpx;
  font-size: 22rpx;
  line-height: 1.4;
  color: var(--app-text-muted);
}

.review-spot-parent {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  color: var(--app-primary);
}

.review-head-actions {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.ghost-button,
.icon-button,
.move-button {
  min-width: 116rpx;
  height: 54rpx;
  padding: 0 18rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
}

.ghost-button {
  border: 2rpx solid var(--app-border);
  background: var(--app-surface-panel);
}

.ghost-button-text,
.move-button-text {
  font-size: 22rpx;
  color: var(--app-primary);
}

.danger-button {
  background: var(--app-danger-soft);
}

.icon-button-text {
  font-size: 22rpx;
  color: var(--app-danger);
}

.score-panel {
  margin-top: 24rpx;
  padding: 20rpx 22rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  background: linear-gradient(135deg, var(--app-surface-elevated), var(--app-surface-panel));
}

.score-copy {
  min-width: 0;
}

.score-label {
  display: block;
  font-size: 24rpx;
  font-weight: 600;
  color: var(--app-text);
}

.score-hint {
  display: block;
  margin-top: 8rpx;
  font-size: 21rpx;
  color: var(--app-text-muted);
}

.score-value-chip {
  flex-shrink: 0;
  min-width: 114rpx;
  height: 58rpx;
  padding: 0 18rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--app-primary-soft);
}

.score-value-chip-empty {
  background: var(--app-surface-soft);
}

.score-value-text {
  font-size: 24rpx;
  font-weight: 700;
  color: var(--app-primary);
}

.score-interaction {
  margin-top: 18rpx;
}

.score-stars-inline {
  position: relative;
  padding: 14rpx 18rpx;
  border-radius: 999rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 26rpx;
  background: linear-gradient(135deg, var(--app-surface-elevated), var(--app-surface-panel));
  border: 2rpx solid var(--app-border);
}

.score-rail {
  position: absolute;
  left: 32rpx;
  right: 32rpx;
  top: 50%;
  height: 4rpx;
  border-radius: 999rpx;
  background: linear-gradient(90deg, rgba(219, 227, 236, 0.92), rgba(203, 214, 227, 0.82));
  transform: translateY(-50%);
}

.score-star-trigger {
  position: relative;
  z-index: 1;
  width: 56rpx;
  height: 56rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.score-star-text {
  font-size: 40rpx;
  line-height: 1;
  color: var(--app-text-soft);
  text-shadow: 0 6rpx 12rpx rgba(118, 138, 161, 0.08);
}

.score-star-text-active {
  color: #d68b00;
}

.score-interaction-hint {
  display: block;
  margin-top: 10rpx;
  padding-left: 10rpx;
  font-size: 20rpx;
  color: var(--app-text-soft);
}

.review-content {
  width: 100%;
  min-height: 180rpx;
  margin-top: 24rpx;
  padding: 22rpx 20rpx;
  border-radius: 24rpx;
  background: var(--app-surface-panel);
  box-sizing: border-box;
  font-size: 28rpx;
  line-height: 1.7;
  color: var(--app-text);
}

.review-placeholder {
  color: var(--app-text-soft);
}

.review-images {
  margin-top: 22rpx;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14rpx;
}

.review-image-tile,
.review-image-add {
  position: relative;
  height: 176rpx;
  border-radius: 24rpx;
  overflow: hidden;
}

.review-image-tile {
  background: var(--app-surface-panel);
}

.review-image {
  width: 100%;
  height: 100%;
}

.review-image-remove {
  position: absolute;
  top: 12rpx;
  right: 12rpx;
  width: 40rpx;
  height: 40rpx;
  border-radius: 14rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(12, 20, 31, 0.42);
}

.review-image-remove-text {
  font-size: 28rpx;
  line-height: 1;
  color: #ffffff;
}

.review-image-add {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border: 2rpx dashed rgba(120, 174, 232, 0.3);
  background: var(--app-surface-panel);
}

.review-image-add-plus {
  font-size: 44rpx;
  line-height: 1;
  color: var(--app-primary);
}

.review-image-add-text {
  margin-top: 12rpx;
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.review-footer {
  margin-top: 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.move-group {
  display: flex;
  gap: 12rpx;
}

.move-button {
  background: var(--app-surface-panel);
}

.move-button-disabled {
  opacity: 0.38;
}

.image-counter {
  font-size: 22rpx;
  color: var(--app-text-soft);
}
</style>
