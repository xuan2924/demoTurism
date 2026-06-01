<script setup lang="ts">
interface Props {
  previewDisabled?: boolean
  aiGenerating?: boolean
}

interface Emits {
  back: []
  aiGenerate: []
  preview: []
}

const props = withDefaults(defineProps<Props>(), {
  previewDisabled: false,
  aiGenerating: false,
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

    <view class="header-trailing">
      <view
        class="header-pill"
        :class="{ 'header-preview-disabled': props.aiGenerating }"
        @click="!props.aiGenerating && emit('aiGenerate')"
      >
        <text class="header-ai-text">{{ props.aiGenerating ? '生成中...' : 'AI写文案' }}</text>
      </view>
      <view
        class="header-pill"
        :class="{ 'header-preview-disabled': props.previewDisabled }"
        @click="!props.previewDisabled && emit('preview')"
      >
        <text class="header-preview-text">预览</text>
      </view>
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
  min-height: 64rpx;
  padding: calc(18rpx + env(safe-area-inset-top)) 28rpx 20rpx;
  box-sizing: border-box;
}

.header-action,
.header-pill {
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

.header-action {
  width: 108rpx;
}

.header-copy {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6rpx;
  pointer-events: none;
}

.header-trailing {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.header-pill {
  min-width: 108rpx;
  padding: 0 22rpx;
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

.header-ai-text,
.header-preview-text {
  font-size: 24rpx;
  color: var(--app-primary);
}

.header-preview-disabled {
  opacity: 0.48;
}
</style>
