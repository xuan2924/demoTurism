<script setup lang="ts">
interface Props {
  previewDisabled?: boolean
}

interface Emits {
  back: []
  preview: []
}

withDefaults(defineProps<Props>(), {
  previewDisabled: false,
})

const emit = defineEmits<Emits>()
</script>

<template>
  <view class="header">
    <view class="header-action" @click="emit('back')">
      <view class="back-arrow"></view>
    </view>

    <view class="header-copy">
      <text class="header-eyebrow">Travel Note</text>
      <text class="header-title">写游记</text>
    </view>

    <view
      class="header-preview"
      :class="{ 'header-preview-disabled': previewDisabled }"
      @click="!previewDisabled && emit('preview')"
    >
      <text class="header-preview-text">预览</text>
    </view>
  </view>
</template>

<style scoped>
.header {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: calc(18rpx + env(safe-area-inset-top)) 28rpx 20rpx;
}

.header-action,
.header-preview {
  width: 108rpx;
  height: 64rpx;
  border-radius: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2rpx solid var(--app-border);
  background: var(--app-surface-overlay);
  box-shadow: 0 10rpx 28rpx var(--app-shadow-color);
  box-sizing: border-box;
}

.header-copy {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
}

.header-eyebrow {
  font-size: 18rpx;
  letter-spacing: 6rpx;
  text-transform: uppercase;
  color: var(--app-text-soft);
}

.header-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  line-height: 1;
  color: var(--app-text);
}

.back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid var(--app-text);
  border-bottom: 4rpx solid var(--app-text);
  transform: rotate(45deg);
}

.header-preview-text {
  font-size: 24rpx;
  color: var(--app-primary);
}

.header-preview-disabled {
  opacity: 0.48;
}
</style>
