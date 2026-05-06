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
  border: 2rpx solid rgba(255, 255, 255, 0.78);
  background: rgba(255, 255, 255, 0.68);
  box-shadow: 0 10rpx 28rpx rgba(69, 92, 123, 0.1);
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
  color: rgba(82, 109, 142, 0.74);
}

.header-title {
  font-family: "STZhongsong", "Songti SC", serif;
  font-size: 34rpx;
  line-height: 1;
  color: #1d324a;
}

.back-arrow {
  width: 18rpx;
  height: 18rpx;
  border-left: 4rpx solid #1d324a;
  border-bottom: 4rpx solid #1d324a;
  transform: rotate(45deg);
}

.header-preview-text {
  font-size: 24rpx;
  color: #34597e;
}

.header-preview-disabled {
  opacity: 0.48;
}
</style>
