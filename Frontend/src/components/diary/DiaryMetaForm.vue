<script setup lang="ts">
interface Props {
  title: string
  coverImage: string
  intro: string
  reviewCount: number
  imageCount: number
}

interface Emits {
  'update:title': [value: string]
  'update:intro': [value: string]
  'pick-cover': []
  'remove-cover': []
}

const props = defineProps<Props>()
const emit = defineEmits<Emits>()

function previewCover() {
  if (!props.coverImage) {
    return
  }

  uni.previewImage({
    urls: [props.coverImage],
    current: props.coverImage,
  })
}
</script>

<template>
  <view class="meta-card">
    <view class="meta-copy">
      <text class="meta-label">游记标题</text>
      <input
        class="meta-title-input"
        :value="title"
        maxlength="30"
        placeholder="给这次旅行起一个名字"
        placeholder-class="meta-placeholder"
        @input="emit('update:title', $event.detail.value)"
      />
    </view>

    <view class="cover-block">
      <view v-if="coverImage" class="cover-preview" @click="previewCover">
        <image class="cover-image" :src="coverImage" mode="aspectFill" />
        <view class="cover-overlay">
          <text class="cover-overlay-text">点击查看大图</text>
        </view>
        <view class="cover-remove" @click.stop="emit('remove-cover')">
          <text class="cover-remove-text">×</text>
        </view>
      </view>

      <view v-else class="cover-empty" @click="emit('pick-cover')">
        <text class="cover-empty-kicker">Cover</text>
        <text class="cover-empty-title">上传封面图</text>
        <text class="cover-empty-subtitle">作为整篇攻略的第一印象</text>
      </view>
    </view>

    <view class="meta-summary">
      <view class="summary-item">
        <text class="summary-value">{{ reviewCount }}</text>
        <text class="summary-label">景点段落</text>
      </view>
      <view class="summary-divider"></view>
      <view class="summary-item">
        <text class="summary-value">{{ imageCount }}</text>
        <text class="summary-label">图片总数</text>
      </view>
    </view>

    <view class="copy-block">
      <view class="copy-head">
        <text class="copy-badge">导语</text>
        <text class="copy-tip">先交代路线、节奏和当天重点</text>
      </view>
      <textarea
        class="copy-textarea"
        :value="intro"
        maxlength="300"
        auto-height
        placeholder="先写这篇游记怎么开始，让读者知道今天准备怎么走。"
        placeholder-class="copy-placeholder"
        @input="emit('update:intro', $event.detail.value)"
      />
    </view>
  </view>
</template>

<style scoped>
.meta-card {
  position: relative;
  overflow: hidden;
  padding: 28rpx;
  border-radius: 36rpx;
  border: 2rpx solid var(--app-border);
  background: var(--app-surface-overlay);
  box-shadow: 0 18rpx 40rpx var(--app-shadow-color);
}

.meta-card::after {
  content: '';
  position: absolute;
  top: -80rpx;
  right: -60rpx;
  width: 240rpx;
  height: 240rpx;
  border-radius: 999rpx;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.42) 0%, rgba(255, 255, 255, 0) 72%);
  pointer-events: none;
}

.meta-copy {
  position: relative;
  z-index: 1;
}

.meta-label {
  display: block;
  font-size: 22rpx;
  letter-spacing: 2rpx;
  color: var(--app-text-muted);
}

.meta-title-input {
  margin-top: 14rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 42rpx;
  line-height: 1.3;
  color: var(--app-text);
}

.meta-placeholder {
  color: var(--app-text-soft);
}

.cover-block {
  margin-top: 28rpx;
}

.cover-preview,
.cover-empty {
  position: relative;
  height: 340rpx;
  border-radius: 32rpx;
  overflow: hidden;
}

.cover-preview {
  background: var(--app-surface-panel);
}

.cover-image {
  width: 100%;
  height: 100%;
}

.cover-overlay {
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0;
  padding: 70rpx 24rpx 22rpx;
  background: linear-gradient(180deg, rgba(8, 18, 30, 0) 0%, rgba(8, 18, 30, 0.55) 100%);
}

.cover-overlay-text {
  font-size: 22rpx;
  color: rgba(255, 255, 255, 0.92);
}

.cover-remove {
  position: absolute;
  top: 20rpx;
  right: 20rpx;
  width: 52rpx;
  height: 52rpx;
  border-radius: 18rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(12, 20, 31, 0.42);
}

.cover-remove-text {
  font-size: 34rpx;
  color: #ffffff;
  line-height: 1;
}

.cover-empty {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 34rpx;
  border: 2rpx dashed rgba(120, 174, 232, 0.3);
  background: linear-gradient(135deg, var(--app-surface-elevated) 0%, var(--app-surface-panel) 100%);
}

.cover-empty-kicker {
  font-size: 22rpx;
  letter-spacing: 6rpx;
  text-transform: uppercase;
  color: var(--app-text-soft);
}

.cover-empty-title {
  margin-top: 16rpx;
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 38rpx;
  color: var(--app-text);
}

.cover-empty-subtitle {
  margin-top: 12rpx;
  font-size: 24rpx;
  line-height: 1.5;
  color: var(--app-text-muted);
}

.meta-summary {
  margin-top: 26rpx;
  display: grid;
  grid-template-columns: 1fr 2rpx 1fr;
  align-items: center;
  min-height: 106rpx;
  border-radius: 28rpx;
  background: var(--app-surface-panel);
}

.summary-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8rpx;
}

.summary-value {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 32rpx;
  color: var(--app-text);
}

.summary-label {
  font-size: 22rpx;
  color: var(--app-text-muted);
}

.summary-divider {
  width: 2rpx;
  height: 52rpx;
  background: linear-gradient(180deg, rgba(65, 101, 140, 0) 0%, rgba(65, 101, 140, 0.24) 50%, rgba(65, 101, 140, 0) 100%);
}

.copy-block {
  margin-top: 24rpx;
  padding: 24rpx;
  border-radius: 28rpx;
  background: var(--app-surface-panel);
}

.copy-head {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.copy-badge {
  align-self: flex-start;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: var(--app-primary-soft);
  font-size: 22rpx;
  color: var(--app-primary);
}

.copy-tip {
  font-size: 22rpx;
  line-height: 1.45;
  color: var(--app-text-soft);
}

.copy-textarea {
  width: 100%;
  min-height: 168rpx;
  margin-top: 18rpx;
  font-size: 28rpx;
  line-height: 1.8;
  color: var(--app-text);
}

.copy-placeholder {
  color: var(--app-text-soft);
}
</style>
